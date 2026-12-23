# File search benchmark

Measures how often a method picks the files a task needs. Used to develop
`--prompt`; not part of the package.

```bash
python tools/search_bench/bench.py fetch --work DIR    # about 130 MB of clones, 300 MB on disk
python tools/search_bench/bench.py run --work DIR --group tune
python tools/search_bench/bench.py run --work DIR --group report
python tools/search_bench/bench.py speed --work DIR
```

## Method

Each case is a past commit. Its subject line is the prompt, its parent is the
project, and the source files it changed are the right answer.

- `repos.json` pins 14 repositories in 7 languages to a commit. Settings may
  be chosen on the 6 `tune` repositories only. Published numbers come from the
  8 `report` repositories.
- Up to 120 commits per repository, newest first. Left out: merges, releases,
  dependency bumps, typo and lint commits, commits that change no existing
  source file, commits that change more than 5, and subjects with fewer than
  two searchable words. Each run prints how many.
- Every method gets the same files: the ones contextzip's own rules include.
  "Every included file" keeps tests, docs and config as candidates, like a
  real run. "Only source files" removes them.
- R@8 is the share of the right files found in the first 8. Repositories are
  averaged with equal weight.

## Baseline

The 8 `report` repositories, 951 commits, every included file a candidate:

| Method | R@5 | R@8 | R@12 | First right | No result |
|---|--:|--:|--:|--:|--:|
| Names only (0.9.1's fallback when Gemini is rate limited) | 33% | 38% | 42% | 21% | 5% |
| BM25 on contents | 52% | 59% | 63% | 28% | 0% |
| BM25, with names and folders, tests and docs ranked lower | 70% | 76% | 80% | 47% | 0% |
| The same, without an index (file length in bytes) | 70% | 76% | 80% | 47% | 0% |

The last three are prototypes in `bench.py`, not what contextzip ships.
Gemini hasn't been measured.

Prompts that name a changed file are easier. R@8 without them (631 commits)
is 21% for names only and 71% for the last row; with them (320 commits), 71%
and 87%.

## What this doesn't show

- Commit subjects are written after the change, by people who know the code.
  They share more words with it than a real prompt does, so real use will
  score lower.
- Right answers are never tests or docs, so ranking those lower helps the
  score by design. With only source files as candidates, R@8 is 44% for names
  only and 77% for the last row.
- A file someone needed to read but didn't change counts as wrong.
- The repositories are popular open-source projects.
- The exclusion rules come from the pinned commit and are applied to older ones.
