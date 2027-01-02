"""
ai/model_store.py — The model smart search uses: where it's kept, how it gets there.

Smart search is off until `contextzip config --smart-search` downloads the
model (32 MB, once). That is the only thing here that uses the network, and
the request says nothing about you or your project. The files are pinned to
one commit and checked against their SHA-256 before they're used. Having
them is what turns smart search on; `--no-smart-search` deletes them.

    potion-code-16M-v2 by MinishLab, MIT licence
    https://huggingface.co/minishlab/potion-code-16M-v2
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

NAME = "potion-code-16M-v2"
PAGE = f"https://huggingface.co/minishlab/{NAME}"
_COMMIT = "e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b"


@dataclass(frozen=True)
class ModelFile:
    name: str
    size: int
    sha256: str

    @property
    def url(self) -> str:
        return f"{PAGE}/resolve/{_COMMIT}/{self.name}"


FILES = (
    ModelFile("tokenizer.json", 1_024_340, "107bbdcbad4bff1d299b7a4c3a2fb17c52890688b7dd0e4c9deab79d3c4f3d45"),
    ModelFile("model.safetensors", 32_490_072, "75cf7a6c2171b230ad19b1e7d8e0b1aee86da5a02af8e7cacedd9921d227623c"),
)
DOWNLOAD_BYTES = sum(f.size for f in FILES)


class ModelError(Exception):
    """The model couldn't be downloaded or saved. The message is for the user."""


def model_dir() -> Path:
    """The folder of this version of the model (it may not exist yet)."""
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA", "").strip()
        base = Path(local) if local else Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        xdg = os.environ.get("XDG_DATA_HOME", "").strip()
        base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "contextzip" / "models" / f"{NAME}-{_COMMIT[:8]}"


def is_installed() -> bool:
    """Whether the model is here, going by names and sizes. verify() checks the contents."""
    folder = model_dir()
    try:
        return all((folder / f.name).stat().st_size == f.size for f in FILES)
    except OSError:
        return False


def has_numpy() -> bool:
    try:
        return importlib.util.find_spec("numpy") is not None
    except (ImportError, ValueError):
        return False


def verify() -> bool:
    """Whether every byte is what it should be."""
    folder = model_dir()
    try:
        return all(hashlib.sha256((folder / f.name).read_bytes()).hexdigest() == f.sha256 for f in FILES)
    except OSError:
        return False


def numpy_command() -> str:
    """How to add numpy to this install of contextzip."""
    from contextzip.install_info import install_method

    return {
        "pipx": "pipx inject contextzip numpy",
        "uv tool": "uv tool install contextzip --with numpy",
        "uv": "uv pip install numpy",
    }.get(install_method(), 'pip install "contextzip[search]"')


def install(progress: Callable[[int], None] = lambda done: None) -> None:
    """
    Download the model, check it and put it in place. *progress* gets the
    bytes downloaded so far. Nothing is left behind when it fails.
    """
    import httpx

    folder = model_dir()
    partial = folder.with_name(folder.name + f".partial-{os.getpid()}")
    done = 0
    try:
        partial.mkdir(parents=True, exist_ok=True)
        with httpx.Client(follow_redirects=True, timeout=30, headers={"User-Agent": "contextzip"}) as client:
            for f in FILES:
                digest = hashlib.sha256()
                size = 0
                with client.stream("GET", f.url) as response, open(partial / f.name, "wb") as out:
                    response.raise_for_status()
                    for block in response.iter_bytes(1 << 16):
                        size += len(block)
                        if size > f.size:
                            break
                        digest.update(block)
                        out.write(block)
                        progress(done + size)
                if digest.hexdigest() != f.sha256:
                    raise ModelError(f"{f.name} isn't the file contextzip expects, so it was thrown away. Try again later.")
                done += f.size
        shutil.rmtree(folder, ignore_errors=True)
        os.replace(partial, folder)
    except httpx.HTTPStatusError as exc:
        raise ModelError(f"The download failed: huggingface.co answered {exc.response.status_code}.") from exc
    except httpx.HTTPError as exc:
        raise ModelError(f"The download failed ({type(exc).__name__}). Check your connection and try again.") from exc
    except OSError as exc:
        raise ModelError(f"The model couldn't be saved to {folder}: {exc.strerror or exc}") from exc
    finally:
        shutil.rmtree(partial, ignore_errors=True)


def remove() -> bool:
    """Delete the model, any version of it. False if there was none."""
    folder = model_dir().parent
    if not folder.is_dir():
        return False
    found = False
    for path in folder.glob(f"{NAME}-*"):
        found = True
        shutil.rmtree(path)
    return found
