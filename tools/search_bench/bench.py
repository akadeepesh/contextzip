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
import random
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import replace
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE))

import names_baseline  # noqa: E402

from contextzip import detector, filters  # noqa: E402
from contextzip.ai import local  # noqa: E402

MAX_CASES = 120  # per repository, newest first
MAX_ANSWERS = 5  # a commit that changed more source files isn't one focused task
CUTOFFS = (5, 8, 12)

SOURCE = frozenset(
    ".py .js .jsx .mjs .cjs .ts .tsx .go .rs .rb .erb .rake .java .kt .php .vue .svelte .c .h .cc .cpp .cs .swift".split()
)
TEST_OR_DOC_DIRS = frozenset(
    "test tests __tests__ spec specs testdata testing fixtures e2e cypress docs doc documentation examples example "
    "benchmark benchmarks bench".split()
)
# Test folders with names only these repositories use.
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
STOP = names_baseline._STOPWORDS | frozenset(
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


def by_name(prompt: str, sizes: dict[str, int], docs: list[local.Doc]) -> list[str]:
    """0.9.1's fallback when Gemini was rate limited: file and folder names only."""
    return names_baseline.select_files(prompt=prompt, file_tree=list(sizes.items()), max_files=max(CUTOFFS))


def by_local(prompt: str, sizes: dict[str, int], docs: list[local.Doc], weights: local.Weights = local.WEIGHTS) -> list[str]:
    """What contextzip ships: contextzip.ai.local."""
    return [m.path for m in local.rank(prompt, docs, max(CUTOFFS), weights)]


def variant(**changes) -> Callable:
    return partial(by_local, weights=replace(local.WEIGHTS, **changes))


METHODS: dict[str, Callable] = {"names": by_name, "local": by_local}
# Compared by "tune". Never look at the report repositories to choose between these.
VARIANTS: dict[str, Callable] = {
    "local": by_local,
    "definition 0": variant(definition=0.0),
    "definition 0.5": variant(definition=0.5),
    "definition 2": variant(definition=2.0),
    "name 1, folder 0.5": variant(name=1.0, folder=0.5),
    "name 3, folder 1.5": variant(name=3.0, folder=1.5),
    "folder 0.5": variant(folder=0.5),
    "b 0.5": variant(b=0.5),
    "b 0.75": variant(b=0.75),
    "k1 0.8": variant(k1=0.8),
    "k1 2": variant(k1=2.0),
    "side 0.4": variant(side=0.4),
    "side 1": variant(side=1.0),
}


# ---------------------------------------------------------------------------
# Running
# ---------------------------------------------------------------------------


def run_repo(job: tuple[str, dict, bool]) -> dict:
    work, spec, tuning = job
    methods = VARIANTS if tuning else METHODS
    repo = Repo(repo_dir(Path(work), spec))
    cases, dropped = repo.cases()
    binary: dict[str, bool] = {}
    rows, sizes = [], []
    for case in cases:
        everything = repo.tree(case["parent"])
        case["answers"] = [a for a in case["answers"] if a in everything]
        if not case["answers"]:
            dropped["not in parent"] += 1
            continue
        repo.load({sha for sha, size in everything.values() if size <= local.MAX_CONTENT_BYTES})
        for sha, _ in everything.values():
            if sha not in binary:
                binary[sha] = b"\0" in repo.blobs.get(sha, b"")[:512]
        everything = {rel: v for rel, v in everything.items() if not binary[v[0]]}  # neither method picks these
        terms = local.parse_task(case["prompt"])
        docs = {rel: local.scan(rel, repo.blobs[sha], terms) if sha in repo.blobs else local.Doc(rel) for rel, (sha, _) in everything.items()}
        sizes.append(len(everything))
        pools = {"all": everything, "source": {rel: v for rel, v in everything.items() if is_source(rel)}}
        for pool, files in pools.items():
            sizes_of, pool_docs = {rel: size for rel, (_, size) in files.items()}, [docs[rel] for rel in files]
            for method, select in methods.items():
                started = time.perf_counter()
                got = select(case["prompt"], sizes_of, pool_docs)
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


def recall(rows: list[dict], k: int) -> float:
    return sum(len(set(r["got"][:k]) & set(r["answers"])) / len(r["answers"]) for r in rows) / max(len(rows), 1)


def score(rows: list[dict]) -> dict:
    n = len(rows)
    if not n:
        return {"n": 0}
    out = {"n": n}
    for k in CUTOFFS:
        out[f"r{k}"] = recall(rows, k)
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
    jobs = [(str(work), r, False) for r in load_repos(group)]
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


def cmd_tune(work: Path) -> None:
    """Every variant on the tune repositories, each repository counting the same."""
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = [row for r in pool.map(run_repo, [(str(work), r, True) for r in load_repos("tune")]) for row in r["rows"]]
    print("| Variant | R@5 | R@8 | R@10 | R@12 | First right | Files returned (of 10) | Source only R@8 |\n|---|--:|--:|--:|--:|--:|--:|--:|")
    for method in VARIANTS:
        per, source = [], []
        for repo in sorted({r["repo"] for r in rows}):
            mine = [r for r in rows if r["repo"] == repo and r["method"] == method]
            s = score([r for r in mine if r["pool"] == "all"])
            s["r10"] = recall([r for r in mine if r["pool"] == "all"], 10)
            s["files"] = sum(len(r["got"][:10]) for r in mine if r["pool"] == "all") / s["n"]
            per.append(s)
            source.append(recall([r for r in mine if r["pool"] == "source"], 8))
        mean = {k: sum(s[k] for s in per) / len(per) for k in per[0]}
        cells = [f"{mean[k] * 100:.1f}" for k in ("r5", "r8", "r10", "r12", "first")]
        print(f"| {method} | " + " | ".join(cells) + f" | {mean['files']:.1f} | {sum(source) / len(source) * 100:.1f} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fetch", "tune", "run", "speed"))
    parser.add_argument("--work", type=Path, required=True, help="folder for the clones and results")
    parser.add_argument("--group", choices=("tune", "report"))
    args = parser.parse_args()
    if args.command == "fetch":
        with ThreadPoolExecutor(7) as pool:
            for name in pool.map(lambda r: fetch(args.work, r), load_repos(args.group)):
                print("fetched", name)
    elif args.command == "tune":
        cmd_tune(args.work)
    elif args.command == "run":
        cmd_run(args.work, args.group)
    else:
        from speed import cmd_speed

        cmd_speed([(r["repo"], repo_dir(args.work, r)) for r in load_repos(args.group)])


if __name__ == "__main__":
    main()
