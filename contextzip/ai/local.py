"""
ai/local.py — Finds the files a task needs by searching their contents.

What --prompt uses without a Gemini key: no account, no download, no network.
Files are ranked with BM25, the scoring behind most text search engines:

  - Identifiers count word by word, so "rate limit" finds rateLimiter and
    RATE_LIMIT, and "limits" finds "limited".
  - Rare words count more than common ones, and a match in a short file more
    than the same match in a long one.
  - A word in a file's name or folders is a bonus on top.
  - Tests, docs, data files and old database migrations rank lower, unless
    the task is about them.
  - A file the task names ("fix cli.py") comes first.

It matches words, not meaning: "sign in" won't find a file that only says
"authenticate". tools/search_bench measures how often it's right.

There is no index and no cache. Each run looks through the files for the
task's own words, which is fast enough, and means nothing read from a file is
ever stored. Secret files are ranked by their path and never opened.
"""

from __future__ import annotations

import math
import os
import re
import statistics
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

MAX_FILES = 10
# Bigger files are ranked by path alone.
MAX_CONTENT_BYTES = 1024 * 1024
# So is generated code: at least this big, with lines this long on average.
_MINIFIED_BYTES = 20_000
_MINIFIED_LINE = 1_000


@dataclass(frozen=True)
class Weights:
    """Chosen on the "tune" repositories of tools/search_bench."""

    k1: float = 1.2
    b: float = 0.6
    name: float = 2.0
    """Bonus for a word in the file's name."""
    folder: float = 1.0
    """Bonus for a word in its folders."""
    definition: float = 1.0
    """Bonus for a word in the name of something the file defines."""
    side: float = 0.5
    """Tests, docs, data files and migrations count this much."""
    meaning: float = 0.5
    """How much closeness in meaning counts next to the words, when there is any (see meaning.py)."""
    meaning_side: float = 0.35
    """`side`, for closeness in meaning."""


WEIGHTS = Weights()

# More matches than this in one file change nothing about its rank.
_MAX_COUNT = 200

# English glue: never searched for.
_GLUE = frozenset(
    "i a an the to in on at of for and or but nor is it its be been do does did my me we our us you your he she his her they them their "
    "this that these those there here with without from into onto are was were has have had not no when where which who "
    "what why how if as by so than then should can could will would shall may might must only also some any all every "
    "each both either don doesn didn isn aren wasn won cannot instead please just like via vs etc about after before "
    "while because still too very much many more most less".split()
)
# What tasks say whatever they're about: searched for only when there's nothing else.
_COMMON = frozenset(
    "want need make makes making update updates updating change changes changing fix fixes fixed fixing add adds added adding "
    "get use uses using used set new old allow allows support supports ensure implement remove improve "
    "file files code function functions method methods class classes variable variables project bug issue problem".split()
)

_WORD = re.compile(r"[^\W\d_]+")
_ASCII = re.compile(r"[A-Za-z]+|[^A-Za-z]+")
_PART = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+")
# Chinese, Japanese and Korean write words without spaces between them.
_CJK = re.compile("[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uac00-\ud7af]+")
_MENTION = re.compile(r"\.\w")

_TEST_DIRS = frozenset(
    "test tests __tests__ spec specs testdata testing fixtures e2e cypress mocks __mocks__ __snapshots__ snapshots".split()
)
_DOC_DIRS = frozenset("doc docs documentation example examples sample samples benchmark benchmarks bench".split())
_TEST_NAME = re.compile(r"^(test_.*|conftest|.*_test|.*_spec|.*\.(test|spec|cy|test-d|bench|stories)|.*[a-z](Test|Tests|Spec))$")
# 0001_initial.py, 20240131093000_add_email.rb: a record of old changes.
_MIGRATION_NAME = re.compile(r"^\d{3,}[_-]")
_DOC_SUFFIXES = frozenset(".md .mdx .rst .txt .adoc".split())
_DATA_SUFFIXES = frozenset(
    ".json .jsonc .json5 .lock .csv .tsv .xml .yml .yaml .toml .ini .cfg .conf .properties .svg .po .pot .snap .map .sum .ipynb".split()
)
# A task with one of these words is about that kind of file, so it isn't ranked lower.
_ABOUT = {
    "test": frozenset("test tests testing spec specs coverage fixture fixtures mock mocks snapshot snapshots".split()),
    "doc": frozenset("doc docs documentation readme changelog guide tutorial example examples".split()),
    "migration": frozenset("migration migrations migrate schema".split()),
    "data": frozenset(
        "config configuration settings json yaml yml toml xml csv workflow workflows ci dependency dependencies "
        "translation translations locale locales".split()
    ),
}
_DEFINITION = re.compile(
    rb"\b(?:def|class|func|function|fn|interface|struct|enum|trait|type|module|const|protocol|object)\s+(?:\([^)\n]*\)\s*)?([A-Za-z_]\w*)"
)


@dataclass(frozen=True)
class Match:
    path: str
    words: tuple[str, ...]
    """The words of the task found in the file or its path, as the task spells them."""


@dataclass(frozen=True)
class Term:
    """One word of the task."""

    word: str
    stem: str
    needles: tuple[bytes, ...]
    exact: bool
    """True for a word that isn't ASCII: any occurrence counts, wherever it starts."""


@dataclass
class Doc:
    path: str
    size: int = 0
    """Bytes searched; 0 when only the path is known."""
    counts: dict[str, int] = field(default_factory=dict)
    """{stem: how often it occurs}, for the task's words only."""
    defined: frozenset[str] = frozenset()
    """Those of them that occur in the name of a function, class or type."""


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------


def _stem(word: str) -> str:
    """Drop common English endings, so "limits", "limited" and "limiting" match."""
    if len(word) > 4:
        for ending, repl in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
            if word.endswith(ending) and not word.endswith("ss") and len(word) - len(ending) >= 3:
                word = word[: -len(ending)] + repl
                break
        if word.endswith("e") and len(word) > 4:
            word = word[:-1]
    return word


def _ascii_term(word: str) -> Term:
    stem = _stem(word)
    # "query" is the stem of "queries": look for what the two share.
    needle = stem[:-1] if stem.endswith("y") and len(stem) > 3 else stem
    return Term(word, stem, (needle.encode(),), False)


def _other_term(word: str) -> Term:
    spellings = dict.fromkeys((word, word.lower(), word.capitalize(), word.upper()))
    return Term(word, word.lower(), tuple(s.encode("utf-8", "ignore") for s in spellings), True)


def parse_task(prompt: str) -> list[Term]:
    """The words of the task worth searching for, in order, without duplicates."""
    words: list[Term] = []
    for run in _WORD.findall(prompt):
        if run.isascii():
            parts = [p.lower() for p in _PART.findall(run)]
            if len(parts) > 1:  # GitHub: also as one word, "github"
                parts.append(run.lower())
            words.extend(_ascii_term(p) for p in parts if len(p) >= 2)
        elif _CJK.search(run):
            for piece in _ASCII.findall(run):
                if piece.isascii():
                    words.extend(_ascii_term(piece.lower()) for _ in [0] if len(piece) >= 2)
                    continue
                for cjk in _CJK.findall(piece):
                    words.extend(_other_term(cjk[i : i + 2]) for i in range(max(len(cjk) - 1, 1)))
        elif len(run) >= 2:
            words.append(_other_term(run))
    words = [t for t in words if t.word not in _GLUE]
    chosen = [t for t in words if t.word not in _COMMON] or words
    return list({t.stem: t for t in reversed(chosen)}.values())[::-1]


def _count(data: bytes, lowered: bytes, term: Term) -> int:
    """How often *term* occurs in *data* as a word, or as a word of an identifier."""
    if term.exact:
        return min(sum(data.count(n) for n in term.needles), _MAX_COUNT)
    needle = term.needles[0]
    width = len(needle)
    size = len(data)
    found = 0
    at = lowered.find(needle)
    while at >= 0:
        end = at + width
        first = data[at]
        starts = True
        if at:
            before = data[at - 1]
            if 97 <= before <= 122:  # after a-z a word starts only with a capital
                starts = 65 <= first <= 90
            elif 65 <= before <= 90:  # after A-Z only at the last capital: XMLHttp
                starts = 65 <= first <= 90 and at + 1 < size and 97 <= data[at + 1] <= 122
        if starts:
            if data[end - 1] >= 97:
                while end < size and 97 <= data[end] <= 122:
                    end += 1
            else:
                while end < size and 65 <= data[end] <= 90 and not (end + 1 < size and 97 <= data[end + 1] <= 122):
                    end += 1
            if end - at <= width + 4 and _stem(lowered[at:end].decode("ascii", "replace")) == term.stem:
                found += 1
                if found >= _MAX_COUNT:
                    break
        at = lowered.find(needle, at + width)
    return found


def _is_minified(data: bytes) -> bool:
    return len(data) >= _MINIFIED_BYTES and len(data) > _MINIFIED_LINE * (data.count(b"\n") + 1)


def scan(path: str, data: bytes, terms: list[Term]) -> Doc:
    """Count the task's words in one file."""
    if _is_minified(data):
        return Doc(path)
    lowered = data.lower()
    counts = {t.stem: n for t in terms if (n := _count(data, lowered, t))}
    if not counts:
        return Doc(path, len(data))
    names = b"\n".join(_DEFINITION.findall(data))
    names_low = names.lower()
    defined = frozenset(t.stem for t in terms if t.stem in counts and not t.exact and _count(names, names_low, t))
    return Doc(path, len(data), counts, defined)


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------


def _kind(path: str) -> str | None:
    """ "test", "doc", "data" or "migration" for a file that usually only supports the code, else None."""
    folders, _, name = path.rpartition("/")
    parts = {p.lower() for p in folders.split("/")}
    base, suffix = os.path.splitext(name)
    suffix = suffix.lower()
    if parts & _TEST_DIRS or _TEST_NAME.match(base):
        return "test"
    if parts & _DOC_DIRS or suffix in _DOC_SUFFIXES:
        return "doc"
    if suffix in _DATA_SUFFIXES:
        return "data"
    if _MIGRATION_NAME.match(name):
        return "migration"
    return None


def _mentioned(prompt: str, paths: list[str]) -> list[str]:
    """Files the task names, like "cli.py" or "src/auth.ts". A name many files share doesn't count."""
    names = set()
    for word in prompt.split():
        if len(word) > 300 or not _MENTION.search(word):
            continue
        # "(see `src/cli.py`)." names src/cli.py; "app/(main)/page.tsx" keeps its parentheses.
        for extra in ("", "()[]"):
            name = word.lstrip("`'\"<" + extra).rstrip("`'\">,.:;!?" + extra).replace("\\", "/").lower()
            names.add(name[2:] if name.startswith("./") else name)
    names.discard("")
    if not names:
        return []
    found: list[str] = []
    for name in sorted(names):
        hits = [p for p in paths if p.lower() == name or p.lower().endswith("/" + name)]
        if len(hits) <= 3:
            found += hits
    return found


def _add_closeness(scores: dict[str, float], closeness: dict[str, float], aside: set[str], w: Weights) -> dict[str, float]:
    """Both rankings on a scale of 0 to 1, added up. A file no closer than the middle one gets nothing for it."""
    close = {p: max(c, 0.0) * (w.meaning_side if p in aside else 1.0) for p, c in closeness.items()}
    middle = statistics.median(close.values())
    span = max(close.values()) - middle
    best = max(scores.values(), default=0.0)
    out = {p: s / best for p, s in scores.items()} if best > 0 else {}
    if span > 0:
        for path, value in close.items():
            if value > middle:
                out[path] = out.get(path, 0.0) + w.meaning * (value - middle) / span
    return out


def rank(
    prompt: str,
    docs: Iterable[Doc],
    max_files: int = MAX_FILES,
    weights: Weights = WEIGHTS,
    closeness: dict[str, float] | None = None,
) -> list[Match]:
    """
    The files that fit the task best, best first. Without *closeness*, a file
    that shares no word with the task is never returned. *closeness* is
    {path: how close in meaning} from meaning.py.
    """
    w = weights
    docs = list(docs)
    terms = parse_task(prompt)
    sizes = [d.size for d in docs if d.size]
    average = sum(sizes) / len(sizes) if sizes else 1.0

    scores: dict[str, float] = {}
    words: dict[str, list[str]] = {}
    split = [(d.path.rpartition("/")[2].encode("utf-8", "replace"), d.path.rpartition("/")[0].encode("utf-8", "replace")) for d in docs]
    split_low = [(name.lower(), folders.lower()) for name, folders in split]
    for term in terms:
        hits = []
        for doc, (name, folders), (name_low, folders_low) in zip(docs, split, split_low):
            count = doc.counts.get(term.stem, 0)
            place = w.name if _count(name, name_low, term) else w.folder if _count(folders, folders_low, term) else 0.0
            if count or place:
                hits.append((doc, count, place))
        idf = math.log(1 + (len(docs) - len(hits) + 0.5) / (len(hits) + 0.5))
        for doc, count, place in hits:
            gain = count * (w.k1 + 1) / (count + w.k1 * (1 - w.b + w.b * doc.size / average)) if count else 0.0
            if term.stem in doc.defined:
                gain += w.definition
            scores[doc.path] = scores.get(doc.path, 0.0) + idf * (gain + place)
            words.setdefault(doc.path, []).append(term.word)

    asked = {m.lower() for m in _WORD.findall(prompt)}
    about = {kind for kind, names in _ABOUT.items() if asked & names}
    aside = {d.path for d in docs if (kind := _kind(d.path)) is not None and kind not in about}
    for path in scores:
        if path in aside:
            scores[path] *= w.side
    if closeness:
        scores = _add_closeness(scores, closeness, aside, w)

    # Rounded, so a last-digit difference between platforms can't change the order.
    order = sorted(scores, key=lambda p: (-round(scores[p], 9), p))
    chosen = dict.fromkeys(_mentioned(prompt, [d.path for d in docs]) + order)
    return [Match(p, tuple(dict.fromkeys(words.get(p, ())))) for p in list(chosen)[:max_files]]


# ---------------------------------------------------------------------------
# Searching a project
# ---------------------------------------------------------------------------


def _load(project_dir: Path, path: str, size: int, terms: list[Term]) -> Doc | None:
    """One file, read and scanned. None if it's gone since the scan; its path alone if it can't be read."""
    from contextzip.redact import is_spring_config, redact_spring_config

    try:
        with open(project_dir / path, "rb") as fh:
            data = fh.read(size + 1024)  # a bound, in case it's growing
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return Doc(path)
    if is_spring_config(path):
        # The ZIP gets these redacted too, so search what the ZIP will hold.
        data = redact_spring_config(path, data.decode("utf-8", "replace"))[0].encode("utf-8")
    return scan(path, data, terms)


def search(*, prompt: str, project_dir: Path, file_tree: list[tuple[str, int]], max_files: int | None = None) -> list[Match]:
    """
    The files in *file_tree* that fit *prompt* best, best first, at most
    *max_files*. *file_tree* holds (path relative to *project_dir*, size)
    pairs the exclusion rules already let through; nothing else is read.
    Empty when no file shares a word with the task.
    """
    from contextzip.redact import sensitive_paths

    terms = parse_task(prompt)
    if not terms:
        return rank(prompt, [Doc(path) for path, _ in file_tree], max_files or MAX_FILES)
    secret = sensitive_paths(path for path, _ in file_tree)

    def load(entry: tuple[str, int]) -> Doc | None:
        path, size = entry
        if size > MAX_CONTENT_BYTES or path in secret:
            return Doc(path)  # never opened
        return _load(project_dir, path, size, terms)

    # One at a time: the scan has just opened every file, so threads only add overhead.
    docs = [load(entry) for entry in file_tree]
    return rank(prompt, [d for d in docs if d is not None], max_files if max_files and max_files > 0 else MAX_FILES)
