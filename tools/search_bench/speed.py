"""
Times two ways to search a checkout: count every word of every file (what an
index needs), or look only for the prompt's words (needs no index or cache).
Checks that both find the same counts. Run through bench.py speed.
"""

from __future__ import annotations

import re
import time
from collections import Counter
from pathlib import Path

from bench import _PART, MAX_CONTENT_BYTES, Repo, query_words, split_words, stem

PROMPT = "fix the login timeout when a session cookie expires"


def count_all(text: str, wanted: list[str]) -> dict[str, int]:
    counts: Counter = Counter()
    for word, n in Counter(split_words(text)).items():
        counts[stem(word)] += n
    return {w: counts[w] for w in wanted if counts[w]}


def finder(wanted: list[str]) -> re.Pattern[bytes]:
    # "query" is the stem of "queries": look for what the two share.
    needles = sorted({w[:-1] if w.endswith("y") and len(w) > 3 else w for w in wanted}, key=lambda w: (-len(w), w))
    return re.compile(b"|".join(re.escape(n.encode()) for n in needles))


def count_wanted(data: bytes, wanted: set[str], find: re.Pattern[bytes]) -> dict[str, int]:
    """The same counts, looking only where a wanted word could start. ASCII, like the stemmer."""
    lowered = data.lower()
    counts: dict[str, int] = {}
    text = None
    for hit in find.finditer(lowered):
        if text is None:
            text = data.decode("latin-1")  # one character per byte, so offsets match
        at = hit.start()
        part = _PART.match(text, at)
        if part is None:
            continue
        # A word starts here only if the character before can't belong to it.
        if at and text[at - 1].isascii() and text[at - 1].isalpha():
            before, here = text[at - 1], text[at]
            if here.islower() or (before.isupper() and not (part.end() - at > 1 and text[at + 1].islower())):
                continue
        word = stem(part.group().lower())
        if word in wanted:
            counts[word] = counts.get(word, 0) + 1
    return counts


def cmd_speed(repos: list[tuple[str, Path]]) -> None:
    wanted = query_words(PROMPT)
    find = finder(wanted)
    print("| Repo | Files | MB | Read (warm) | Count every word | Only the prompt's words | Same counts |")
    print("|---|--:|--:|--:|--:|--:|---|")
    for name, path in repos:
        repo = Repo(path)
        files = [path / rel for rel in repo.tree("HEAD")]
        files = [p for p in files if p.is_file() and p.stat().st_size <= MAX_CONTENT_BYTES]
        for p in files:  # warm the disk cache, so only the methods differ
            p.read_bytes()
        t0 = time.perf_counter()
        data = [p.read_bytes() for p in files]
        t1 = time.perf_counter()
        full = [count_all(d.decode("latin-1"), wanted) for d in data]
        t2 = time.perf_counter()
        quick = [count_wanted(d, set(wanted), find) for d in data]
        t3 = time.perf_counter()
        differ = sum(a != b for a, b in zip(full, quick))
        print(
            f"| {name} | {len(files)} | {sum(map(len, data)) / 1e6:.0f} | {t1 - t0:.2f} s | {t2 - t1:.2f} s | {t3 - t2:.2f} s | "
            f"{'yes' if not differ else f'no, {differ} files'} |"
        )
