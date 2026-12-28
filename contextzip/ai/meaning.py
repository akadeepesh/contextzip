"""
ai/meaning.py — How close each file is to a task in meaning, not in words.

Smart search, the half of --prompt's local search the user turns on. Keyword
search (local.py) can't link "sign in" to `authenticate`; this can. It needs
numpy and a 32 MB model, downloaded once (see model_store.py). Nothing here
uses the network.

The model is potion-code-16M-v2: a table with one vector per word piece. A
text's vector is the average of its pieces' vectors, so there is no neural
network to run. Files are cut into short chunks at functions and classes, and
a file is as close as its closest chunk.

Like the keyword search it keeps no index and stores nothing.
"""

from __future__ import annotations

import json
import re
import struct
import unicodedata
from collections.abc import Iterable
from pathlib import Path

import numpy as np

MODEL_FILE = "model.safetensors"
TOKENIZER_FILE = "tokenizer.json"

_CHUNK_LINES = 25
_MIN_CHUNK_LINES = 5
_LINE_CHARS = 400
_MAX_FILE_BYTES = 200_000
_MAX_TOKENS = 512
_MAX_WORD = 100
# Chunks whose closeness is worked out exactly. The rest are estimated from
# the first dimensions, which hold most of a vector's length.
_EXACT = 3000
_ROUGH_DIMS = 64
_BATCH = 256

_STARTS = re.compile(
    r"\s*(?:(?:export|default|public|private|protected|internal|static|final|abstract|async|pub(?:\(\w+\))?|override)\s+)*"
    r"(?:def|class|func|function|fn|impl|struct|enum|trait|interface|module|type|const\s+\w+\s*=\s*(?:async\s*)?(?:\(|function))\b"
    r"|\s*(?:public|private|protected)\s.*\(.*\{\s*$"
)
_PATH_PART = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
# A run of letters and digits, one Chinese character, or one punctuation mark.
_WORD = re.compile("[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]|[^\\W_\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+|[^\\w\\s]|_")


def chunks(path: str, data: bytes) -> list[str]:
    """The file cut at functions and classes, at most 25 lines each, with the path's words on top."""
    head = " ".join(_PATH_PART.findall(path)) + "\n"
    out: list[str] = []
    part: list[str] = []
    for line in data[:_MAX_FILE_BYTES].decode("utf-8", "replace").splitlines():
        line = line[:_LINE_CHARS]
        if len(part) >= _CHUNK_LINES or (len(part) >= _MIN_CHUNK_LINES and _STARTS.match(line)):
            out.append(head + "\n".join(part))
            part = []
        line = line.strip()
        if line:
            part.append(line)
    if part or not out:
        out.append(head + "\n".join(part))
    return out


class _Pieces(dict):
    """{word: ids of its pieces}, filled in as words turn up (WordPiece: the longest known piece first)."""

    def __init__(self, vocab: dict[str, int]):
        super().__init__()
        self.vocab = vocab

    def __missing__(self, word: str) -> tuple[int, ...]:
        self[word] = found = self._split(word)
        return found

    def _split(self, word: str) -> tuple[int, ...]:
        if len(word) > _MAX_WORD:
            return ()
        ids = []
        at, prefix = 0, ""
        while at < len(word):
            for end in range(len(word), at, -1):
                piece = self.vocab.get(prefix + word[at:end])
                if piece is not None:
                    break
            else:
                return ()  # a word with an unknown part says nothing
            ids.append(piece)
            at, prefix = end, "##"
        return tuple(ids)


def _read_table(path: Path) -> np.ndarray:
    """The one tensor of a .safetensors file: a JSON header, then the raw numbers."""
    with open(path, "rb") as fh:
        (length,) = struct.unpack("<Q", fh.read(8))
        if length > 1_000_000:
            raise ValueError("not a model file")
        header = json.loads(fh.read(length))["embeddings"]
        if header["dtype"] != "F16":
            raise ValueError(f"unexpected number format {header['dtype']}")
        start, end = header["data_offsets"]
        fh.seek(8 + length + start)
        return np.frombuffer(fh.read(end - start), "<f2").reshape(header["shape"]).astype(np.float32)


class Model:
    def __init__(self, folder: Path):
        self.table = _read_table(folder / MODEL_FILE)
        tokenizer = json.loads((folder / TOKENIZER_FILE).read_text(encoding="utf-8"))
        self.pieces = _Pieces(tokenizer["model"]["vocab"])

    def tokens(self, text: str) -> list[int]:
        text = text.lower()
        if not text.isascii():
            text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
        pieces = self.pieces
        out: list[int] = []
        for word in _WORD.findall(text):
            out += pieces[word]
        return out[:_MAX_TOKENS]

    def closeness(self, prompt: str, files: Iterable[tuple[str, bytes]]) -> dict[str, float]:
        """{path: how close its closest chunk is to *prompt*}, at most 1. Empty when the prompt has no known word."""
        asked = self.table[self.tokens(prompt)].sum(0)
        length = float(np.linalg.norm(asked))
        if not length:
            return {}
        asked /= length

        paths: list[str] = []
        owner: list[int] = []  # which file each chunk is from
        sizes: list[int] = []
        flat: list[int] = []
        for path, data in files:
            for text in chunks(path, data):
                ids = self.tokens(text)
                if ids:
                    owner.append(len(paths))
                    sizes.append(len(ids))
                    flat += ids
            paths.append(path)
        if not flat:
            return {}

        ids = np.array(flat, np.int32)
        ends = np.cumsum(sizes)
        starts = ends - sizes
        # Every chunk's dot product with the prompt is exact and cheap; only its length is estimated.
        dots = np.add.reduceat((self.table @ asked)[ids], starts)
        rough = self._lengths(ids, starts, ends, np.arange(len(starts)), _ROUGH_DIMS)
        order = np.argsort(-dots / rough, kind="stable")[:_EXACT]
        exact = self._lengths(ids, starts, ends, order, None)
        lengths = rough * float(np.median(exact / rough[order]))
        lengths[order] = exact
        best = np.full(len(paths), -1.0)
        np.maximum.at(best, np.array(owner), dots / lengths)
        return {path: float(score) for path, score in zip(paths, best)}

    def _lengths(self, ids, starts, ends, which, dims: int | None) -> np.ndarray:
        """The length of the summed vectors of the chunks *which*, from the first *dims* dimensions."""
        table = self.table if dims is None else np.ascontiguousarray(self.table[:, :dims])
        out = np.empty(len(which), np.float32)
        for at in range(0, len(which), _BATCH):
            some = which[at : at + _BATCH]
            sizes = ends[some] - starts[some]
            cuts = np.cumsum(sizes) - sizes
            picked = np.concatenate([ids[starts[c] : ends[c]] for c in some])
            out[at : at + _BATCH] = np.linalg.norm(np.add.reduceat(table[picked], cuts), axis=1)
        return np.maximum(out, 1e-9)
