"""
Keyword search against keyword search plus meaning, on issue titles.

    python tools/search_bench/issues.py fetch --work DIR --group tune|fresh
    python tools/search_bench/issues.py run   --work DIR --group tune [--grid]
    python tools/search_bench/issues.py run   --work DIR --group fresh

issues.json holds the cases: the title of a closed issue, the commit that
fixed it, and the source files that commit changed. The project is the
commit's parent. Runs the code contextzip ships. Needs numpy, and the model
in DIR/models/potion.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
import types
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import bench

from contextzip.ai import local, meaning

CASES = json.loads((bench.HERE / "issues.json").read_text(encoding="utf-8"))
GRID = (0.2, 0.35, 0.5, 0.8, 1.2)


def released(tag: str):
    """contextzip/ai/local.py as it was in the release *tag*."""
    code = bench.git(bench.HERE, "show", f"{tag}:contextzip/ai/local.py").decode()
    module = types.ModuleType(f"local_{tag}")
    sys.modules[module.__name__] = module  # dataclasses look it up
    exec(compile(code, module.__name__, "exec"), module.__dict__)
    return module


def fetch(work: Path, spec: dict) -> None:
    path = bench.repo_dir(work, spec)
    depth = []
    if not (path / ".git").is_dir():
        bench.fetch(work, {**spec, "depth": 2})
        depth = ["--depth=2"]  # not on bench.py's clones: it would cut off the history they need
    url = f"https://github.com/{spec['repo']}"
    bench.git(path, "fetch", "-q", "--no-tags", *depth, url, spec["sha"], *[c["commit"] for c in spec["cases"]])


def run_repo(job: tuple[str, dict, list]) -> list[dict]:
    work, spec, settings = Path(job[0]), job[1], job[2]
    repo = bench.Repo(bench.repo_dir(work, spec))
    model = meaning.Model(work / "models/potion")
    old = released("v0.9.2")
    # The same file is in hundreds of cases: cut it and look its words up once.
    cut, tokens, cuts, known = meaning.chunks, model.tokens, {}, {}

    def chunks(path, data):
        key = (path, hash(data))
        if key not in cuts:
            cuts[key] = cut(path, data)
        return cuts[key]

    def cached(text):
        if text not in known:
            known[text] = tokens(text)
        return known[text]

    meaning.chunks, model.tokens = chunks, cached
    rows = []
    for case in spec["cases"]:
        tree = repo.tree(case["commit"] + "^1")
        repo.load({sha for sha, size in tree.values() if size <= local.MAX_CONTENT_BYTES})
        tree = {rel: v for rel, v in tree.items() if b"\0" not in repo.blobs.get(v[0], b"")[:512]}
        answers = [a for a in case["answers"] if a in tree]
        task = local.read_task(case["title"])
        if not answers or not task.terms:
            continue
        data = {rel: repo.blobs.get(sha, b"") for rel, (sha, _) in tree.items()}
        docs = [local.scan(rel, data[rel], task) for rel in tree]
        old_docs = [old.scan(rel, data[rel], list(task.terms)) for rel in tree]
        aside = local.set_aside(case["title"], data)
        near = model.closeness(case["title"], [(d.path, data[d.path]) for d in docs if d.size and d.path not in aside])
        for name, weights in settings:
            started = time.perf_counter()
            if name == "words, 0.9.2":
                found = old.rank(case["title"], old_docs, 12)
            else:
                found = local.rank(case["title"], docs, 12, weights or local.WEIGHTS, near if weights else None)
            rows.append(
                {
                    "repo": spec["repo"], "title": case["title"], "same_author": case["same_author"], "answers": answers,
                    "method": name, "got": [m.path for m in found], "ms": (time.perf_counter() - started) * 1000,
                }
            )  # fmt: skip
    return rows


def show(rows: list[dict]) -> None:
    by: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by[r["method"]].append(r)
    base = by["words"]
    repos = sorted({r["repo"] for r in base})
    print("| Method | Cases | R@5 | R@8 | R@12 | First right | R@8 minus words, points (95% interval) |\n|---|--:|--:|--:|--:|--:|--:|")
    for name, got in by.items():
        per = [bench.score([r for r in got if r["repo"] == repo]) for repo in repos]
        cells = " | ".join(f"{sum(s[k] for s in per) / len(per) * 100:.1f}" for k in ("r5", "r8", "r12", "first"))
        gaps = {repo: [bench.recall([a], 8) - bench.recall([b], 8) for a, b in zip(got, base) if a["repo"] == repo] for repo in repos}

        def mean(pick) -> float:
            return sum(sum(pick(g)) / len(g) for g in gaps.values()) / len(gaps) * 100

        rng = random.Random(1)
        spread = sorted(mean(lambda g: rng.choices(g, k=len(g))) for _ in range(1000))
        print(f"| {name} | {len(got)} | {cells} | {mean(lambda g: g):+.1f} ({spread[25]:+.1f} to {spread[974]:+.1f}) |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fetch", "run"))
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--group", choices=("tune", "fresh", "final"), required=True)
    parser.add_argument("--grid", action="store_true", help="compare settings; tune only")
    args = parser.parse_args()
    if args.command == "fetch":
        for spec in CASES[args.group]:
            fetch(args.work, spec)
        return
    if args.grid and args.group == "final":
        parser.error("settings are never chosen on final")
    settings: list = [("words", None), ("words, 0.9.2", None), ("words and meaning", local.WEIGHTS)]
    if args.grid:
        settings += [(f"meaning {w}", replace(local.WEIGHTS, meaning=w)) for w in GRID]
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows = [r for part in pool.map(run_repo, [(str(args.work), s, settings) for s in CASES[args.group]]) for r in part]
    (args.work / f"issues-{args.group}.json").write_text(json.dumps(rows), encoding="utf-8")
    show(rows)
    if not args.grid:
        for label, same in (("Title by someone else", False), ("Title by the author of the fix", True)):
            some = [r for r in rows if r["same_author"] == same]
            n = len(some) // len(settings)
            print(f"\n{label} ({n}): " + ", ".join(f"{m} {bench.recall([r for r in some if r['method'] == m], 8) * 100:.1f}" for m, _ in settings))
        for repo in sorted({r["repo"] for r in rows}):
            print(repo, ", ".join(f"{m} {bench.recall([r for r in rows if r['method'] == m and r['repo'] == repo], 8) * 100:.0f}" for m, _ in settings))


if __name__ == "__main__":
    main()
