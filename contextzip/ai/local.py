"""
ai/local.py — Finds the files a task needs by searching their contents.

What --prompt uses without a Gemini key: no account, no download, no network.
Files are ranked with BM25, the scoring behind most text search engines:

  - Identifiers count word by word, so "rate limit" finds rateLimiter and
    RATE_LIMIT, and "limits" finds "limited".
  - Rare words count more than common ones, and a match in a short file more
    than the same match in a long one.
  - A word in a file's name or folders is a bonus on top. So are words of the
    task that stand next to each other or close together, and a name the task
    spells like code (`trusted_hosts`).
  - A file gains when its tests match, when its neighbours do, and a little
    when it's big: that's where most changes happen.
  - Tests, docs, data files and old database migrations rank lower, unless
    the task is about them.
  - A file the task names ("fix cli.py") comes first.

It matches words, not meaning: "sign in" won't find a file that only says
"authenticate". Smart search (meaning.py), which the user turns on, adds that.
tools/search_bench measures how often both are right.

There is no index and no cache. Each run looks through the files for the
task's own words, which is fast enough, and means nothing read from a file is
ever stored. Secret files are ranked by their path and never opened.
"""

from __future__ import annotations

import math
import os
import re
import statistics
from collections import deque
from collections.abc import Callable, Iterable, Iterator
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
    b: float = 0.5
    name: float = 2.0
    """Bonus for a word in the file's name."""
    folder: float = 1.0
    """Bonus for a word in its folders."""
    definition: float = 1.0
    """Bonus for a word in the name of something the file defines."""
    rarity: float = 0.75
    """How much more a rare word counts than a common one: the power its IDF is raised to."""
    phrase: float = 0.3
    """Bonus for two words that follow each other in the task and in the file: "rate limit" in rateLimit."""
    spelled: float = 1.0
    """Bonus for a name spelled like code in the task and the same in the file."""
    together: float = 0.7
    """Bonus for different words of the task within a few lines of each other."""
    side: float = 0.5
    """Tests, docs, data files and migrations count this much."""
    tested: float = 0.4
    """How much of its tests' score a file gets: test_cart.py speaks for cart.py."""
    neighbours: float = 0.2
    """How much a file gets of the score its folder's best files have."""
    size: float = 0.07
    """How much more a file counts for being bigger than the average one."""
    meaning: float = 0.35
    """How much closeness in meaning counts next to the words, with smart search on (see meaning.py)."""


WEIGHTS = Weights()

# More matches than this in one file change nothing about its rank.
_MAX_COUNT = 200
# Words this many lines apart, or less, are together.
_TOGETHER_LINES = 20
# When no file shares a word with the task, one has to be at least this close in meaning to it.
_CLOSE_ENOUGH = 0.3
# At most this many characters between two words of a phrase: "rate-limit", "rate, limit".
_PHRASE_GAP = 4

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
_IDENTIFIER = re.compile(r"[A-Za-z_$][\w$]*", re.ASCII)
_SPELLED = re.compile(r"[A-Za-z0-9]_+[A-Za-z0-9]|[a-z][A-Z]")

_TEST_DIRS = frozenset(
    "test tests __tests__ spec specs testdata testing fixtures e2e cypress mocks __mocks__ __snapshots__ snapshots".split()
)
_DOC_DIRS = frozenset("doc docs documentation example examples sample samples benchmark benchmarks bench".split())
_TEST_NAME = re.compile(r"^(test_.*|conftest|.*_test|.*_spec|.*\.(test|spec|cy|test-d|bench|stories)|.*[a-z](Test|Tests|Spec))$")
_TEST_AFFIX = re.compile(r"^test_|_test$|_spec$|\.(?:test|spec|cy|test-d|bench|stories)$|(?<=[a-z])(?:Tests?|Spec)$")
# Names so common that a test's name doesn't say which one it's for.
_ANY_NAME = frozenset("index mod main __init__ util utils type types".split())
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
    """The words of the task found in the file or its path, as the task spells them. Empty for a file that's only close in meaning."""


@dataclass(frozen=True)
class Term:
    """One word of the task."""

    word: str
    stem: str
    needles: tuple[bytes, ...]
    exact: bool
    """True for a word that isn't ASCII: any occurrence counts, wherever it starts."""


@dataclass(frozen=True)
class Task:
    """What scan() looks for."""

    terms: tuple[Term, ...]
    pairs: frozenset[tuple[str, str]] = frozenset()
    """Stems that follow each other in the task."""
    names: tuple[str, ...] = ()
    """Names the task spells like code: trusted_hosts, getUser."""


@dataclass
class Doc:
    path: str
    size: int = 0
    """Bytes searched; 0 when only the path is known."""
    counts: dict[str, int] = field(default_factory=dict)
    """{stem: how often it occurs}, for the task's words only."""
    defined: frozenset[str] = frozenset()
    """Those of them that occur in the name of a function, class or type."""
    pairs: dict[tuple[str, str], int] = field(default_factory=dict)
    """{two stems: how often they follow each other}, for the task's pairs only."""
    names: dict[str, tuple[int, bool]] = field(default_factory=dict)
    """{name: (how often it occurs, whether it's defined here)}, for the task's names only."""
    together: tuple[frozenset[str], ...] = ()
    """The sets of stems that occur within a few lines of each other."""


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


def read_task(prompt: str) -> Task:
    """The words of the task, the pairs they form, and the names it spells like code."""
    terms = parse_task(prompt)
    stems = {t.stem for t in terms if not t.exact}
    order = [_stem(w) for part in _PART.findall(prompt) if (w := part.lower()) not in _GLUE]
    pairs = frozenset((a, b) for a, b in zip(order, order[1:]) if a != b and a in stems and b in stems)
    names = dict.fromkeys(n for n in _IDENTIFIER.findall(prompt) if len(n) <= 100 and _SPELLED.search(n))
    return Task(tuple(terms), pairs, tuple(names))


def _find(data: bytes, lowered: bytes, term: Term) -> list[tuple[int, int]]:
    """Where *term* occurs in *data* as a word, or as a word of an identifier: (start, end), the first 200."""
    found: list[tuple[int, int]] = []
    if term.exact:
        for needle in term.needles:
            at = data.find(needle)
            while at >= 0 and len(found) < _MAX_COUNT:
                found.append((at, at + len(needle)))
                at = data.find(needle, at + len(needle))
        return found
    needle = term.needles[0]
    width = len(needle)
    size = len(data)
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
                found.append((at, end))
                if len(found) >= _MAX_COUNT:
                    break
        at = lowered.find(needle, at + width)
    return found


def _is_minified(data: bytes) -> bool:
    return len(data) >= _MINIFIED_BYTES and len(data) > _MINIFIED_LINE * (data.count(b"\n") + 1)


def _count_pairs(data: bytes, places: dict[str, list[tuple[int, int]]], pairs: Iterable[tuple[str, str]]) -> dict[tuple[str, str], int]:
    out = {}
    for first, second in pairs:
        if first in places and second in places:
            ends = {end for _, end in places[first]}
            count = 0
            for start, _ in places[second]:
                for gap in range(_PHRASE_GAP + 1):
                    if start - gap in ends:
                        count += 1
                        break
                    if start - gap <= 0 or data[start - gap - 1 : start - gap].isalpha():
                        break
            if count:
                out[first, second] = count
    return out


def _find_together(data: bytes, places: dict[str, list[tuple[int, int]]]) -> tuple[frozenset[str], ...]:
    """The largest sets of stems within _TOGETHER_LINES of each other. Only the lines are looked at, not the order."""
    if len(places) < 2:
        return tuple(frozenset([stem]) for stem in places)
    events = sorted((start, stem) for stem, found in places.items() for start, _ in found)
    window: deque[tuple[int, str]] = deque()
    inside: dict[str, int] = {}
    sets: set[frozenset[str]] = set()
    line = last = 0
    for at, stem in events:
        line += data.count(b"\n", last, at)
        last = at
        while window and window[0][0] < line - _TOGETHER_LINES:
            gone = window.popleft()[1]
            inside[gone] -= 1
            if not inside[gone]:
                del inside[gone]
        window.append((line, stem))
        inside[stem] = inside.get(stem, 0) + 1
        if inside[stem] == 1:
            sets.add(frozenset(inside))
    return tuple(s for s in sets if not any(s < other for other in sets))


def scan(path: str, data: bytes, task: Task) -> Doc:
    """Count the task's words in one file."""
    if _is_minified(data):
        return Doc(path)
    lowered = data.lower()
    places = {t.stem: found for t in task.terms if (found := _find(data, lowered, t))}
    if not places:
        return Doc(path, len(data))
    definitions = _DEFINITION.findall(data)
    joined = b"\n".join(definitions)
    joined_low = joined.lower()
    spelled = {}
    for name in task.names:
        raw = name.encode()
        if raw in data and (count := len(re.findall(rb"(?<![\w$])" + re.escape(raw) + rb"(?![\w$])", data))):
            spelled[name] = (count, raw in definitions)
    return Doc(
        path,
        len(data),
        {stem: len(found) for stem, found in places.items()},
        frozenset(t.stem for t in task.terms if t.stem in places and not t.exact and _find(joined, joined_low, t)),
        _count_pairs(data, places, task.pairs),
        spelled,
        _find_together(data, places),
    )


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


def _base_name(path: str) -> str:
    return os.path.splitext(path.rpartition("/")[2])[0]


def _add_relatives(scores: dict[str, float], kinds: dict[str, str | None], w: Weights) -> None:
    """Raise source files whose tests match, then those in a folder where other files match."""
    tests: dict[str, float] = {}
    for path, value in scores.items():
        if kinds[path] == "test":
            name = _TEST_AFFIX.sub("", _base_name(path)).lower()
            tests[name] = max(tests.get(name, 0.0), value)
    source = [path for path in scores if kinds[path] is None]
    folders: dict[str, list[float]] = {}
    for path in source:
        name = _base_name(path).lower()
        if name not in _ANY_NAME:
            scores[path] += w.tested * tests.get(name, 0.0)
        folders.setdefault(path.rpartition("/")[0], []).append(scores[path])
    best = {folder: sum(sorted(values)[-3:]) / 3 for folder, values in folders.items()}
    for path in source:
        scores[path] += w.neighbours * best[path.rpartition("/")[0]]


def set_aside(prompt: str, paths: Iterable[str]) -> set[str]:
    """The tests, docs, data files and migrations among *paths*, except the kind the task is about."""
    asked = {m.lower() for m in _WORD.findall(prompt)}
    about = {kind for kind, names in _ABOUT.items() if asked & names}
    return {path for path in paths if (kind := _kind(path)) is not None and kind not in about}


def _add_closeness(scores: dict[str, float], closeness: dict[str, float], paths: list[str], w: Weights) -> dict[str, float]:
    """Both rankings on a scale of 0 to 1, added up. A file no closer than the middle one gets nothing for it."""
    close = {p: max(closeness.get(p, 0.0), 0.0) for p in paths}
    if not scores:
        return {p: c for p, c in close.items() if c >= _CLOSE_ENOUGH}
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
    {path: how close in meaning} from meaning.py; a file that isn't in it isn't
    close.
    """
    w = weights
    docs = sorted(docs, key=lambda d: d.path)  # so sums add up in the same order every time
    terms = parse_task(prompt)
    sizes = [d.size for d in docs if d.size]
    average = sum(sizes) / len(sizes) if sizes else 1.0

    def rare(found: int) -> float:
        return math.log(1 + (len(docs) - found + 0.5) / (found + 0.5))

    def often(count: int, doc: Doc) -> float:
        return count * (w.k1 + 1) / (count + w.k1 * (1 - w.b + w.b * doc.size / average))

    scores: dict[str, float] = {}
    worth: dict[str, float] = {}
    words: dict[str, list[str]] = {}
    split = [(d.path.rpartition("/")[2].encode("utf-8", "replace"), d.path.rpartition("/")[0].encode("utf-8", "replace")) for d in docs]
    split_low = [(name.lower(), folders.lower()) for name, folders in split]
    for term in terms:
        hits = []
        for doc, (name, folders), (name_low, folders_low) in zip(docs, split, split_low):
            count = doc.counts.get(term.stem, 0)
            place = w.name if _find(name, name_low, term) else w.folder if _find(folders, folders_low, term) else 0.0
            if count or place:
                hits.append((doc, count, place))
        worth[term.stem] = idf = rare(len(hits)) ** w.rarity
        for doc, count, place in hits:
            gain = often(count, doc) if count else 0.0
            if term.stem in doc.defined:
                gain += w.definition
            scores[doc.path] = scores.get(doc.path, 0.0) + idf * (gain + place)
            words.setdefault(doc.path, []).append(term.word)

    # In every file below, some word of the task has already scored.
    for part, bonus in (("pairs", w.phrase), ("names", w.spelled)):
        found: dict = {}
        for doc in docs:
            for key, value in getattr(doc, part).items():
                found.setdefault(key, []).append((doc, value))
        for key in sorted(found):
            idf = rare(len(found[key]))
            for doc, value in found[key]:
                count, defined = value if part == "names" else (value, False)
                scores[doc.path] = scores.get(doc.path, 0.0) + bonus * idf * (often(count, doc) + defined)
    for doc in docs:
        if doc.together:
            scores[doc.path] += w.together * max(sum(sorted(worth[stem] for stem in stems)) for stems in doc.together)

    kinds = {d.path: _kind(d.path) for d in docs}
    aside = set_aside(prompt, kinds)
    for path in scores:
        if path in aside:
            scores[path] *= w.side
    _add_relatives(scores, kinds, w)
    for doc in docs:
        if doc.size and doc.path in scores:
            scores[doc.path] *= max(0.3, 1 + w.size * math.log(max(doc.size, 50) / average))
    if closeness:
        scores = _add_closeness(scores, closeness, list(kinds), w)

    # Rounded, so a last-digit difference between platforms can't change the order.
    order = sorted(scores, key=lambda p: (-round(scores[p], 9), p))
    chosen = dict.fromkeys(_mentioned(prompt, [d.path for d in docs]) + order)
    return [Match(p, tuple(dict.fromkeys(words.get(p, ())))) for p in list(chosen)[:max_files]]


# ---------------------------------------------------------------------------
# Searching a project
# ---------------------------------------------------------------------------


def _load(project_dir: Path, path: str, size: int, task: Task) -> tuple[Doc | None, bytes]:
    """One file, scanned, and its contents. None if it's gone since the scan; its path alone if it can't be read."""
    from contextzip.redact import is_spring_config, redact_spring_config

    try:
        with open(project_dir / path, "rb") as fh:
            data = fh.read(size + 1024)  # a bound, in case it's growing
    except FileNotFoundError:
        return None, b""
    except (OSError, ValueError):
        return Doc(path), b""
    if is_spring_config(path):
        # The ZIP gets these redacted too, so search what the ZIP will hold.
        data = redact_spring_config(path, data.decode("utf-8", "replace"))[0].encode("utf-8")
    return scan(path, data, task), data


def search(
    *,
    prompt: str,
    project_dir: Path,
    file_tree: list[tuple[str, int]],
    max_files: int | None = None,
    closeness: Callable[[str, Iterable[tuple[str, bytes]]], dict[str, float]] | None = None,
) -> list[Match]:
    """
    The files in *file_tree* that fit *prompt* best, best first, at most
    *max_files*. *file_tree* holds (path relative to *project_dir*, size)
    pairs the exclusion rules already let through; nothing else is read.
    Empty when no file fits.

    *closeness* is meaning.Model.closeness when smart search is on. It gets
    what this search reads anyway, without the tests, docs and data files.
    """
    from contextzip.redact import sensitive_paths

    limit = max_files if max_files and max_files > 0 else MAX_FILES
    task = read_task(prompt)
    if not task.terms:
        return rank(prompt, [Doc(path) for path, _ in file_tree], limit)
    paths = [path for path, _ in file_tree]
    secret = sensitive_paths(paths)
    aside = set_aside(prompt, paths) if closeness else set()
    docs: list[Doc] = []

    def read() -> Iterator[tuple[str, bytes]]:
        # One at a time: the scan has just opened every file, so threads only add overhead.
        for path, size in file_tree:
            if size > MAX_CONTENT_BYTES or path in secret:
                docs.append(Doc(path))  # never opened
                continue
            doc, data = _load(project_dir, path, size, task)
            if doc is not None:
                docs.append(doc)
                if doc.size and path not in aside:
                    yield path, data

    files = read()
    near = closeness(prompt, files) if closeness else None
    deque(files, maxlen=0)  # whatever closeness didn't ask for
    return rank(prompt, docs, limit, closeness=near)
