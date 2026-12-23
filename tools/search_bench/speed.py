"""Times a whole local search of each checkout, file reads included. Run through bench.py speed."""

from __future__ import annotations

import time
from pathlib import Path

from bench import Repo

from contextzip.ai import local

PROMPTS = {
    "typical": "fix the login timeout when a session cookie expires",
    "very common words": "return the name of the error in self import value list",
}


def cmd_speed(repos: list[tuple[str, Path]]) -> None:
    print("| Repo | Files | MB | " + " | ".join(PROMPTS) + " |")
    print("|---|--:|--:|" + "--:|" * len(PROMPTS))
    for name, path in repos:
        tree = [(rel, size) for rel, (_sha, size) in Repo(path).tree("HEAD").items()]
        cells = []
        for prompt in PROMPTS.values():
            times = []
            for _ in range(3):
                started = time.perf_counter()
                local.search(prompt=prompt, project_dir=path, file_tree=tree)
                times.append(time.perf_counter() - started)
            cells.append(f"{sorted(times)[1]:.2f} s")
        print(f"| {name} | {len(tree)} | {sum(size for _, size in tree) / 1e6:.0f} | " + " | ".join(cells) + " |")
