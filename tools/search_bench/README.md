# File search benchmark

Measures how often a method picks the files a task needs. Used to develop
`--prompt`; not part of the package.

```bash
python tools/search_bench/bench.py fetch --work DIR    # about 130 MB of clones, 300 MB on disk
python tools/search_bench/bench.py tune --work DIR     # compare settings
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

## Results

The 8 `report` repositories, 951 commits, every included file a candidate:

| Method | R@5 | R@8 | R@12 | First right | No result |
|---|--:|--:|--:|--:|--:|
| `names`: file and folder names only (0.9.1's fallback when Gemini was rate limited) | 33% | 38% | 42% | 21% | 5% |
| `local`: contextzip's search | 72% | 76% | 80% | 49% | 0% |

The gap at 8 is 38.7 points (95% interval 35.5 to 41.9). Gemini hasn't been
measured.

| | Commits | `names` R@8 | `local` R@8 |
|---|--:|--:|--:|
| Prompt names a changed file | 320 | 71% | 87% |
| Prompt doesn't | 631 | 21% | 71% |

## What was tried

`tune` compares settings on the `tune` repositories. Changes in R@8 there:

- Kept: a bonus for defining a matched word (+1.2), numbered migration files
  ranked lower like tests (+1.2), less weight on file length (+0.3 at 8, +0.7
  at 5).
- Dropped: adding the files that the best matches import (+0.4 at 8, interval
  -0.2 to +0.9; +0.8 at 10), a bonus for matching more of the words (-0.4),
  cutting off low scores (-0.2 to -1.2).
- No index: looking only for the prompt's words gives the same counts as
  indexing every word. Measuring file length in bytes instead of words cost
  0.3 points on the `report` repositories.

## Embeddings: tried, not shipped

Keyword search can't link "sign in" to `authenticate`. Embeddings can. The rule
was set before the test: ship them only if they add at least 5 points of R@8
on the `report` repositories. They added 4.0.

```bash
python tools/search_bench/embed.py vectors --work DIR --group report   # needs DIR/models, see below
python tools/search_bench/embed.py score --work DIR --group report
```

The model is [potion-code-16M-v2](https://huggingface.co/minishlab/potion-code-16M-v2)
(MIT, 34 MB): a table of word vectors, averaged. Files are cut at functions and
classes, at most 25 lines each, with the path on top. A file scores as its best
chunk. "Combined" adds that to the keyword score. The chunk size and weights
were chosen on the `tune` repositories, and the `report` repositories were run
once.

| 8 `report` repositories | Prompts | Keyword R@8 | Embeddings alone | Combined | Combined minus keyword (95% interval) |
|---|--:|--:|--:|--:|--:|
| Commit subjects | 951 | 76.3% | 69.6% | 80.3% | +4.0 (+2.4 to +5.6) |
| Hand-written, avoiding the code's words | 50 | 36.2% | 67.2% | 54.2% | +18.0 (+8.0 to +29.0) |

`prompts.json` has the hand-written prompts: 80 in all, 30 of them for the
`tune` repositories. They were written before any embedding result was seen, but
by the same author as the search, and to be hard for keywords. They show where
keyword search fails, not how often that happens.

- Speed was fine without an index: 0.2 s more per run on Flask (220 files) and
  about 2 s on Django (5,328 files).
- It would need numpy and a 34 MB download, and the standalone binaries would
  have to bundle numpy.
- all-MiniLM-L6-v2 (Apache-2.0, 23 MB, int8) was slower and no better on
  commits. Embedding all of Django would take about 10 minutes on 6 threads, so
  it only re-scored the best chunks of a shortlist. On the `tune` repositories
  (118 commits) its best setting added 3.5 points, against 7.3 for potion on the
  same commits. On the 30 hand-written prompts it did better: +30.0 against
  +23.3. It wasn't run on `report`.
- Larger models and Ollama weren't tested.
- potion was trained on public code, which may include some of these
  repositories. That could flatter it.

## Issue titles: the test for searching by meaning

Commit subjects are written after the fix, by people who know the code. Issue
titles are written before it, mostly by users. `issues.json` pairs the titles
of closed issues with the source files their fix changed: 579 on 8 `fresh`
repositories nothing here was ever run on, and 285 on 5 `tune` repositories
for choosing settings.

The rule, set before the first run on `fresh`: searching by meaning ships, as
an opt-in, only if it adds at least 5 points of R@8 there over keyword search.

```bash
python tools/search_bench/issues.py fetch --work DIR --group fresh
python tools/search_bench/issues.py run --work DIR --group fresh    # needs numpy and DIR/models/potion
```

It added 3.3, so it isn't shipped. `fresh` was run once:

| Issue titles, 8 `fresh` repositories | Cases | R@5 | R@8 | R@12 | First right |
|---|--:|--:|--:|--:|--:|
| Keyword search | 561 | 59.7% | 68.9% | 73.4% | 40.8% |
| Keyword search and meaning | 561 | 62.6% | 72.3% | 75.9% | 43.3% |

- The gain at 8 is +3.3 points, 95% interval +1.3 to +5.5. By repository it
  runs from -1 (Composer) to +7 (bat). For the 443 titles written by someone
  other than the author of the fix it is +2.6.
- On the `tune` titles the best of 10 settings added 2.4. Many of the misses
  there need knowledge of the code, not synonyms: "Automatically escape text
  in .svg files" is about Flask's `app.py`.
- 18 of the 579 cases were left out: no right answer in the parent commit
  among the files contextzip includes, or no word to search for.
- Cost on numpy alone, with no index: 0.4 s more per run on Flask, 2.6 s on
  Laravel, 4.1 s on Django.
- 69% is a fairer picture of keyword search in real use than the 76% on
  commit subjects.

## 0.9.3: better keyword ranking, and meaning as an opt-in

`report` and `fresh` have been looked at, so from here on they only help choose
settings. The numbers for 0.9.3 come from `final` in `issues.json`: 636 issue
titles from 8 repositories nothing here was ever run on (closed by one merged
pull request, at least 60 usable cases, at most 2 repositories per language).

Set before the first run on `final`:

- It is run once, with the settings already committed.
- The new keyword ranking replaces 0.9.2's only if R@8 goes up there.
- Searching by meaning is offered as an opt-in whatever it adds, and the docs
  give the number measured here.

## What this doesn't show

- Commit subjects are written after the change, by people who know the code.
  They share more words with it than a real prompt does, so real use will
  score lower. On 50 hand-written prompts that avoid the code's words, R@8 falls
  to 36%.
- Right answers are never tests or docs, so ranking those lower helps the
  score by design. With only source files as candidates, R@8 is 44% for
  `names` and 79% for `local`.
- A file someone needed to read but didn't change counts as wrong.
- The repositories are popular open-source projects.
- The exclusion rules come from the pinned commit and are applied to older ones.
