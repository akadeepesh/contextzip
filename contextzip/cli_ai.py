"""
cli_ai.py — Runs file selection for --prompt and shows how it went.

Wraps ai/selector.py with a progress line, the rate-limit warning and error
handling. Raises SystemExit on a hard failure, so cli.py stays clean. Also
turns smart search on and off for `contextzip config`.

Imported by cli.py; nothing here imports from cli.py (no circular deps).
"""

from __future__ import annotations

from pathlib import Path

from rich.console import Console

from contextzip.cli_display import (
    console,  # one console, so --json silences it
    err,
    human_size,
    info,
    literal,
    ok,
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
    if selection.problem:
        warn(literal(f"{selection.problem} (only the task's words were searched for)"))
    if selection.paths:
        print_ai_selection(selection, project_dir, prompt, by_gemini=selection.method == USED_GEMINI, preview=preview, con=con)
    return selection


def set_smart_search(on: bool, *, con: Console = console) -> None:
    """`contextzip config --smart-search` and `--no-smart-search`. Exits with code 1 when it can't be done."""
    from contextzip.ai import model_store
    from contextzip.config import get_api_key

    if not on:
        try:
            removed = model_store.remove()
        except OSError as exc:
            err(literal(f"Couldn't delete {model_store.model_dir().parent}: {exc.strerror or exc}"))
            raise SystemExit(1)
        if removed:
            ok("Smart search is off", "the model was deleted", con=con)
        else:
            info("Smart search wasn't on.", con=con)
        return

    if not model_store.has_numpy():
        err("Smart search needs numpy, which isn't installed.")
        info(literal(f"Run: {model_store.numpy_command()}"), con=con)
        info("Then run contextzip config --smart-search again.", con=con)
        raise SystemExit(1)
    if model_store.is_installed() and model_store.verify():
        ok("Smart search is already on", literal(str(model_store.model_dir())), con=con)
    else:
        total = human_size(model_store.DOWNLOAD_BYTES)
        try:
            with status(f"[cyan]Downloading {model_store.NAME} from huggingface.co ({total})…[/]", con=con) as spinner:

                def progress(done: int) -> None:
                    if spinner is not None:
                        spinner.update(f"[cyan]Downloading {model_store.NAME} from huggingface.co ({human_size(done)} of {total})…[/]")

                model_store.install(progress)
        except model_store.ModelError as exc:
            err(literal(str(exc)))
            raise SystemExit(1)
        ok("Smart search is on", literal(str(model_store.model_dir())), con=con)
        info("--prompt now finds files by meaning as well as words, on this machine. It won't use the network again.", con=con)
    if get_api_key():
        info('You have a Gemini key, so --prompt asks Gemini. To use this instead, set "ai": {"provider": "local"} in .contextzip/config.json.', con=con)


def print_smart_search(*, con: Console = console) -> None:
    """One line for `contextzip config`."""
    from contextzip.ai import model_store

    if not model_store.is_installed():
        info(f"Smart search is off. To let --prompt find files by meaning too ({human_size(model_store.DOWNLOAD_BYTES)} download): contextzip config --smart-search", con=con)
    elif not model_store.has_numpy():
        warn(literal(f"Smart search needs numpy: {model_store.numpy_command()}"), con=con)
    else:
        ok("Smart search is on", literal(str(model_store.model_dir())), con=con)
