# contextzip CLI reference

Every command and flag in one place. `cz` is a short alias for `contextzip` — they are the same program.

> **Keeping this file current:** whenever you add, rename or remove a command or flag in `contextzip/cli.py`, update this file in the same commit and mention it in the `CHANGELOG.md` entry. `contextzip --help` and `contextzip <command> --help` are always the source of truth.

## Contents

- [Quick reference](#quick-reference)
- [Run flags](#run-flags)
- [Which rule wins](#which-rule-wins) — the command, the config, `.gitignore`, the built-in rules
- [`contextzip`](#contextzip) — package the project
- [Remote repositories](#remote-repositories) — package a GitHub, GitLab or Bitbucket repo without cloning it
- [`contextzip include`](#contextzip-include) / [`exclude`](#contextzip-exclude)
- [`contextzip pick`](#contextzip-pick) — choose files in a terminal tree
- [`contextzip apply`](#contextzip-apply)
- [`contextzip watch`](#contextzip-watch)
- [`contextzip config`](#contextzip-config)
- [`contextzip tokens`](#contextzip-tokens) — where the tokens are, and whether it fits
- [`contextzip stacks`](#contextzip-stacks) — the languages and frameworks it recognises
- [`contextzip init`](#contextzip-init) — set a project up
- [`contextzip doctor`](#contextzip-doctor) — check that everything works
- [`contextzip completions`](#contextzip-completions) — tab completion for your shell
- [`contextzip update`](#contextzip-update)
- [`contextzip setup-path`](#contextzip-setup-path)
- [Errors](#errors) — what an error looks like, and CONTEXTZIP_DEBUG
- [Global flags](#global-flags)
- [JSON output](#json-output)
- [In a browser or on a server](#in-a-browser-or-on-a-server)
- [Where files go](#where-files-go)

## Quick reference

| Command | What it does |
|---|---|
| `contextzip` | Detect the stack, exclude noise, package the project |
| `contextzip github.com/user/repo` | Package a GitHub, GitLab or Bitbucket repository without cloning it |
| `contextzip pick [PATH…]` | Choose files in a full-screen terminal tree, with live token totals |
| `contextzip include PATH…` | Package **only** these paths |
| `contextzip exclude PATTERN…` | Package everything **except** these patterns |
| `contextzip --prompt "task"` | Package only the files a task needs |
| `contextzip --git-changes` | Package only modified / added / untracked files |
| `contextzip tokens [PATH…]` | Show where the tokens are, per folder and file, and whether it fits each model |
| `contextzip --max-tokens 150k --trim` | Keep the ZIP within a token budget, leaving out the least important files |
| `contextzip apply [ZIP]` | Write an AI-returned ZIP back into your project, safely (or `--pr`: as a GitHub pull request) |
| `contextzip watch -- COMMAND` | Run a command and package debug context when an error appears |
| `contextzip config …` | Smart search, workspace location, the optional Gemini key, visual include/exclude UI |
| `contextzip init` | Set a project up: see what would be packaged, save the defaults |
| `contextzip doctor` | Check that everything contextzip needs works on this machine |
| `contextzip completions [SHELL]` | Tab completion for bash, zsh, fish or PowerShell |
| `contextzip update` | Check PyPI for a newer release and update in place |
| `contextzip setup-path` | Put `cz` on your PATH when the terminal can't find it |

## Run flags

These flags work on the main command **and** on `include` and `exclude`. Flags go after the verb, like `git` or `docker`: `contextzip exclude CHANGELOG.md --dry-run --verbose`.

| Flag | Short | Description |
|---|---|---|
| `--include PATH` | `-i` | Only include files under these paths (relative to the project root). Naming a path the rules exclude, like `.env`, brings it back. Repeatable. Same as `contextzip include`. |
| `--exclude PATTERN` | `-e` | Extra exclusion patterns on top of the automatic rules (gitignore syntax). Repeatable. Same as `contextzip exclude`. |
| `--prompt TEXT` | `-p` | Describe your task in plain language and package only the files it needs. Searches your files on this machine; no API key. See [Files for a task](#files-for-a-task). |
| `--dry-run` | `-n` | Show what would be included without creating the ZIP. |
| `--output FILE` | `-o` | Write the ZIP directly to `FILE`, bypassing the `.contextzip/` workspace. |
| `--no-clipboard` | | Skip the clipboard step after creating the ZIP. |
| `--no-gitignore` | | Ignore the project's `.gitignore` (use only the built-in rules). |
| `--git-changes` | | Only include files git reports as modified, added or untracked. The project must be inside a git repository. |
| `--verbose` | `-v` | Show every included and excluded file. |
| `--here` | | Only package the folder you're in. Paths in the ZIP stay relative to the project root. |
| `--from REPO` | | Package a remote repository instead of the local project. See [Remote repositories](#remote-repositories). |
| `--ref REF` | | Branch, tag or commit to package with `--from`. Defaults to the repository's default branch. |
| `--max-tokens N` | | A token budget: `150000`, `150k` or `1.5m`. Over it, nothing is written and the command exits 1; a dry run only reports it. Overrides `tokens.max` in the project config. See [Token budget](#token-budget). |
| `--trim` | | With a budget: leave out the least important files until the ZIP fits. |
| `--for MODEL` | | Show whether the ZIP fits this model: `claude`, `chatgpt` or `gemini`. Repeatable. Default: all. See [Does it fit?](#does-it-fit). |
| `--plain` | | One line per step, no bars or colour blocks. This is also what you get when the output is piped. |
| `--json` | | Print one JSON object instead of terminal output. Never prompts. See [JSON output](#json-output). |

`--include` and `--exclude` (and the `include` / `exclude` subcommands) also work together with `--git-changes`, and are combined with `always_include` / `always_exclude` from `.contextzip/config.json`.

## Which rule wins

When they disagree, the more specific source wins:

1. **The command you typed.** `exclude` / `--exclude` always leaves a file out. `include` / `--include` scopes the run, and a file or folder you name is included even if it's a `.env`, is in `.gitignore`, or is excluded by the config.
2. **The project config:** `always_include`, then `always_exclude`.
3. **Your `.gitignore`.** A `!pattern` there brings back a file the built-in rules would drop, such as `!.env.example`.
4. **The built-in rules** for the detected stack.

Including a folder is a scope, not an override: `contextzip include src/` still leaves out `src/.env` and whatever `.gitignore` ignores inside `src/`. Name the file itself to bring it in. A secret file that ends up in the ZIP, by any of these routes, has its values redacted.

## Project root

Every command works from the **project root**, wherever you run it from, like git does. Run `cz` inside `frontend/` of a monorepo and the workspace stays at the root (no `frontend/.contextzip/`), the ZIP's paths are root-relative, and `apply` puts files back in the right place.

The root is, first match wins:

1. `CONTEXTZIP_ROOT`, if set.
2. The **outermost** folder (not above your home folder) that is a git repository (`.git` folder or file) or has a `.contextzip/config.json`. Outermost on purpose: tools like create-next-app run `git init` inside the folder they generate, which leaves a nested `frontend/.git` in your monorepo.
3. The outermost folder with an existing `.contextzip/` workspace.
4. The current folder.

Paths you type are relative to where you are, like `git add`: from `frontend/`, `cz include src/` means `frontend/src/`. Add `--here` to package just the current folder. `contextzip config` shows which root was picked and why. `--git-changes` also reads repositories nested inside the root (an embedded `frontend/.git`, or submodules).

## `contextzip`

Run from your project root. contextzip detects your stack, applies smart exclusions and writes a ZIP into `.contextzip/`. When it finishes, the ZIP is placed on your clipboard as a real file, so you can paste it straight into Claude, ChatGPT or any AI tool's upload box. If the clipboard can't be used, it opens the folder instead and tells you why.

```bash
contextzip                                  # package the whole project
contextzip --dry-run --verbose              # preview, listing every file
contextzip --git-changes                    # only what you've changed
contextzip --prompt "fix the login redirect bug"
contextzip -o ~/Desktop/project.zip         # write to an exact path
contextzip --no-clipboard                   # build the ZIP, skip clipboard
```

In a terminal a run ends with a short summary: the project and its stacks, the file count and sizes, the token count, the folders with the most tokens, whether it fits each model, and what was left out:

```text
contextzip · my-app   Next.js + FastAPI (backend/)

  44 files   186 KB → 63 KB zip   46,210 tokens

  src/app/           18,200  ████████████░░░░░░░░  39%
  src/components/    12,100  ████████░░░░░░░░░░░░  26%
  backend/api/        9,800  ██████░░░░░░░░░░░░░░  21%
  3 more folders      6,110  ████░░░░░░░░░░░░░░░░  14%

  Fits      Claude ≈23%  ·  ChatGPT 36%  ·  Gemini ≈5%
  Left out  36,176 files: node_modules/ (35,120), .next/ (904), 3 secret files

✓ On your clipboard. Paste it into Claude or ChatGPT.   snapshot #14
  When the AI replies, run: cz apply
```

Warnings (large or binary files, redacted values, trimmed files) appear as `!` lines above the last line. The path of the full report is shown with `--verbose`, or when a warning points to it. Below 60 columns the bars are dropped. When the output is piped or redirected, in CI, and with `--plain`, contextzip prints one plain line per step instead, which is easier to read in a log or to parse:

```text
✓ Detected Next.js + FastAPI (backend/)  · high confidence
✓ Scanned 36220 files & Packed 44 files  · 44 included (186 KB), 36176 excluded, 186 KB → 63 KB, ↓66% smaller, 46,210 tokens
✓ Saved to  · C:\…\codebase.zip  · snapshot #14 (k3f9a2)
  Full report: C:\…\codebase.report.txt
✓ Ready to paste
```

Colour follows the [`NO_COLOR`](https://no-color.org) convention.

The token count (`46,210 tokens`) tells you whether the ZIP will fit before you upload it. It is counted with `o200k_base`, the tokenizer of OpenAI's current models, which ships with contextzip and works offline. Other vendors' tokenizers differ by some percent. If the tokenizer can't be loaded, the count falls back to an estimate from file sizes and is shown with `≈` (`≈ 46k tokens`). `--verbose` adds the files with the most tokens, and the report next to the ZIP breaks the count down by folder and by file. Counts are cached in `.contextzip/cache/`, so a second run only counts the files that changed.

### Files for a task

`contextzip --prompt "task"` applies the normal rules, then picks up to 10 of the remaining files (`ai.max_files` changes that) and packages only those, plus a `prompt.txt` describing the task.

```
$ cz --prompt "add a rate limit to the login page" --dry-run
✓ Found 10 files  · for "add a rate limit to the login page"
  · hc/lib/emails.py  matches: rate, limit, login
  · hc/integrations/signal/views.py  matches: rate, limit, login, page
  · hc/integrations/signal/transport.py  matches: rate, limit
  · templates/emails/signal-rate-limited-body-html.html  matches: rate, limit
  …
```

- **How it picks.** It looks for the task's words in every included file and in its path. Rare words, file names and definitions count more, and so do words that stand together and names spelled like code (`trusted_hosts`). A file also gains when its tests or its neighbours match. Tests, docs and data files count less unless the task is about them. A file you name in the task comes first.
- **On your machine.** Nothing is sent, there is no index or cache, and secret files such as `.env` are only matched by path, never opened. Files over 1 MB and minified files are matched by path only too.
- **It matches words, not meaning,** unless you turn on smart search (below). "sign in" doesn't find a file that only says `authenticate`, so use the words your code uses. If nothing matches, it says so and exits 1 (0 on a dry run).
- **How well it works.** With the titles of 636 closed issues from 8 open-source projects as the tasks, the first 8 files it picked included 74% of the files the fix changed, and 77% with smart search. The [benchmark](https://github.com/akadeepesh/contextzip/tree/main/tools/search_bench) has the method and its limits.

**Smart search** finds files by meaning as well as words. It is off until you set it up:

```bash
contextzip config --smart-search      # downloads a 32 MB model once
contextzip config --no-smart-search   # turns it off and deletes the model
```

- After the download it works offline. File contents never leave your machine, and nothing read from them is stored.
- Installed with pip, it also needs numpy: `pip install "contextzip[search]"`. The npm, Homebrew, Scoop and VS Code builds include it.
- It helps most when your words differ from the code's. A file that shares no word with the task is shown as `close in meaning`.
- It adds 0.2 s to a run on Flask (220 files) and 1.6 s on Django (6,631 files).
- The model is [potion-code-16M-v2](https://huggingface.co/minishlab/potion-code-16M-v2) by MinishLab (MIT), pinned to one version and checked against its SHA-256.

**With a Gemini key.** If a Gemini API key is set, Gemini picks the files instead. It gets your prompt, the detected stack, and the paths and sizes of the files, never their contents. If it is rate limited, the search on your machine takes over; any other Gemini error stops the run. To always search on your machine, set this in `.contextzip/config.json`:

```json
{"ai": {"provider": "local"}}
```

The default, `"gemini"`, means Gemini if there's a key and the local search if not. `"ai": {"enabled": false}` turns `--prompt` off.

### Does it fit?

After the summary, one line says how much of each chat app's context window the ZIP takes:

```text
  Fits  Claude ≈23%  ·  ChatGPT ≈36%  ·  Gemini ≈5%
```

| `--for` | Window | How the count is scaled |
|---|---|---|
| `claude` | 1,000,000 (current models on paid plans) | o200k × 1.20: Anthropic says o200k undercounts Claude's tokenizer by about 15–20% |
| `chatgpt` | 256,000 (Plus, with reasoning) | o200k × 1.00 |
| `gemini` | 1,000,000 (Google AI Pro and Ultra) | o200k × 1.00 |

The windows are the apps' limits on their roughly $20-a-month plans, not the larger API limits, so "fits" doesn't over-promise. Every share is an estimate (`≈`), because no vendor publishes how its tokenizer compares with o200k for code. When a target is over 100% the line becomes a warning, with a hint to narrow the ZIP. `--for claude` limits the line to the models you use; repeat it for more than one.

Set your own windows in `.contextzip/config.json`, for a different plan or a local model; a new name adds a target. `"show_fit": false` hides the line (`--json` still has `fit`):

```json
{ "tokens": { "windows": { "chatgpt": 400000, "local": 32000 }, "show_fit": true } }
```

### Token budget

`--max-tokens N` (or `"tokens": {"max": N}` in `.contextzip/config.json`; the flag wins) caps the ZIP. When the files come to more, nothing is written, the command exits 1, and it shows where the tokens are:

```text
✗ 46,210 tokens is over the 30,000 budget by 16,210.
    src/                30,100
    tests/              12,000
    …
  Leave some out with contextzip exclude PATH, or add --trim to drop the least important files.
```

A dry run prints the same, but exits 0 (`"over_budget": true` in `--json`).

`--trim` leaves files out until the ZIP fits, in this order, the largest first within each group:

1. Generated or vendored: anything under `generated/`, `__generated__/`, `gen/`, `vendor/`, `third_party/`, `fixtures/`, `__snapshots__/`, `snapshots/`, `testdata/`, `mocks/` or `__mocks__/`, and `*.min.js`, `*.min.css`, `*.snap`, `*.lock`, `*.map`, `*.svg`.
2. Data and documents: `.json` (but never `package.json`, `tsconfig.json`, `composer.json`, `deno.json` or `*.config.json`), `.csv`, `.tsv`, `.xml`, `.txt`, `.ipynb`.
3. Tests: anything under `test/`, `tests/`, `__tests__/`, `spec/`, `specs/` or `e2e/`, and `test_*.py`, `*_test.py`, `*_test.go`, `*.test.*`, `*.spec.*`.
4. Documentation: `.md`, `.mdx` and `.rst` outside the project root.
5. Everything else.

It never drops a file in the project root, a file you named with `include` / `--include`, or a file the config's `always_include` brings in. If the budget can't be met without those, nothing is dropped and the command fails. What was left out is listed in the report under "Trimmed to fit", line by line with `--verbose`, and in `--json` as `trimmed`.

## Remote repositories

Package a GitHub, GitLab or Bitbucket repository without cloning it. Put the repository where a command would go, or pass it with `--from`:

```bash
contextzip github.com/pallets/click                          # default branch
contextzip https://github.com/pallets/click/tree/main/src    # one branch, one folder
contextzip gh:pallets/click --ref 8.1.7                      # a tag (or branch, or commit)
contextzip gh:pallets/click include src/ tests/test_basic.py # include/exclude work as usual
contextzip --from git@github.com:you/private-repo.git -n
contextzip https://gitlab.com/group/subgroup/project/-/tree/main/src
contextzip bb:team/repo                                      # bitbucket.org/team/repo
```

contextzip asks the host's API which commit to use, downloads that commit as one archive (no git needed) and unpacks it into a local cache. Then it's an ordinary project: stack detection, exclusion rules and redaction all apply, and the ZIP goes on your clipboard. A link to a branch's folder (`/tree/<branch>/<folder>` on GitHub, `/-/tree/…` on GitLab, `/src/…` on Bitbucket) packages just that folder; paths you name with `include` are relative to it. Short forms: `gh:`, `gl:` and `bb:`.

- **Private repositories** use a token: `GITHUB_TOKEN` or `GH_TOKEN` (or the one `gh auth token` prints if you're signed in to the GitHub CLI), `GITLAB_TOKEN` (with `read_repository`), or `BITBUCKET_TOKEN` (a repository or workspace access token). A token is only sent to its own host's API. On GitHub it also lifts the limit of 60 API requests an hour.
- **Cache:** each commit is kept in your user cache folder (`%LOCALAPPDATA%\contextzip\Cache\remote` on Windows, `~/Library/Caches/contextzip/remote` on macOS, `~/.cache/contextzip/remote` on Linux; override with `CONTEXTZIP_CACHE_DIR`). The ZIP and its report are written next to the unpacked tree. A cached commit isn't downloaded again, and a full commit SHA that's cached needs no network at all. The 3 most recent commits per repository are kept.
- **Size limit:** downloads over 250 MB are refused; change it with `CONTEXTZIP_REMOTE_MAX_MB`.
- **Not unpacked:** `.git/`, `.contextzip/`, symlinks, and names your system can't store (on Windows, names like `CON` or containing `:`).
- `--git-changes` needs a local checkout, so it can't be combined with a repository.
- **Applying the reply:** for a GitHub repository, `contextzip apply reply.zip --pr` opens a pull request with the AI's changes (see [`apply`](#contextzip-apply)). For GitLab and Bitbucket, package from a clone and run `apply` there.

## `contextzip include`

Package only the specified paths and skip everything else.

```bash
contextzip include PATH…  [run flags]

contextzip include src/ app/
contextzip include src/ app/ --dry-run
contextzip include src/ .env            # bring back a file the rules exclude
contextzip include dist/                # or a whole excluded folder
```

Paths match at folder boundaries: `src` matches `src/index.ts` but not `src2/index.ts`. Leading `./` or `.\` is ignored.

**Naming an excluded path brings it back.** If a path you name is itself excluded (by the built-in rules, `.gitignore` or `always_exclude`), it is included anyway, because you asked for it explicitly. Inside a named folder, excluded folders nested deeper are still skipped (`include dist/` leaves out `dist/node_modules/`). Naming an ordinary folder only narrows the run: `include src/` does **not** pull in `src/.env`. Secret files brought back this way, such as `.env`, keep their keys but have every value replaced with `[REDACTED]`. The same applies to `--include` / `-i`.

## `contextzip exclude`

Exclude specific files or patterns and package everything else. Patterns use gitignore syntax; a folder matches with or without a trailing slash (`.github` and `.github/` both work).

```bash
contextzip exclude PATTERN…  [run flags]

contextzip exclude CHANGELOG.md CONTRIBUTING.md LICENSE
contextzip exclude .github/ tests/ '*.log'
contextzip exclude CHANGELOG.md --dry-run --verbose
contextzip exclude .github/ CHANGELOG.md --output ~/Desktop/out.zip
```

Quote patterns that contain `*` so your shell doesn't expand them first.

## `contextzip pick`

Choose the files to package in a full-screen tree in the terminal.

```bash
contextzip pick [PATH…] [--save] [-o FILE] [--no-clipboard] [--max-tokens N] [--trim] [--for MODEL] [--here] [-v] [--plain]

contextzip pick                  # start from what a normal run would package
contextzip pick src/ app/        # start with only these ticked (the tree still shows everything)
contextzip pick --save           # Enter saves the selection as the project's default, no ZIP
```

```text
contextzip pick · my-app                    44 of 312 files · 186 KB · 46,210 tokens
Fits  Claude ≈23% · ChatGPT 36% · Gemini ≈5%
──────────────────────────────────────────────────────────────────────────────────────
 ▾  [x] src/                                  38 files                    41,300
    ▸  [x] app/                               12 files                    18,200
    ▸  [-] components/                        9 of 14 files               12,100
       [x] main.tsx                                                          420
 ▸  [ ] docs/                                 left out
    [ ] big-export.json                       large                       2.1 MB
──────────────────────────────────────────────────────────────────────────────────────
 2 suggestions: PDFs (3 files, 3.6 MB) · Large files (4 files, 9.3 MB)    s to review
──────────────────────────────────────────────────────────────────────────────────────
 space tick · → open · ← close · / filter · a all · n none · s suggestions · e ignored · enter pack · w save as default · q quit
```

| Key | What it does |
|---|---|
| `↑` `↓`, `j` `k` | Move |
| `→`, `l` | Open a folder, or move into it if it's open |
| `←`, `h` | Close a folder, or move to the folder it's in |
| `space` | Tick or untick a file or folder |
| `/` | Filter by part of a path; `Esc` clears the filter |
| `a` / `n` | Tick / untick everything shown |
| `s` | Suggestions: PDFs, data, fonts, large files and more, each toggled with `space` |
| `e` | Show files the rules and `.gitignore` leave out (dim, marked `[·]`, with the reason) |
| `Enter` | Package what's ticked (with `--save`: save it and exit) |
| `w` | Save what's ticked as this project's default and stay |
| `q`, `Esc`, `Ctrl+C` | Quit without doing anything (exit code 1, "Nothing picked.") |

With the mouse, click a folder's arrow to open or close it, the box to tick it, and the name to move there.

- **Ticking a folder** brings in everything under it except files left out by the rules or `.gitignore` (`node_modules/`, build output, `.env`) that you haven't ticked yourself. Tick such a file directly to bring it in. A folder that holds only such files comes in whole when you tick it.
- **Totals** at the top (files, size, tokens, and whether it fits each model) change with every tick. Tokens show `…` until they've been counted, which happens in the background; the picker works meanwhile.
- **Enter** packages exactly what's ticked, the same way `contextzip include` does: the same summary, snapshot, clipboard and report. Secret files you tick are still redacted. The run flags above work as they do everywhere.
- **`w`** writes the selection into `.contextzip/config.json` as `always_include` and `always_exclude` patterns (other settings are kept). The patterns are anchored to the project root and literal (a folder named `app/[id]/` is written as `/app/[[]id[]]/`), and only what differs from the rules is listed.
- **`contextzip include`** with no path opens the picker with nothing ticked, and **`contextzip exclude`** with no pattern opens it with everything the rules allow ticked. Without a terminal (piped, CI, `--json`) both stay a usage error, and `pick` itself refuses to start.

The picker needs an interactive terminal and works in a window as narrow as 60 columns.

<a id="contextzip-apply-zip"></a>

## `contextzip apply`

Apply an AI-returned ZIP back into your project. Its old name, `contextzip apply-zip`, still works.

```bash
contextzip apply [ZIP] [--manifest PATH] [-n] [-v] [--review | --editor | --safe-only | -y] [--plain] [--json]
```

| Argument / flag | Short | Description |
|---|---|---|
| `ZIP` | | Path to the returned ZIP. Optional: if omitted, contextzip looks in `.contextzip/inbox/`. An explicit path overrides the inbox. |
| `--manifest PATH` | | Snapshot to compare against, instead of the one that best matches the ZIP. |
| `--dry-run` | `-n` | Show what would change; write nothing. |
| `--verbose` | `-v` | List every file and what will happen to it. |
| `--review` | | Decide file by file in a local browser page with side-by-side diffs. |
| `--editor` | | Resolve files that need a decision in VS Code (or Cursor, Windsurf, VSCodium). |
| `--safe-only` | | Apply only the safe changes; leave the rest untouched. For scripts and CI. |
| `--yes` | `-y` | Apply everything without asking. Where you and the AI disagree, the AI's version wins. Never removes files. |
| `--snapshot ID` | | The snapshot this reply answers (e.g. `14`). Usually found automatically. |
| `--remove-moved` | | Remove the old copy of files the AI moved (only if you haven't changed them). |
| `--allow-delete` | | Delete files the AI asked to delete in `CONTEXTZIP.md` (only if you haven't changed them). |
| `--pr` | | The reply is for a GitHub repository packaged with `contextzip github.com/user/repo`: open a pull request instead of writing files here. See below. |
| `--from REPO` | | With `--pr`: the repository the reply is for, when the reply has no `CONTEXTZIP.md`. |
| `--plain` | | One line per step, no table. This is also what you get when the output is piped. |
| `--json` | | Print one JSON object with every file's status. Never prompts: if files need a decision, nothing is written unless `--safe-only`, `--yes` or `--review` says what to do. Can't be combined with `--editor`. |

```bash
contextzip apply                    # from .contextzip/inbox/, asks when something needs a decision
contextzip apply fix.zip            # a ZIP anywhere on disk
contextzip apply --dry-run -v       # see exactly what would happen
contextzip apply --review           # decide in the browser
contextzip apply --editor           # three-way merge in VS Code
contextzip apply --safe-only        # CI: only the safe changes
```

In a terminal it first shows the plan: how many files it will write, how many need you, how many already match, then a line for each file worth a look (the ones that need a decision first, then merged, moved and matched-by-name files, at most 14; every file with `--verbose`):

```text
contextzip apply · reply.zip   compared with snapshot #14

  Will write   9   6 modified · 2 new · 1 merged
  Needs you    2   1 conflict · 1 partial
  Unchanged   12

  ! src/auth/login.ts   conflict   2 places where you and the AI changed the same or neighbouring lines
  … src/api/client.ts   partial    contains "// rest unchanged" — applying it would delete code
  ≈ src/db/schema.ts    merged     your edits and the AI's merged cleanly
```

After applying, one line says what happened: `✓ Wrote 9 files.   2 need your call: run cz apply --review`. Piped output and `--plain` keep the one-line-per-step log.

**Where each file goes.** The returned ZIP doesn't need to match your layout. Each file is matched to the project by its longest shared path suffix, so a ZIP wrapped in an extra folder, made relative to a subfolder (`src/...` for `frontend/src/...`), flattened to bare names, or using backslash separators still lands correctly. The layout learned from files that clearly match is applied to brand-new files too. A name that fits several files is settled by content; if it's still unclear the file is marked *ambiguous* and never written on a guess. `__MACOSX/`, `.DS_Store` and contextzip's own `prompt.txt` are ignored.

**What it compares against.** Every ZIP contextzip makes gets a local manifest, never uploaded. `apply` picks the manifest that best matches the returned ZIP, not just the newest, so an unrelated run in between (or `-o`) doesn't confuse it. Each file is then compared three ways: what you sent, what's on disk now, and what came back.

| Status | Meaning | Default |
|---|---|---|
| new | The file doesn't exist yet | written |
| modified | Only the AI changed it | written |
| merged | You both changed it in different places — three-way merged | written |
| unchanged | Already matches, including "you already applied this" | skipped |
| conflict | You both changed the same or neighbouring lines | needs your call |
| drifted | You changed it and it can't be merged (binary, or the original ZIP is gone) | needs your call |
| deleted | You deleted it after zipping | needs your call |
| untracked | Exists here but wasn't in the ZIP you sent | needs your call |
| partial | The AI returned a cut-down file (`// ... rest unchanged`) | needs your call |
| ambiguous | Can't tell which file it belongs to | needs your call |
| moved | The AI moved or renamed it (declared in `CONTEXTZIP.md`, or near-identical content) | new path written; old file kept unless you say so |
| delete-requested | The AI asked to delete it in `CONTEXTZIP.md` | needs its own yes |

**Snapshots.** The snapshot is found from the `CONTEXTZIP.md` the reply echoes back, or, if it didn't, by matching content against your snapshots. Since every snapshot keeps a copy of what was sent, merging works even if you've packaged again since.

Line endings never count as a change, and text is written back with the local file's line endings and BOM. Secret files that were redacted on the way out are merged against the redacted copy, so your real values are kept and a `[REDACTED]` placeholder is never written over them.

When something needs a decision, `apply` asks: apply the safe changes and leave the rest, review in the browser, resolve in your editor, apply everything, or quit. Without a terminal to ask (CI), it writes nothing unless you pass `--safe-only` or `--yes`. If anything is left undecided, the ZIP stays in the inbox so you can run `apply` again. Only adds and modifies files — **nothing is ever deleted**.

## `contextzip watch`

Run a command, watch its output and package debug context when an error appears.

```bash
contextzip watch -- COMMAND [ARGS]…

contextzip watch -- npm run dev
contextzip watch -- python manage.py runserver
contextzip watch -- ./gradlew bootRun
contextzip watch -- python -m pytest --tb=short
```

The `--` separates contextzip's own arguments from your command. When an error is detected you're prompted: `[D]` package debug context, `[S]` skip. Pressing `D` writes `.contextzip/output/watch/debug-context.zip` containing:

- `prompt.txt` — an auto-generated task description
- `terminal-error.txt` — the cleaned error output
- `source-files.zip` — the source files named in the stack trace (files you've put in `always_exclude` are left out)

On Ctrl+C, if nothing was packaged yet, you're offered one last chance to capture the whole session.

Notes:

- Works best with dev servers that don't read stdin interactively (`npm run dev`, `manage.py runserver`, `mvn spring-boot:run`, `cargo watch`, …).
- For JVM stack traces, frames from the JDK, Spring, Tomcat and other libraries are collapsed in `terminal-error.txt`, and each application frame (`at com.acme.UserService.find(UserService.java:42)`) is resolved to its file through the class's package, so `source-files.zip` gets `src/main/java/com/acme/UserService.java`.
- On Windows, colour passthrough may be limited; Windows Terminal or the VS Code terminal work best.
- No PTY emulation is used. If your process needs a real TTY to behave correctly, run it directly instead.

## `contextzip config`

Manage configuration. With no flags it shows the current configuration status (including whether a Gemini key is stored or comes from the `GEMINI_API_KEY` environment variable).

```bash
contextzip config [--smart-search | --no-smart-search]
                  [--reset-key] [--set-workspace LOCATION] [--reset-workspace]
                  [--show-key-path] [--ui]
```

| Flag | Description |
|---|---|
| `--smart-search`, `--no-smart-search` | Let `--prompt` find files by meaning too. Downloads a 32 MB model once; `--no-smart-search` deletes it. See [Files for a task](#files-for-a-task). Add `--json` for one JSON object. |
| `--reset-key` | Clear the stored Gemini API key and ask for a new one. |
| `--set-workspace LOCATION` | Set your personal default for where `.contextzip/` lives: `git-root`, `cwd`, or a path. |
| `--reset-workspace` | Clear your personal workspace location override. |
| `--show-key-path` | Print the path of the config file and exit. |
| `--ui` | Open a local browser tab to set include/exclude rules visually and write `.contextzip/config.json`. |

```bash
contextzip config --smart-search            # --prompt finds files by meaning too
contextzip config --reset-key               # clear Gemini key, re-onboard
contextzip config --set-workspace cwd       # always use ./.contextzip here
contextzip config --set-workspace git-root  # back to the default
contextzip config --set-workspace ~/zips    # a fixed custom location
contextzip config --reset-workspace         # clear the personal override
contextzip config --show-key-path           # print the config file location
contextzip config --ui                      # visually set include/exclude
```

A workspace location can also be pinned for a whole team by committing `.contextzip/config.json` at the project root, for example `{"workspace_location": "git-root"}`. A project config takes priority over your personal setting.

## `contextzip snapshots`

List this project's snapshots: number, token, mode, file count, age, and whether a reply has been applied.

```bash
contextzip snapshots [--json]
```

Every package is kept as a numbered snapshot in `.contextzip/snapshots/` (local, never uploaded): a copy of the ZIP plus a manifest of what was sent. Each ZIP's `CONTEXTZIP.md` names its snapshot, e.g. `Snapshot: 14-k3f9a2`. Snapshots are kept while they're among the newest `snapshots.keep` (10), younger than `snapshots.max_age_days` (14), or still awaited by a reply in the inbox.

## `contextzip tokens`

Show where the tokens are, without writing anything: the total, each folder's share, the largest files, and whether it fits each model.

```bash
contextzip tokens [PATH…] [--top N] [--depth N] [--for MODEL] [--json]
```

```text
✓ 44 files  · 46,210 tokens (o200k_base)

  src/                   30,100  ████████████████░░░░░░░░   65%
  tests/                 12,000  ██████░░░░░░░░░░░░░░░░░░   26%
  (root)                  4,110  ██░░░░░░░░░░░░░░░░░░░░░░    9%

  Largest files
  src/app.py              9,100
  src/db.py               4,020

  Fits  Claude ≈6%  ·  ChatGPT ≈18%  ·  Gemini ≈5%
```

| Flag | Description |
|---|---|
| `PATH…` | Only count these paths, exactly like `contextzip include PATH`. |
| `--top N` | How many of the largest files to list (default 15). |
| `--depth N` | Group folders this many levels deep (default 1): `--depth 2` splits `src/` into `src/app/`, `src/db/`, … |
| `--for MODEL` | Only these models in the "Fits" line. Repeatable. |
| `--json` | `{"tokens": {…}, "fit": […]}`: `tokens` as in [JSON output](#json-output), with every folder at `--depth` and `--top` files. |

The bars are drawn only on a terminal; piped output has the same rows without them. It uses the same rules as `contextzip`, including `.contextzip/config.json`.

## `contextzip stacks`

List the languages and frameworks contextzip recognises, and what marks a project as each one.

```bash
contextzip stacks [STACK] [--json]
```

```bash
contextzip stacks              # every stack and its marker files
contextzip stacks laravel      # the patterns Laravel leaves out, on top of the universal rules
contextzip stacks --json       # the same as data
```

A stack is recognised by a marker file (`Cargo.toml`, `*.csproj`), by a dependency in its manifest (`next` in `package.json`), or, when a project has no project file at all, by its file types. A framework's own exclusions apply from the folder it was found in, so one app's `storage/` or `public/` doesn't affect the rest of a monorepo. Missing a stack? [Request it](https://www.contextzipcli.com/request-language).

## `contextzip init`

Set a project up. contextzip shows what it would package (the same summary as a dry run), then asks one question: "Save these defaults for this project?". Yes writes a minimal `.contextzip/config.json` (`{"always_include": [], "always_exclude": []}`), git-ignored like the rest of `.contextzip/`, and prints what to run next.

```bash
contextzip init
contextzip init --yes        # don't ask (also the default when there's no terminal)
contextzip init --json
```

A project that already has `.contextzip/config.json` is left alone: `init` says where the file is and points to `contextzip pick` and `contextzip config --ui` to change it.

`init` replaces the question older versions asked on a project's first run. Now the first package run in a project prints one line instead ("First run here. cz init sets defaults, cz pick chooses files by hand.") and never waits for an answer.

## `contextzip doctor`

Check that everything contextzip needs works on this machine. One line per check: `✓` when it's fine, `!` with what to try when it isn't.

```bash
contextzip doctor
contextzip doctor --online     # also ask PyPI whether a newer release exists
contextzip doctor --json       # {"checks": [{"name", "ok", "detail", "fix"}]}
```

| Check | What it looks at |
|---|---|
| Version | The installed version and how it was installed. With `--online`, whether a newer release exists. |
| PATH | Whether `cz` and `contextzip` are on PATH (fix: `contextzip setup-path`). |
| Python | The version; below 3.10 the MCP server isn't available. |
| Clipboard | How the ZIP would reach the clipboard here. Nothing is copied. |
| Tokenizer | Whether exact token counts work, or only estimates. |
| git | Whether git is installed; only `--git-changes` needs it. |
| Project | The project root from here, its stacks, whether it has a config, and the size of `.contextzip/` and its snapshots. |
| Gemini key | Whether one is set (it's never printed). Optional: `--prompt` works without one. |
| Smart search | Whether it is on, has numpy, and its model is intact. Optional. |
| Terminal | The output encoding, whether it's a terminal, its width, and `NO_COLOR`. |

It ends with "✓ Everything looks fine." or "! N things to look at." and exits 0 either way; `--strict` exits 1 when anything needs a look. A check that fails to run says "could not check" instead of stopping the rest. `doctor` never changes anything, and only uses the network with `--online`.

## `contextzip completions`

Tab completion for bash, zsh, fish and PowerShell, for both `cz` and `contextzip`.

```bash
contextzip completions --install          # your current shell, for new terminals
contextzip completions zsh > ~/.zfunc/_cz # or print the script and put it where you like
contextzip completions powershell
```

Without a shell name, contextzip uses your current one (`$SHELL`; PowerShell on Windows). `--install` writes the script between `# >>> contextzip completions >>>` and `# <<< contextzip completions <<<` in your shell's startup file, and running it again replaces that block instead of adding a second one:

| Shell | Where `--install` writes |
|---|---|
| bash | `~/.bashrc` (`~/.bash_profile` on macOS) |
| zsh | `~/.zshrc` (or `$ZDOTDIR/.zshrc`) |
| fish | `~/.config/fish/completions/cz.fish` and `contextzip.fish` |
| PowerShell | The profile each installed PowerShell reports (`$PROFILE.CurrentUserAllHosts`) |

If PowerShell's execution policy blocks profile scripts, `--install` says so and shows the command that allows your own scripts. Open a new terminal afterwards: `cz ap<Tab>` completes to `cz apply`, `cz --dr<Tab>` to `--dry-run`.

## `CONTEXTZIP.md`

A short file added to every ZIP for the AI that receives it: the project, the snapshot ID, and how to reply so `apply` can put the answer back cleanly — only changed files, complete contents, the same paths, `[REDACTED]` values left alone, and moves or deletions listed under **Changes** (`moved: a -> b`, `deleted: x`). Turn it off per project with `"zip_guide": false` or in `contextzip config --ui`.

## `contextzip update`

Check PyPI for a newer release and update in place.

```bash
contextzip update [--check] [--yes]
```

| Flag | Short | Description |
|---|---|---|
| `--check` | | Only report the current and latest version; install nothing. |
| `--yes` | `-y` | Skip the confirmation prompt and update immediately if an update is available. |

```bash
contextzip update            # check, then confirm before updating
contextzip update --yes      # update immediately if one is available
contextzip update --check    # just report current vs latest
cz update                    # same thing, short alias
```

It detects whether contextzip was installed with pip, pipx or uv tool and re-runs the matching one, upgrading the same interpreter that is currently running (never a different `pip` that happens to be first on your `PATH`). The manual equivalent is `pip install --upgrade contextzip`.

A standalone build (from npm, Homebrew, Scoop or a downloaded archive) has no pip to call, so `update` prints the command for the tool that installed it instead: `npm install -g @contextzip/cli@latest`, `brew upgrade contextzip` or `scoop update contextzip`. `setup-path` likewise explains that the installer manages PATH.

### Pull requests: `apply --pr`

When you packaged a GitHub repository with `contextzip github.com/user/repo`, the AI's reply can go straight back as a pull request, with no clone and no git:

```bash
contextzip apply ~/Downloads/reply.zip --pr --dry-run   # what the pull request would contain
contextzip apply ~/Downloads/reply.zip --pr             # asks, then opens it
```

contextzip finds the commit the reply answers from the snapshot in its `CONTEXTZIP.md` (or `--from REPO` and the closest match by content), works out each file exactly as `apply` does, then builds a commit on top of that commit through GitHub's API and opens a pull request into the branch you packaged (or the default branch, if you packaged a tag or a commit). The branch is `contextzip/<snapshot>`. If you can't push to the repository, it's forked first and the pull request comes from your fork.

- **Only safe changes are committed:** new, modified and moved files. Files the AI cut short, can't be matched, or asked to delete are listed in the pull request's description instead. Removals still need `--remove-moved` / `--allow-delete`.
- **It publishes:** in a terminal it asks first; with `--json`, it needs `--yes`.
- **Token:** `GITHUB_TOKEN` or your `gh` login, with permission to push to the repository or create a fork.
- GitHub only, for now.

## `contextzip mcp`

Run contextzip as an [MCP](https://modelcontextprotocol.io) server over stdio, so AI agents and editors can call it directly. It's an optional extra and needs Python 3.10 or newer:

```bash
pip install "contextzip[mcp]"
```

Register it in your MCP client:

```json
{"mcpServers": {"contextzip": {"command": "contextzip", "args": ["mcp"]}}}
```

| Tool | What it does |
|---|---|
| `package_project` | Package a local project (`include`, `exclude`, `git_changes`, `task`, `dry_run`, `max_tokens`, `trim`) |
| `package_repository` | Package a GitHub, GitLab or Bitbucket repository (`ref`, `include`, `exclude`, `dry_run`, `max_tokens`, `trim`) |
| `preview_apply` | What applying an AI's ZIP would do, writing nothing (read-only) |
| `apply_changes` | Apply it: safe changes only by default, or `mode: "all"` (marked destructive) |
| `open_pull_request` | `apply --pr`; a dry run unless `dry_run: false` |
| `list_snapshots` | A project's snapshots (read-only) |

Each tool returns the same JSON as `--json` (see [JSON output](#json-output)), without the step-by-step log. For the packaging tools that includes `tokens` (exact counts per folder and file) and `fit` (whether it fits each model), so an agent can narrow a project before handing it on, or pass `max_tokens` and `trim` to keep it within a budget. The standalone builds (npm, Homebrew, Scoop) don't include the MCP server; install with pip for it.

## `contextzip setup-path`

Put the `cz` and `contextzip` commands on your PATH. Use it when your terminal says `cz` is not recognized or not found after `pip install contextzip`. That happens when pip installs the commands into a folder that isn't on PATH, which is common with the Microsoft Store or install-manager Python on Windows and with `pip install --user`.

```bash
python -m contextzip setup-path [--yes]     # macOS / Linux: python3 -m …
```

| Flag | Short | Description |
|---|---|---|
| `--yes` | `-y` | Skip the confirmation prompt. |

- **Windows:** appends the folder to your user PATH (`HKCU\Environment`), the same setting as the Environment Variables dialog. No admin rights needed. A Microsoft Store (MSIX) Python can't change it from its sandbox, so it prints a PowerShell command to paste instead.
- **macOS / Linux:** appends one `export PATH=…` line (`fish_add_path` for fish) to `~/.zshrc`, `~/.bashrc` (`~/.bash_profile` on macOS), fish's `config.fish` or `~/.profile`.
- **pipx / uv tool / virtualenv installs:** nothing to change; it tells you to run `pipx ensurepath` or `uv tool update-shell`, or to activate the environment.

It never adds the folder twice. Open a new terminal afterwards. `python -m contextzip` works anywhere, and when you use it while `cz` isn't on PATH it prints a one-line tip pointing here.

## Errors

Every error has the same shape: what went wrong, why when it's known, and what to try:

```text
✗ Not a valid zip file: reply.zip (File is not a zip file)
  Try: contextzip apply PATH/TO/reply.zip
```

If contextzip itself crashes, it says so in three lines instead of a traceback, with a link to report it. Set `CONTEXTZIP_DEBUG=1` to see the full traceback. Under `--json` the error is the `error` field, and the why and the fix are in the last `log` entry's `detail`.

## Global flags

| Flag | Short | Description |
|---|---|---|
| `--help` | `-h` | Show help. Works on every command: `contextzip apply -h`. |
| `--version` | | Print the installed version, and on a second line the Python version and how contextzip was installed (pip, pipx, uv or a standalone build). |

`contextzip --help` lists the commands in groups (Package, Apply, Set up, More) with one line each, then every option. `contextzip COMMAND --help` shows that command's examples first, then its options. A mistyped command gets the closest names (`cz aply` asks "Did you mean: apply?") and exits 2; a path in place of a command points to `include`.

## JSON output

Add `--json` to `contextzip`, `include`, `exclude`, `apply`, `snapshots`, `stacks` or `config --smart-search` and contextzip prints exactly one JSON object on stdout instead of terminal output, for editors, scripts and CI. It never prompts, and the exit code matches `ok`: 0 when it's `true`, non-zero when it's `false`.

```bash
contextzip --json --no-clipboard
contextzip --json -n --verbose                 # dry run: what would be included, and what wouldn't
contextzip apply reply.zip --json --dry-run
```

Every object has `ok`, `command`, `version`, `warnings` (strings) and `log` (each step as `{"level", "text", "detail"}`), plus `error` when `ok` is false. The rest depends on the command:

| Command | Fields |
|---|---|
| `contextzip`, `include`, `exclude` | `mode`, `dry_run`, `project` (`root`, `kind`), `remote` (with `--from`), `detection`, `files` (counts, `included_bytes`, `estimated_tokens`, `tokens`, `included_files`, warnings; `excluded_files` with `--verbose`), `ai` (with `--prompt`: `prompt`, `selected`, `method` (`"local"` or `"gemini"`), and for a local search `smart_search` and `matches`, the words found in each file, none for one that is only close in meaning), `zip` (path, sizes, `estimated_tokens`, `tokens`, `snapshot`, `redacted`; `null` on a dry run), `fit`, `report`, `clipboard` |
| `apply` (`"command": "apply-zip"`) | `project`, `plan` (`snapshot`, `remap`, `needs_decision`, `counts`, and `files`: each with `path`, `source`, `status`, `safe`, `reason`, `moved_from`, …), `result` (`written`, `skipped`, `removed`, `zip_kept`, `archived_to`; `null` when nothing was written), `report` |
| `tokens` | `project`, `detection`, `tokens` (as below, with every folder at `--depth` and `--top` files), `fit` |
| `snapshots` | `project`, `snapshots` (`id`, `token`, `label`, `mode`, `files`, `status`, `created`) |
| `stacks` | `stacks`, or `stack` when one is named (`name`, `slug`, `rules`, `markers`, `dependencies`, `manifests`, `extensions`, `excludes`) |

`detection` has `ecosystems`, `display`, `confidence`, `rules`, `sources` (the folder each stack was found in) and `by_file_type` (stacks recognised only from file types, because the project has no project file).

`tokens`, in both `files` and `zip`, says where the tokens are. `estimated_tokens` next to it is the same number as `total`:

| Field | Contents |
|---|---|
| `total` | Tokens in all included files. Binary files count 0. |
| `method` | `"o200k_base"` when counted with the tokenizer, `"estimate"` when estimated from file sizes. |
| `exact` | `true` when `method` is `"o200k_base"`. |
| `by_dir` | Up to 12 top-level folders, largest first: `[{"path": "src/", "tokens": 30100}, …]`. Files in the project root are grouped as `"(root)"`. |
| `top_files` | The 10 files with the most tokens: `[{"path": "src/app.py", "tokens": 9100}, …]`. |
| `by_file` | Only with `--verbose`: every included file's count, `{"src/app.py": 9100, …}`. |

With a budget, the result also has `over_budget` (`true` when the files are over it; on a real run that is a failure with `ok: false`), and with `--trim`, `trimmed`: the files left out, `[{"path": "tests/fixtures/big.json", "tokens": 9100}, …]`, in the order they were dropped. `files` then describes what's left.

`fit`, also on a dry run, has one entry per `--for` target: `{"target": "claude", "name": "Claude", "window": 1000000, "tokens": 277452, "share": 0.2775, "exact": false, "fits": true}`. `tokens` is the count scaled to that model, `share` is `tokens / window`, and `exact` is true only when the model is known to use o200k_base and the count isn't an estimate.

When `--from` can't fetch a repository, the result also has `error_kind`: `invalid`, `not_found`, `private`, `too_big`, `rate_limited`, `auth` or `unavailable`.

## In a browser or on a server

`contextzip.web.run(args, cwd)` runs any command above and returns its `--json` result as a dict, without printing, prompting or exiting. It's how contextzipcli.com runs the real contextzip in the browser through [Pyodide](https://pyodide.org), so a dropped folder is packaged (and a reply applied) with exactly the CLI's rules:

```python
from contextzip.web import run

result = run(["--no-clipboard"], cwd="/project")
run(["apply", "/reply.zip", "--safe-only"], cwd="/project")
```

`contextzip.service.app` is a WSGI app that packages **public** GitHub, GitLab and Bitbucket repositories for anyone: `?repo=github.com/user/repo[&ref=…][&format=json]` returns the ZIP, or a JSON summary of what's in it. It checks with the host that every repository is public (so a server token can never expose private ones), caps downloads at 100 MB, rate-limits each client, and never returns server paths. To deploy it on Vercel, `api/pack.py` is just:

```python
from contextzip.service import app
```

Settings: `GITHUB_TOKEN` (optional, for GitHub's higher rate limit; prefer one that can only read public repositories), `CONTEXTZIP_REMOTE_MAX_MB`, `CONTEXTZIP_SERVICE_RATE` (requests per client per minute, default 20) and `CONTEXTZIP_CACHE_DIR`.

## Where files go

| Path | Contents |
|---|---|
| `.contextzip/output/` | ZIPs contextzip creates, plus the manifests used by `apply` |
| `.contextzip/output/watch/` | Debug packages from `contextzip watch` |
| `.contextzip/inbox/` | Where `apply` looks for a returned ZIP when you don't pass a path |
| `.contextzip/config.json` | Project config: `always_include`, `always_exclude`, `workspace_location`, `ai`, size limits |
| `.contextzip/cache/` | Token counts per file, reused while a file is unchanged |
| `.contextzip/snapshots/` | Numbered snapshots: a copy of each ZIP you sent and its manifest — what `apply` merges against |
| Your user cache folder | Repositories fetched with `--from`, one folder per commit, with the ZIP next to each (see [Remote repositories](#remote-repositories)) |

Where `.contextzip/` itself lives defaults to the git root; see `contextzip config --set-workspace`.
