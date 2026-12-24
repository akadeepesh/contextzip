"""
cli_ai.py — Runs file selection for --prompt and shows how it went.

Wraps ai/selector.py with a progress line, the rate-limit warning and error
handling. Raises SystemExit on a hard failure, so cli.py stays clean.

Imported by cli.py; nothing here imports from cli.py (no circular deps).
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from contextzip.cli_display import (
    console,  # one console, so --json silences it
    err,
    info,
    print_ai_selection,
    status,
    warn,
)


def run_ai_selection(
    *,
    resolved,
    project_dir: Path,
    prompt: str,
    ecosystem: str,
    api_key: str | None,
    max_files: int | None = None,
    prompt_template: str = "",
    preview: bool = False,
    con: Console = console,
):
    """
    Pick the files for *prompt* (see ai.selector.ai_select), print them, and
    return the Selection. It may be empty: what that means is up to the caller.

    *preview* is a dry run: no ZIP follows, so none is mentioned.
    Exits with code 1 when Gemini fails for any reason but its rate limit.
    """
    from contextzip.ai.selector import USED_GEMINI, ai_select

    label = "Asking Gemini to select relevant files…" if api_key else "Searching your files for the task…"
    failure = None
    with status(f"[cyan]{label}[/]", con=con):
        try:
            selection = ai_select(
                resolved=resolved,
                project_dir=project_dir,
                prompt=prompt,
                ecosystem=ecosystem,
                api_key=api_key,
                max_files=max_files,
                prompt_template=prompt_template,
            )
        except Exception as exc:
            from contextzip.ai.gemini import GeminiError

            if not isinstance(exc, GeminiError):
                raise
            failure = exc
    if failure is not None:
        err(f"Gemini error: {failure}")
        info('To search your files without Gemini, set "ai": {"provider": "local"} in .contextzip/config.json.')
        raise SystemExit(1)

    if selection.rate_limited:
        warn("Gemini is rate limited, so your files were searched on this machine instead")
    if selection.paths:
        print_ai_selection(selection, project_dir, prompt, by_gemini=selection.method == USED_GEMINI, preview=preview, con=con)
    return selection
