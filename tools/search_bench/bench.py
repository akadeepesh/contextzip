"""
Measures how well a file-selection method finds the files a task needs.

    python tools/search_bench/bench.py fetch --work DIR
    python tools/search_bench/bench.py run   --work DIR [--group tune|report]
    python tools/search_bench/bench.py speed --work DIR

Each case is a past commit: the commit's subject is the prompt, the parent
commit is the project, and the source files the commit changed are the right
answer. repos.json pins every repository to a commit. Only "tune" repos may
be used to choose settings; "report" repos are for the published numbers.

See README.md here for what the numbers do and don't show. This is not part
of the contextzip package.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from contextzip import detector, filters  # noqa: E402
from contextzip.ai import heuristic  # noqa: E402

MAX_CASES = 120  # per repository, newest first
MAX_ANSWERS = 5  # a commit that changed more source files isn't one focused task
CUTOFFS = (5, 8, 12)
MAX_CONTENT_BYTES = 1024 * 1024

SOURCE = frozenset(
    ".py .js .jsx .mjs .cjs .ts .tsx .go .rs .rb .erb .rake .java .kt .php .vue .svelte .c .h .cc .cpp .cs .swift".split()
)
TEST_OR_DOC_DIRS = frozenset(
    "test tests __tests__ spec specs testdata testing fixtures e2e cypress docs doc documentation examples example "
    "benchmark benchmarks bench".split()
)
# Test folders with names only these repositories use. For judging answers, never for ranking.
EXTRA_TEST_DIRS = frozenset("runtime-tests test-shrinker test-graal-native-image test-jpms".split())
TEST_NAME = re.compile(r"^(test_.*|conftest|.*_test|.*_spec|.*\.(test|spec|cy|test-d|bench)|.*Tests?)$")
# Commits that aren't tasks someone would describe to an AI.
CHORE = re.compile(
    r"^(merge|revert|release|bump|version|v?\d+\.\d+|prepare|chore\(deps|build\(deps|chore\(release|update dependenc|"
    r"update changelog|history|\[?\d+\.\d+\.x\]?.*(bump|release)|apply fixes|fix code styling|update facade)|"
    r"\bbump(ed)?\b.*\b(from|to|version)\b|dependabot|renovate|\btypos?\b|\blint(er|ing)?\b",
    re.I,
)


# ---------------------------------------------------------------------------
# Repositories
# ---------------------------------------------------------------------------


def load_repos(group: str | None) -> list[dict]:
    data = json.loads((HERE / "repos.json").read_text(encoding="utf-8"))
    return [{**r, "group": g} for g in ("tune", "report") if group in (None, g) for r in data[g]]


def repo_dir(work: Path, repo: dict) -> Path:
    return work / "repos" / repo["repo"].replace("/", "__")


def git(cwd: Path, *args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, input=stdin, capture_output=True, check=True).stdout


def fetch(work: Path, repo: dict) -> str:
    path = repo_dir(work, repo)
    if not (path / ".git").is_dir():
        path.mkdir(parents=True, exist_ok=True)
        git(path, "init", "-q")
        git(path, "config", "core.longpaths", "true")
        git(path, "config", "core.autocrlf", "false")
        git(path, "config", "core.symlinks", "false")
    url = f"https://github.com/{repo['repo']}"
    git(path, "fetch", "-q", "--no-tags", f"--depth={repo['depth']}", url, repo["sha"])
    git(path, "checkout", "-q", "-f", repo["sha"])
    return repo["repo"]


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------

_PART = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
STOP = heuristic._STOPWORDS | frozenset(
    "are was not when if as by we you should can will only also some all into than then instead so no don allow support "
    "ensure using used uses more".split()
)


def split_words(text: str) -> list[str]:
    """camelCase, PascalCase, snake_case and kebab-case split into lowercase words."""
    return [w.lower() for w in _PART.findall(text)]


def stem(word: str) -> str:
    """Drop common English endings, so "limits", "limited" and "limiting" match."""
    if len(word) > 4:
        for ending, repl in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
            if word.endswith(ending) and not word.endswith("ss") and len(word) - len(ending) >= 3:
                word = word[: -len(ending)] + repl
                break
        if word.endswith("e") and len(word) > 4:
            word = word[:-1]
    return word


def query_words(prompt: str) -> list[str]:
    words = [w for w in split_words(prompt) if len(w) >= 2 and w not in STOP and not w.isdigit()]
    return list(dict.fromkeys(stem(w) for w in words))


# ---------------------------------------------------------------------------
# Cases
# ---------------------------------------------------------------------------


def is_test_or_doc(rel: str) -> bool:
    parts = rel.split("/")
    name = parts[-1].rsplit(".", 1)[0]
    return any(p.lower() in TEST_OR_DOC_DIRS for p in parts[:-1]) or bool(TEST_NAME.match(name))


def is_source(rel: str) -> bool:
    """A file that can be a right answer."""
    if any(p in EXTRA_TEST_DIRS for p in rel.split("/")[:-1]):
        return False
    return is_code(rel)


def is_code(rel: str) -> bool:
    """What a ranking method may know: source code that isn't a test or an example."""
    return Path(rel).suffix.lower() in SOURCE and not is_test_or_doc(rel)


def names_a_file(prompt: str, answers: list[str]) -> bool:
    """True if every word of a changed file's name is in the prompt."""
    words = {stem(w) for w in split_words(prompt)}
    for rel in answers:
        name = [stem(w) for w in split_words(Path(rel).stem)]
        if name and all(w in words for w in name):
            return True
    return False


class Repo:
    """One pinned repository: the files a run would include, at any commit, and their contents."""

    def __init__(self, path: Path):
        self.path = path
        rules = detector.detect(path).rule_modules
        # The same rules a real run builds, from the pinned checkout.
        self.spec = filters.build_spec(rule_modules=rules, gitignore_path=path / ".gitignore")
        self.included: dict[str, bool] = {}
        self.blobs: dict[str, bytes] = {}

    def is_included(self, rel: str) -> bool:
        hit = self.included.get(rel)
        if hit is None:
            hit = not (self.spec.match_file(rel) or filters._any_parent_excluded(Path(rel), self.spec))
            self.included[rel] = hit
        return hit

    def tree(self, commit: str) -> dict[str, tuple[str, int]]:
        """{path: (blob sha, size)} of the files contextzip would include at *commit*."""
        out = {}
        for entry in git(self.path, "ls-tree", "-r", "-l", "-z", commit).split(b"\0"):
            if not entry:
                continue
            meta, _, name = entry.partition(b"\t")
            mode, kind, sha, size = meta.split()
            rel = name.decode("utf-8", "replace")
            if kind == b"blob" and mode != b"120000" and self.is_included(rel):
                out[rel] = (sha.decode(), int(size))
        return out

    def load(self, shas: set[str]) -> None:
        todo = sorted(shas - self.blobs.keys())
        if not todo:
            return
        data = git(self.path, "cat-file", "--batch", stdin="\n".join(todo).encode() + b"\n")
        pos = 0
        for sha in todo:
            end = data.index(b"\n", pos)
            size = int(data[pos:end].split()[2])
            self.blobs[sha] = data[end + 1 : end + 1 + size]
            pos = end + 2 + size

    def cases(self) -> tuple[list[dict], Counter]:
        raw = git(self.path, "log", "--no-merges", "--name-status", "-M", "--format=%x01%H%x02%P%x02%s").decode("utf-8", "replace")
        shallow = self.path / ".git" / "shallow"
        cut = set(shallow.read_text().split()) if shallow.is_file() else set()
        found: list[dict] = []
        dropped: Counter = Counter()
        for chunk in raw.split("\x01")[1:]:
            if len(found) >= MAX_CASES:
                break
            head, _, body = chunk.partition("\n")
            sha, parents, subject = head.split("\x02", 2)
            if not parents or sha in cut:
                continue
            prompt = re.sub(r"\s*\(#\d+\)|\s*#\d+\b", "", subject).strip()
            if CHORE.search(prompt):
                dropped["chore"] += 1
                continue
            changed = []
            for line in body.splitlines():
                cols = line.split("\t")
                if len(cols) >= 2 and cols[0][:1] in "MDR":  # it existed before the commit
                    changed.append(cols[1])
            answers = [rel for rel in changed if is_source(rel) and self.is_included(rel)]
            if not answers:
                dropped["no source file"] += 1
            elif len(answers) > MAX_ANSWERS:
                dropped["too many files"] += 1
            elif len(query_words(prompt)) < 2:
                dropped["prompt too short"] += 1
            else:
                found.append(
                    {"sha": sha, "parent": parents.split()[0], "prompt": prompt, "answers": answers, "named": names_a_file(prompt, answers)}
                )
        return found, dropped


# ---------------------------------------------------------------------------
# Methods. Each takes the same candidate files and returns paths, best first.
# ---------------------------------------------------------------------------


class Index:
    """Word counts per blob, shared by every commit of a repository."""

    def __init__(self, repo: Repo):
        self.repo = repo
        self.words: dict[str, Counter] = {}
        self.length: dict[str, int] = {}
        self.binary: set[str] = set()
        self.path_words: dict[str, tuple[set[str], set[str]]] = {}

    def add(self, files: dict[str, tuple[str, int]]) -> None:
        self.repo.load({sha for sha, size in files.values() if sha not in self.words and size <= MAX_CONTENT_BYTES})
        for rel, (sha, _size) in files.items():
            if rel not in self.path_words:
                folders, _, name = rel.rpartition("/")
                self.path_words[rel] = ({stem(w) for w in split_words(name)}, {stem(w) for w in split_words(folders)})
            if sha in self.words:
                continue
            data = self.repo.blobs.get(sha, b"")
            if b"\0" in data[:512]:
                self.binary.add(sha)
                data = b""
            counts: Counter = Counter()
            for word, n in Counter(split_words(data.decode("utf-8", "replace"))).items():
                counts[stem(word)] += n
            self.words[sha] = counts
            self.length[sha] = sum(counts.values())
            self.repo.blobs[sha] = b""  # counted; free the text


def by_name(case: dict, files: dict, index: Index) -> list[str]:
    """Today's fallback when Gemini is rate limited: contextzip.ai.heuristic."""
    tree = [(rel, size) for rel, (sha, size) in files.items() if sha not in index.binary]
    return heuristic.select_files(prompt=case["prompt"], file_tree=tree, max_files=max(CUTOFFS))


def bm25(case: dict, files: dict, index: Index, *, path: float = 0.0, side: float = 1.0, by_size: bool = False) -> list[str]:
    """
    BM25 over contents. *path* is the bonus for a prompt word in the file's
    name (half for its folders). *side* scales down everything that isn't
    code. *by_size* takes a file's length in bytes instead of words, so
    nothing but the prompt's words has to be counted.
    """
    k1, b = 1.2, 0.75
    length = dict(files.values()) if by_size else index.length
    readable = [length[sha] for sha, _ in files.values() if index.length[sha]]
    average = sum(readable) / max(len(readable), 1) or 1.0
    scores: dict[str, float] = defaultdict(float)
    for word in query_words(case["prompt"]):
        found = []
        for rel, (sha, _size) in files.items():
            tf = index.words[sha].get(word, 0)
            name, folders = index.path_words[rel]
            share = (1.0 if word in name else 0.5 if word in folders else 0.0) if path else 0.0
            if tf or share:
                found.append((rel, tf, share, length[sha]))
        idf = math.log(1 + (len(files) - len(found) + 0.5) / (len(found) + 0.5))
        for rel, tf, share, size in found:
            scores[rel] += idf * (tf * (k1 + 1) / (tf + k1 * (1 - b + b * size / average)) + path * share)
    ranked = sorted((-s * (1.0 if is_code(rel) else side), rel) for rel, s in scores.items())
    return [rel for _s, rel in ranked[: max(CUTOFFS)]]


METHODS = {
    "names": by_name,
    "bm25": bm25,
    "bm25+path": lambda c, f, i: bm25(c, f, i, path=2.0),
    "bm25+path+side": lambda c, f, i: bm25(c, f, i, path=2.0, side=0.5),
    "same, no index": lambda c, f, i: bm25(c, f, i, path=2.0, side=0.5, by_size=True),
}


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------


def run_repo(job: tuple[str, dict]) -> dict:
    work, spec = job
    repo = Repo(repo_dir(Path(work), spec))
    cases, dropped = repo.cases()
    index = Index(repo)
    rows, sizes = [], []
    for case in cases:
        everything = repo.tree(case["parent"])
        case["answers"] = [a for a in case["answers"] if a in everything]
        if not case["answers"]:
            dropped["not in parent"] += 1
            continue
        index.add(everything)
        sizes.append(len(everything))
        pools = {"all": everything, "source": {rel: v for rel, v in everything.items() if is_source(rel)}}
        for pool, files in pools.items():
            for method, select in METHODS.items():
                started = time.perf_counter()
                got = select(case, files, index)
                rows.append(
                    {
                        "repo": spec["repo"],
                        "group": spec["group"],
                        "sha": case["sha"],
                        "prompt": case["prompt"],
                        "answers": case["answers"],
                        "named": case["named"],
                        "pool": pool,
                        "method": method,
                        "got": got,
                        "ms": (time.perf_counter() - started) * 1000,
                    }
                )
    return {"repo": spec["repo"], "group": spec["group"], "lang": spec["lang"], "files": max(sizes, default=0), "dropped": dict(dropped), "rows": rows}


def score(rows: list[dict]) -> dict:
    n = len(rows)
    if not n:
        return {"n": 0}
    out = {"n": n}
    for k in CUTOFFS:
        out[f"r{k}"] = sum(len(set(r["got"][:k]) & set(r["answers"])) / len(r["answers"]) for r in rows) / n
    out["first"] = sum(bool(r["got"]) and r["got"][0] in r["answers"] for r in rows) / n
    out["empty"] = sum(not r["got"] for r in rows) / n
    out["miss8"] = sum(not set(r["got"][:8]) & set(r["answers"]) for r in rows) / n
    out["ms"] = sorted(r["ms"] for r in rows)[n // 2]
    return out


def show(title: str, groups: list[tuple[str, list[dict]]]) -> None:
    print(f"\n{title}\n")
    print("| | Method | Cases | R@5 | R@8 | R@12 | First right | No result | None in top 8 |")
    print("|---|---|--:|--:|--:|--:|--:|--:|--:|")
    for label, rows in groups:
        for method in METHODS:
            s = score([r for r in rows if r["method"] == method])
            if s["n"]:
                pct = [f"{s[k] * 100:.0f}%" for k in ("r5", "r8", "r12", "first", "empty", "miss8")]
                print(f"| {label} | {method} | {s['n']} | " + " | ".join(pct) + " |")


def average_of_repos(rows: list[dict]) -> None:
    """Every repository counts the same, however many cases it has."""
    repos = sorted({r["repo"] for r in rows})
    for method in METHODS:
        per = [score([r for r in rows if r["repo"] == repo and r["method"] == method]) for repo in repos]
        cells = [f"{sum(s[k] for s in per) / len(per) * 100:.1f}%" for k in ("r5", "r8", "r12", "first", "empty", "miss8")]
        print(f"| mean of {len(repos)} repos | {method} | {sum(s['n'] for s in per)} | " + " | ".join(cells) + " |")


def differences(rows: list[dict]) -> None:
    """Recall at 8 of each method minus "names", case by case, with a 95% bootstrap interval."""
    cases: dict[tuple, dict[str, float]] = defaultdict(dict)
    for r in rows:
        cases[(r["repo"], r["sha"])][r["method"]] = score([r])["r8"]
    rng = random.Random(1)
    for method in list(METHODS)[1:]:
        gaps = [c[method] - c["names"] for c in cases.values()]
        means = sorted(sum(rng.choices(gaps, k=len(gaps))) / len(gaps) for _ in range(1000))
        print(f"- {method} minus names: {sum(gaps) / len(gaps) * 100:+.1f} points ({means[25] * 100:+.1f} to {means[974] * 100:+.1f})")


def cmd_run(work: Path, group: str | None) -> None:
    jobs = [(str(work), r) for r in load_repos(group)]
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=min(5, len(jobs))) as pool:
        results = list(pool.map(run_repo, jobs))
    rows = [row for r in results for row in r["rows"]]
    (work / f"results-{group or 'all'}.json").write_text(json.dumps(rows), encoding="utf-8")
    print("| Repo | Language | Set | Files | Cases | Name a file | Left out |\n|---|---|---|--:|--:|--:|---|")
    for r in results:
        mine = [x for x in r["rows"] if x["method"] == "names" and x["pool"] == "all"]
        left = ", ".join(f"{k} {v}" for k, v in sorted(r["dropped"].items()))
        print(f"| {r['repo']} | {r['lang']} | {r['group']} | {r['files']} | {len(mine)} | {sum(x['named'] for x in mine)} | {left} |")
    for g in ("tune", "report"):
        mine = [r for r in rows if r["group"] == g]
        if not mine:
            continue
        repos = [r["repo"] for r in results if r["group"] == g]
        everything = [r for r in mine if r["pool"] == "all"]
        show(f"## {g}: every included file is a candidate (what a real run does)", [(repo, [r for r in everything if r["repo"] == repo]) for repo in repos])
        average_of_repos(everything)
        show(f"## {g}: prompt names a changed file, or not", [("names it", [r for r in everything if r["named"]]), ("doesn't", [r for r in everything if not r["named"]])])
        show(f"## {g}: only source files are candidates", [])
        source_only = [r for r in mine if r["pool"] == "source"]
        average_of_repos(source_only)
        print("\nRecall at 8, every file a candidate:")
        differences(everything)
        print("\nRecall at 8, only source files:")
        differences(source_only)
    print(f"\n{time.perf_counter() - started:.0f} s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fetch", "run", "speed"))
    parser.add_argument("--work", type=Path, required=True, help="folder for the clones and results")
    parser.add_argument("--group", choices=("tune", "report"))
    args = parser.parse_args()
    if args.command == "fetch":
        with ThreadPoolExecutor(7) as pool:
            for name in pool.map(lambda r: fetch(args.work, r), load_repos(args.group)):
                print("fetched", name)
    elif args.command == "run":
        cmd_run(args.work, args.group)
    else:
        from speed import cmd_speed

        cmd_speed([(r["repo"], repo_dir(args.work, r)) for r in load_repos(args.group)])


if __name__ == "__main__":
    main()
