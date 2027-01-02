"""
ai/selector.py — Picks the files for --prompt.

  1. Lists the files the exclusion rules let through
  2. Asks Gemini if it's given a key, and otherwise searches the files on
     this machine (see local.py). A rate-limited Gemini falls back to that.
  3. Returns the picked files, and the prompt.txt that goes into the ZIP
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from contextzip.filters import ResolveResult

# What picked the files
USED_GEMINI = "gemini"
USED_LOCAL = "local"


@dataclass
class Selection:
    paths: list[Path]
    """Absolute paths, best first."""
    prompt_txt: str
    """Ready to write as prompt.txt in the ZIP."""
    method: str
    """USED_GEMINI or USED_LOCAL."""
    reasons: dict[Path, tuple[str, ...]] = field(default_factory=dict)
    """Local search only: the task's words found in each file or its path. None of them: the file is close in meaning."""
    smart: bool = False
    """True if the local search looked at meaning as well as words (smart search)."""
    problem: str = ""
    """Why smart search is set up but wasn't used, for the user. Empty when there's nothing to say."""
    rate_limited: bool = False
    """True if Gemini was asked first and refused with HTTP 429."""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def ai_select(
    *,
    resolved: ResolveResult,
    project_dir: Path,
    prompt: str,
    ecosystem: str,
    api_key: str | None,
    max_files: int | None = None,
    prompt_template: str = "",
) -> Selection:
    """
    Pick the files in *resolved.included* that *prompt* needs.

    With *api_key*, Gemini picks from their paths and sizes. Without one,
    their contents are searched on this machine and nothing is sent.

    *max_files* caps how many files are picked, typically a project's
    `ai.max_files` preference (.contextzip/config.json). None means each
    method's own default.

    *prompt_template*, if non-empty, is a project's `ai.prompt_template`
    preference: house conventions put at the top of prompt.txt.

    Raises GeminiError when Gemini fails for any reason but its rate limit.
    """
    file_tree = _build_file_tree(resolved, project_dir)
    rel_to_abs = _by_relative_path(resolved.included, project_dir)
    selected_rel: list[str] = []
    reasons: dict[Path, tuple[str, ...]] = {}
    method = USED_LOCAL
    rate_limited = smart = False
    problem = ""

    if api_key:
        # Imported here: it loads httpx, which a local search never needs.
        from contextzip.ai import gemini

        try:
            selected_rel = gemini.select_files(
                api_key=api_key,
                prompt=prompt,
                file_tree=file_tree,
                ecosystem=ecosystem,
                max_files=max_files,
            )
            method = USED_GEMINI
        except gemini.GeminiRateLimitError:
            rate_limited = True
        # Every other GeminiError (bad key, network, ...) is the caller's to show.

    if method == USED_LOCAL:
        from contextzip.ai import local

        model, problem = _smart_search()
        smart = model is not None
        matches = local.search(
            prompt=prompt,
            project_dir=project_dir,
            file_tree=file_tree,
            max_files=max_files,
            closeness=model.closeness if model is not None else None,
        )
        selected_rel = [m.path for m in matches]
        reasons = {rel_to_abs[m.path]: m.words for m in matches}

    return Selection(
        paths=[rel_to_abs[rel] for rel in selected_rel if rel in rel_to_abs],
        prompt_txt=_build_prompt_txt(prompt, selected_rel, ecosystem, method, prompt_template=prompt_template, smart=smart),
        method=method,
        reasons=reasons,
        smart=smart,
        problem=problem,
        rate_limited=rate_limited,
    )


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _smart_search():
    """(the model, "") when smart search is set up, (None, why it can't be used) otherwise. "" when it's just off."""
    from contextzip.ai import model_store

    if not model_store.is_installed():
        return None, ""
    if not model_store.has_numpy():
        return None, f"Smart search needs numpy: {model_store.numpy_command()}"
    try:
        from contextzip.ai import meaning

        return meaning.Model(model_store.model_dir()), ""
    except Exception as exc:  # noqa: BLE001 — a damaged model or numpy must never stop a run that works without them
        return None, f"Smart search couldn't start ({type(exc).__name__}). To set it up again: contextzip config --smart-search"


def _by_relative_path(included: list[Path], project_dir: Path) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for path in included:
        try:
            out[path.relative_to(project_dir).as_posix()] = path
        except ValueError:
            continue  # a link to a file outside the project
    return out


def _build_file_tree(resolved: ResolveResult, project_dir: Path) -> list[tuple[str, int]]:
    """
    The candidates as (relative_posix_path, size_bytes) tuples. Binary files
    and files that have vanished are left out: neither method can use them.
    """
    binary = set(resolved.binary_files)
    tree: list[tuple[str, int]] = []
    for rel, path in _by_relative_path(resolved.included, project_dir).items():
        if path in binary:
            continue
        size = resolved.sizes.get(path)
        if size is None:
            try:
                size = path.stat().st_size
            except OSError:
                continue
        tree.append((rel, size))
    return tree


def _build_prompt_txt(
    prompt: str,
    selected_rel: list[str],
    ecosystem: str,
    method: str,
    prompt_template: str = "",
    smart: bool = False,
) -> str:
    """
    Build the prompt.txt to include inside the ZIP.

    Any AI tool that receives the ZIP immediately sees the project's own
    conventions (if any are configured), the task description, the
    framework, and exactly which files were selected and why.
    """

    if method == USED_GEMINI:
        selector_label = "contextzip AI (Gemini)"
    elif smart:
        selector_label = "contextzip (a search of the project for the task's words and meaning)"
    else:
        selector_label = "contextzip (a search of the project for the task's words)"

    lines: list[str] = []

    if prompt_template:
        lines.append("Project conventions:")
        lines.append(prompt_template)
        lines.append("")

    lines.extend(
        [
            f"Task: {prompt}",
            "",
            f"Framework: {ecosystem}",
            "",
        ]
    )

    if selected_rel:
        lines.append(f"Files selected by {selector_label}:")
        for rel in selected_rel:
            lines.append(f"  - {rel}")
    else:
        lines.append("(No files selected)")

    return "\n".join(lines) + "\n"

