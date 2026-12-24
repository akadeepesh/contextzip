"""
The embeddings experiment: does a small local model beat contextzip's keyword search?

    python tools/search_bench/embed.py vectors --work DIR            # needs DIR/models, see README.md
    python tools/search_bench/embed.py score   --work DIR --group tune|report

"vectors" scores every candidate file for every case, by keyword and by
meaning, and saves the scores. "score" combines them. "cost --repo NAME"
measures the time a real run would add. Needs numpy, tokenizers,
safetensors and onnxruntime. contextzip itself needs none of them.
"""

from __future__ import annotations

import argparse
import inspect
import json
import pickle
import random
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import bench  # noqa: E402  (puts the repository on sys.path)
import numpy as np  # noqa: E402

from contextzip.ai import local  # noqa: E402

PROMPTS = json.loads((bench.HERE / "prompts.json").read_text(encoding="utf-8"))
MAX_FILE = 200_000  # bytes of one file that are embedded
RERANK = 30  # MiniLM is slow, so it only scores the best files of each of the other two rankings,
BEST_CHUNKS = 3  # and in each only the chunks potion likes best
MINILM_EVERY = 6  # and only every sixth commit; hand-written prompts are all scored

_STARTS = re.compile(
    r"^\s*(?:(?:export|default|public|private|protected|internal|static|final|abstract|async|pub(?:\(\w+\))?|override)\s+)*"
    r"(?:def|class|func|function|fn|impl|struct|enum|trait|interface|module|type|const\s+\w+\s*=\s*(?:async\s*)?(?:\(|function))\b"
    r"|^\s*(?:public|private|protected)\s.*\(.*\{\s*$"
)


def chunks(rel: str, data: bytes) -> list[str]:
    """The file cut at functions and classes, at most 25 lines each, with the path on top."""
    text = data[:MAX_FILE].decode("utf-8", "replace")
    head = " ".join(bench.split_words(rel)) + "\n"
    if local._is_minified(data):
        return [head]
    out: list[str] = []
    part: list[str] = []
    for line in text.splitlines():
        if part and (len(part) >= 25 or (len(part) >= 5 and _STARTS.match(line))):
            out.append(head + "\n".join(part))
            part = []
        if line.strip():
            part.append(line.strip()[:400])
    if part or not out:
        out.append(head + "\n".join(part))
    return out


def _tokenizer(folder: Path, padding, max_tokens: int):
    import tokenizers  # 1.0 or later

    tokenizers.set_max_threads(2)
    tokens = tokenizers.Tokenizer.from_file(str(folder / "tokenizer.json"))
    tokens.padding, tokens.truncation = padding, tokenizers.Truncation(max_tokens)
    return tokens.compile()


class Potion:
    """potion-code-16M-v2: a table of word vectors, averaged."""

    def __init__(self, folder: Path):
        from safetensors.numpy import load_file

        self.table = load_file(folder / "model.safetensors")["embeddings"].astype(np.float32)
        self.tokens = _tokenizer(folder, None, 512)

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.table.shape[1]), np.float32)
        for at in range(0, len(texts), 1024):
            for i, enc in enumerate(self.tokens.encode_batch(texts[at : at + 1024], add_special_tokens=False), at):
                if enc.ids:
                    out[i] = self.table[enc.ids].mean(0)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


class MiniLM:
    """all-MiniLM-L6-v2, int8, on the CPU."""

    def __init__(self, folder: Path, threads: int):
        import onnxruntime as ort
        import tokenizers

        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        self.net = ort.InferenceSession(str(folder / "model.onnx"), options, providers=["CPUExecutionProvider"])
        self.names = {i.name for i in self.net.get_inputs()}
        self.tokens = _tokenizer(folder, tokenizers.Padding(), 256)

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), 384), np.float32)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        for at in range(0, len(order), 32):
            ids = order[at : at + 32]
            batch = self.tokens.encode_batch([texts[i] for i in ids])
            mask = np.array([e.attention_mask for e in batch], np.int64)
            feed = {"input_ids": np.array([e.ids for e in batch], np.int64), "attention_mask": mask, "token_type_ids": np.zeros_like(mask)}
            hidden = self.net.run(None, {k: v for k, v in feed.items() if k in self.names})[0]
            out[ids] = (hidden * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


def _keyword_scores():
    """local.rank, but returning every file's score, so the scores can be combined."""
    source, cut, _ = inspect.getsource(local.rank).partition("    # Rounded, so")
    assert cut
    scope = dict(vars(local))
    exec("from __future__ import annotations\n" + source + "    return scores, _mentioned(prompt, [d.path for d in docs])\n", scope)
    return scope["rank"]


keyword_scores = _keyword_scores()


class Store:
    """Best chunk of each (path, blob) for a query. Each file is embedded once."""

    def __init__(self, model):
        self.model, self.rows, self.parts, self.n, self.seconds = model, {}, [], 0, 0.0

    def add(self, files: list[tuple[str, str]], blobs: dict[str, bytes]) -> None:
        texts = []
        for key in files:
            if key not in self.rows:
                cut = chunks(key[0], blobs.get(key[1], b""))
                self.rows[key] = (self.n + len(texts), len(cut))
                texts += cut
        if texts:
            started = time.perf_counter()
            self.parts.append(self.model.embed(texts))
            self.seconds += time.perf_counter() - started
            self.n += len(texts)

    def top_chunks(self, prompt: str, rel: str, sha: str, data: bytes) -> list[str]:
        at, n = self.rows[(rel, sha)]
        sims = self.parts[0][at : at + n] @ self.model.embed([prompt])[0]
        cut = chunks(rel, data)
        return [cut[i] for i in np.argsort(-sims, kind="stable")[:BEST_CHUNKS]]

    def best(self, prompt: str, files: list[tuple[str, str]]) -> np.ndarray:
        if len(self.parts) > 1:
            self.parts = [np.concatenate(self.parts)]
        sims = self.parts[0] @ self.model.embed([prompt])[0]
        return np.array([sims[a : a + n].max() for a, n in (self.rows[f] for f in files)], np.float32)


def vectors(job: tuple[str, dict, bool]) -> str:
    work, spec, use_minilm = Path(job[0]), job[1], job[2]
    started = time.perf_counter()
    repo = bench.Repo(bench.repo_dir(work, spec))
    cases = [{**c, "kind": "commit", "at": c["parent"]} for c in repo.cases()[0]]
    cases += [{"prompt": p, "answers": a, "kind": "hand", "at": spec["sha"], "sha": p, "named": False} for p, a in PROMPTS[spec["repo"]]]
    potion = Store(Potion(work / "models/potion"))
    minilm = MiniLM(work / "models/minilm", 2) if use_minilm else None
    known: dict[str, np.ndarray] = {}
    out = []
    for number, case in enumerate(cases):
        if minilm and case["kind"] == "commit" and number % MINILM_EVERY:
            continue
        tree = repo.tree(case["at"])
        repo.load({sha for sha, size in tree.values() if size <= local.MAX_CONTENT_BYTES})
        tree = {rel: v for rel, v in tree.items() if b"\0" not in repo.blobs.get(v[0], b"")[:512]}
        case["answers"] = [a for a in case["answers"] if a in tree]
        if not case["answers"]:
            continue
        terms = local.parse_task(case["prompt"])
        docs = [local.scan(rel, repo.blobs[sha], terms) if sha in repo.blobs else local.Doc(rel) for rel, (sha, _) in tree.items()]
        scores, mentioned = keyword_scores(case["prompt"], docs)
        paths = list(tree)
        files = [(rel, tree[rel][0]) for rel in paths]
        potion.add(files, repo.blobs)
        row = {
            "repo": spec["repo"], "group": spec["group"], "paths": paths, "mentioned": mentioned,
            "kw": np.array([scores.get(p, 0.0) for p in paths], np.float32),
            "potion": potion.best(case["prompt"], files),
            "side": np.array([local._kind(p) is not None for p in paths]),
            **{k: case[k] for k in ("prompt", "answers", "kind", "named", "sha")},
        }  # fmt: skip
        if minilm:
            rough = row["potion"] - 0.1 * row["side"]
            pool = sorted(set(np.argsort(-row["kw"], kind="stable")[:RERANK]) | set(np.argsort(-rough, kind="stable")[:RERANK]))
            texts = {i: potion.top_chunks(case["prompt"], *files[i], repo.blobs.get(files[i][1], b"")) for i in pool}
            new = sorted({t for cut in texts.values() for t in cut} - known.keys())
            if new:
                known.update(zip(new, minilm.embed(new)))
            asked = minilm.embed([case["prompt"]])[0]
            row["minilm"] = np.full(len(paths), -1.0, np.float32)
            for i in pool:
                row["minilm"][i] = max(float(known[t] @ asked) for t in texts[i])
        out.append(row)
    folder = work / ("vectors-minilm" if minilm else "vectors-potion")
    folder.mkdir(exist_ok=True)
    (folder / (spec["repo"].replace("/", "__") + ".pkl")).write_bytes(pickle.dumps(out))
    note = f"{spec['repo']}: {len(out)} cases in {time.perf_counter() - started:.0f} s, potion {potion.n} chunks in {potion.seconds:.1f} s"
    return note + (f", MiniLM {len(known)} chunks" if minilm else "")


def ranking(row: dict, how: str, model: str, weight: float, side: float) -> list[str]:
    """how: "alone" (model only), "sum" (scaled scores added) or "rrf" (ranks combined, k = 60)."""
    kw = row["kw"]
    if model:
        sim = np.where(row[model] < 0, 0, row[model]) * np.where(row["side"], side, 1.0)
        seen = sim[row[model] > -1]
        low = np.median(seen)
        near = np.clip((sim - low) / max(seen.max() - low, 1e-6), 0, None)
    if how == "keyword":
        final = kw
    elif how == "alone":
        final = near
    elif how == "sum":
        final = kw / max(kw.max(), 1e-6) + weight * near
    else:
        def place(x):
            r = np.empty(len(x))
            r[np.argsort(-x, kind="stable")] = np.arange(len(x))
            return np.where(x > 0, 1 / (61 + r), 0)

        final = place(kw) + weight * place(near)
    order = [row["paths"][i] for i in np.argsort(-np.round(final, 6), kind="stable")[:40] if final[i] > 0]
    return list(dict.fromkeys(row["mentioned"] + order))[:12]


def rows_for(rows: list[dict], *setting) -> list[dict]:
    return [{**{k: r[k] for k in ("repo", "answers", "kind", "named")}, "ms": 0, "got": ranking(r, *setting)} for r in rows]


def line(label: str, got: list[dict], base: list[dict]) -> None:
    gaps = [bench.recall([a], 8) - bench.recall([b], 8) for a, b in zip(got, base)]
    rng = random.Random(1)
    means = sorted(sum(rng.choices(gaps, k=len(gaps))) / len(gaps) for _ in range(1000))
    repos = sorted({r["repo"] for r in got})
    mean = {k: sum(bench.score([r for r in got if r["repo"] == x])[k] for x in repos) / len(repos) * 100 for k in ("r5", "r8", "r12", "first")}
    cells = " | ".join(f"{mean[k]:.1f}" for k in ("r5", "r8", "r12", "first"))
    print(f"| {label} | {len(got)} | {cells} | {sum(gaps) / len(gaps) * 100:+.1f} ({means[25] * 100:+.1f} to {means[974] * 100:+.1f}) |")


CHOSEN = [("alone", "potion", 0, 0.35), ("sum", "potion", 1.2, 0.35)]  # chosen on the tune repositories, before any report run


def score(work: Path, group: str, grid: bool, minilm: bool) -> None:
    rows = [r for p in sorted((work / ("vectors-minilm" if minilm else "vectors-potion")).glob("*.pkl")) for r in pickle.loads(p.read_bytes()) if r["group"] == group]
    models = [m for m in ("potion", "minilm") if m in rows[0]]
    if grid:
        settings = [("alone", m, 0, s) for m in models for s in (0.35, 0.5, 0.7)]
        settings += [("sum", m, w, s) for m in models for w in (0.3, 0.5, 0.8, 1.2, 1.8) for s in (0.35, 0.5, 0.7)]
        settings += [("rrf", m, w, s) for m in models for w in (0.5, 1, 1.5) for s in (0.35, 0.5)]
    else:
        settings = CHOSEN
    for kind in ("commit", "hand"):
        mine = [r for r in rows if r["kind"] == kind]
        base = rows_for(mine, "keyword", "", 0, 0)
        print(f"\n{group}, {kind} prompts\n\n| Method | Cases | R@5 | R@8 | R@12 | First right | R@8 minus keyword, points (95% interval) |\n|---|--:|--:|--:|--:|--:|--:|")
        line("keyword", base, base)
        for s in settings:
            line(" ".join(map(str, s)), rows_for(mine, *s), base)


def cost(work: Path, name: str) -> None:
    """What one run on a real checkout would add: load the model, cut every file, embed every chunk."""
    spec = next(r for r in bench.load_repos(None) if r["repo"] == name)
    repo = bench.Repo(bench.repo_dir(work, spec))
    tree = repo.tree(spec["sha"])
    repo.load({sha for sha, size in tree.values() if size <= local.MAX_CONTENT_BYTES})
    files = [(rel, repo.blobs[sha]) for rel, (sha, _) in tree.items() if sha in repo.blobs and b"\0" not in repo.blobs[sha][:512]]
    at = [time.perf_counter()]
    model = Potion(work / "models/potion")
    at.append(time.perf_counter())
    texts = [c for rel, data in files for c in chunks(rel, data)]
    at.append(time.perf_counter())
    made = model.embed(texts)
    at.append(time.perf_counter())
    load, cut, embed = (b - a for a, b in zip(at, at[1:]))
    slow = MiniLM(work / "models/minilm", 6)
    sample = random.Random(1).sample(texts, min(300, len(texts)))
    started = time.perf_counter()
    slow.embed(sample)
    each = (time.perf_counter() - started) / len(sample)
    print(f"{name}: {len(files)} files, {len(texts)} chunks, {made.nbytes / 1e6:.0f} MB of vectors")
    print(f"  potion: load {load:.2f} s, cut {cut:.2f} s, embed {embed:.2f} s. MiniLM, 6 threads: about {each * len(texts):.0f} s, from {len(sample)} chunks")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("vectors", "score", "cost"))
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--group", choices=("tune", "report"))
    parser.add_argument("--repo")
    parser.add_argument("--minilm", action="store_true", help="score with MiniLM too, on a sixth of the commits (slow)")
    parser.add_argument("--grid", action="store_true", help="every setting; only for the tune repositories")
    args = parser.parse_args()
    if args.command == "cost":
        cost(args.work, args.repo)
        return
    if args.command == "score":
        score(args.work, args.group or "tune", args.grid, args.minilm)
        return
    jobs = [(str(args.work), r, args.minilm) for r in bench.load_repos(args.group) if args.repo in (None, r["repo"])]
    with ProcessPoolExecutor(max_workers=5) as pool:
        for note in pool.map(vectors, jobs):
            print(note, flush=True)


if __name__ == "__main__":
    sys.exit(main())
