"""Smart search: --prompt finds files by meaning. Uses a tiny made-up model, never the real one."""

from __future__ import annotations

import hashlib
import json
import socket
import struct
import unittest
import zipfile
from dataclasses import replace
from pathlib import Path
from unittest import mock

import httpx
from click.testing import CliRunner

from contextzip import cli, doctor
from contextzip.ai import local, model_store
from tests.helpers import TempProject, chdir

HAS_NUMPY = model_store.has_numpy()
SECRET = "zq9SentinelValue7"

# "sign", "in" and "authenticate" point the same way; "color" and "red" another.
VECTORS = {"[UNK]": (0, 0, 0), "sign": (1, 0, 0), "in": (0.5, 0, 0), "authentic": (1, 0.1, 0), "##ate": (0.5, 0, 0), "color": (0, 1, 0), "red": (0, 1, 0.2), "x": (0, 0, 1)}


def write_model(folder: Path) -> dict[str, bytes]:
    numbers = b"".join(struct.pack("<3e", *v) for v in VECTORS.values())
    header = json.dumps({"embeddings": {"dtype": "F16", "shape": [len(VECTORS), 3], "data_offsets": [0, len(numbers)]}}).encode()
    files = {
        "tokenizer.json": json.dumps({"model": {"vocab": {word: i for i, word in enumerate(VECTORS)}}}).encode(),
        "model.safetensors": struct.pack("<Q", len(header)) + header + numbers,
    }
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)
    return files


class SmartProject(TempProject):
    """A project and a tiny model, with nowhere to connect to."""

    def setUp(self) -> None:
        super().setUp()
        self.model = self.tmp / "models" / f"{model_store.NAME}-test"
        self.contents = write_model(self.model)
        known = tuple(replace(f, size=len(self.contents[f.name]), sha256=hashlib.sha256(self.contents[f.name]).hexdigest()) for f in model_store.FILES)

        def no_network(*_a, **_k):
            raise AssertionError("tried to use the network")

        for patch in (
            mock.patch.object(model_store, "model_dir", return_value=self.model),
            mock.patch.object(model_store, "FILES", known),
            mock.patch.object(cli, "get_api_key", return_value=None),
            mock.patch("contextzip.config.get_api_key", return_value=None),
            mock.patch.object(cli, "diagnose_api_key", return_value=None),
            mock.patch.object(socket.socket, "connect", no_network),
            mock.patch.object(socket, "getaddrinfo", no_network),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        self.write("pyproject.toml", "[project]\nname='x'\n")
        self.write("app/session.py", "def authenticate():\n    pass\n")
        self.write("app/theme.py", "color = 'red'\n")

    def run_cli(self, *args: str):
        with chdir(self.root):
            return CliRunner().invoke(cli.main, list(args))

    def run_json(self, prompt: str, *args: str) -> dict:
        result = self.run_cli("-p", prompt, "--no-clipboard", "--json", *args)
        self.assertEqual(result.exit_code, 0, result.output)
        return json.loads(result.stdout)


@unittest.skipUnless(HAS_NUMPY, "needs numpy")
class SearchTests(SmartProject):
    def test_finds_a_file_that_shares_no_word_with_the_task(self):
        data = self.run_json("sign in")
        self.assertEqual(data["ai"]["selected"], ["app/session.py"])
        self.assertEqual(data["ai"]["matches"], {"app/session.py": []})
        self.assertTrue(data["ai"]["smart_search"])
        self.assertIn("app/session.py", Path(data["report"]).read_text(encoding="utf-8"))
        self.assertIn("close in meaning", Path(data["report"]).read_text(encoding="utf-8"))
        with zipfile.ZipFile(data["zip"]["path"]) as zf:
            self.assertIn("words and meaning", zf.read("prompt.txt").decode())
        self.assertIn("app/session.py  close in meaning", self.run_cli("-p", "sign in", "--dry-run", "--plain").output)

    def test_words_still_count(self):
        self.write("app/page.py", "sign = 1\n")
        data = self.run_json("sign in", "--dry-run")
        self.assertEqual(data["ai"]["selected"], ["app/page.py", "app/session.py"])
        self.assertEqual(data["ai"]["matches"], {"app/page.py": ["sign"], "app/session.py": []})

    def test_nothing_close_enough(self):
        self.assertEqual(self.run_json("xylophone", "--dry-run")["ai"]["selected"], [])

    def test_same_result_every_time(self):
        for i in range(20):
            self.write(f"app/f{i}.py", "authenticate\n")
        runs = [self.run_json("sign in", "--dry-run")["ai"]["selected"] for _ in range(2)]
        self.assertEqual(runs[0], runs[1])
        self.assertEqual(len(runs[0]), local.MAX_FILES)

    def test_never_sees_secrets_tests_or_docs(self):
        self.write(".contextzip/config.json", json.dumps({"always_include": [".env"]}))
        self.write(".env", f"SIGN={SECRET}\n")
        self.write("tests/test_session.py", "authenticate\n")
        self.write("README.md", "authenticate\n")
        self.write("app/application.properties", f"spring.password={SECRET}\n")
        seen: dict[str, bytes] = {}
        from contextzip.ai import meaning

        real = meaning.Model.closeness

        def spy(model, prompt, files):
            return real(model, prompt, (seen.setdefault(path, data) and (path, data) for path, data in files))

        with mock.patch.object(meaning.Model, "closeness", spy):
            self.run_json("sign in", "--dry-run")
        self.assertIn("app/session.py", seen)
        self.assertFalse({".env", "tests/test_session.py", "README.md"} & seen.keys())
        self.assertNotIn(SECRET.encode(), b"".join(seen.values()))

    def test_a_damaged_model_never_stops_a_run(self):
        path = self.model / "tokenizer.json"
        path.write_bytes(b"x" * path.stat().st_size)
        self.write("app/page.py", "sign = 1\n")
        data = self.run_json("sign in", "--dry-run")
        self.assertEqual(data["ai"]["selected"], ["app/page.py"])
        self.assertFalse(data["ai"]["smart_search"])
        self.assertIn("contextzip config --smart-search", data["warnings"][0])

    def test_words_the_model_does_not_know(self):
        from contextzip.ai import meaning

        model = meaning.Model(self.model)
        self.assertEqual(model.closeness("zzz", [("a.py", b"sign")]), {})
        self.assertEqual(model.closeness("sign", []), {})
        self.assertEqual(model.tokens("Authenticate, SIGN zzz"), [3, 4, 1])
        self.assertGreater(model.closeness("sign", [("q.py", b"authenticate"), ("z.py", b"red")])["q.py"], 0.9)


class SetupTests(SmartProject):
    def serve(self, contents: dict[str, bytes], status: int = 200):
        """huggingface.co, played by a function. Collects the requests."""
        self.asked: list[httpx.Request] = []

        def answer(request: httpx.Request) -> httpx.Response:
            self.asked.append(request)
            return httpx.Response(status, content=contents[request.url.path.rpartition("/")[2]])

        real = httpx.Client
        return mock.patch.object(httpx, "Client", lambda **kw: real(transport=httpx.MockTransport(answer), **kw))

    def config(self, *args: str):
        with mock.patch.object(model_store, "has_numpy", return_value=True):
            return self.run_cli("config", *args)

    def test_on_and_off(self):
        self.assertEqual(self.config("--no-smart-search").exit_code, 0)
        self.assertFalse(self.model.exists())
        self.assertIn("Smart search is off", self.config().output)
        self.assertIn("wasn't on", self.config("--no-smart-search").output)
        with self.serve(self.contents):
            result = self.config("--smart-search")
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertTrue(model_store.verify())
        self.assertEqual([p.name for p in self.model.parent.iterdir()], [self.model.name])
        self.assertIn("already on", self.config("--smart-search").output)  # no network here

    def test_json(self):
        off = json.loads(self.config("--no-smart-search", "--json").stdout)
        self.assertEqual((off["ok"], off["smart_search"]), (True, False))
        with self.serve(self.contents, status=503):
            result = self.config("--smart-search", "--json")
        failed = json.loads(result.stdout)
        self.assertEqual((result.exit_code, failed["ok"]), (1, False))
        self.assertIn("503", failed["error"])
        with self.serve(self.contents):
            self.assertTrue(json.loads(self.config("--smart-search", "--json").stdout)["smart_search"])
        self.assertEqual(self.config("--json").exit_code, 2)

    def test_the_request_says_nothing_about_the_user(self):
        model_store.remove()
        with self.serve(self.contents):
            self.config("--smart-search")
        for request in self.asked:
            self.assertTrue(str(request.url).startswith("https://huggingface.co/minishlab/potion-code-16M-v2/resolve/"))
            self.assertEqual(request.headers["user-agent"], "contextzip")
            self.assertEqual(set(request.headers), {"host", "accept", "accept-encoding", "connection", "user-agent"})

    def test_a_changed_or_oversized_file_is_refused(self):
        for bad in (b"y" * len(self.contents["model.safetensors"]), self.contents["model.safetensors"] + b"more"):
            model_store.remove()
            with self.subTest(size=len(bad)), self.serve({**self.contents, "model.safetensors": bad}):
                result = self.config("--smart-search")
                self.assertEqual(result.exit_code, 1)
                self.assertIn("isn't the file contextzip expects", " ".join(result.output.split()))
                self.assertEqual(list(self.model.parent.iterdir()), [])

    def test_a_failed_download_leaves_nothing(self):
        model_store.remove()
        with self.serve(self.contents, status=503):
            result = self.config("--smart-search")
        self.assertEqual(result.exit_code, 1)
        self.assertIn("503", result.output)
        self.assertEqual(list(self.model.parent.iterdir()), [])

    def test_without_numpy(self):
        with mock.patch.object(model_store, "has_numpy", return_value=False):
            result = self.run_cli("config", "--smart-search")
            self.assertEqual(result.exit_code, 1)
            self.assertIn("Run: ", result.output)
            self.write("app/page.py", "sign = 1\n")
            data = self.run_json("sign in", "--dry-run")
            check = doctor.check_smart_search()
        self.assertEqual(data["ai"]["selected"], ["app/page.py"])
        self.assertIn("needs numpy", data["warnings"][0])
        self.assertFalse(check.ok)

    def test_how_to_add_numpy(self):
        for method, command in (("pipx", "pipx inject contextzip numpy"), ("pip", 'pip install "contextzip[search]"')):
            with mock.patch("contextzip.install_info.install_method", return_value=method):
                self.assertEqual(model_store.numpy_command(), command)

    def test_doctor(self):
        with mock.patch.object(model_store, "has_numpy", return_value=True):
            self.assertTrue(doctor.check_smart_search().ok)
            path = self.model / "tokenizer.json"
            path.write_bytes(b"x" * path.stat().st_size)
            self.assertFalse(doctor.check_smart_search().ok)
        model_store.remove()
        self.assertTrue(doctor.check_smart_search().ok)


if __name__ == "__main__":
    unittest.main()
