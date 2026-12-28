"""--prompt: the search that runs on this machine, and when Gemini is used instead."""

from __future__ import annotations

import builtins
import json
import os
import socket
import subprocess
import sys
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from click.testing import CliRunner

from contextzip import cli
from contextzip.ai import gemini, local, model_store
from tests.helpers import HAS_GIT, TempProject, chdir

SECRET = "zq9SentinelValue7"


def pick(prompt: str, files: dict[str, str | bytes], n: int = 10) -> list[str]:
    return [m.path for m in find(prompt, files, n)]


def find(prompt: str, files: dict[str, str | bytes], n: int = 10) -> list[local.Match]:
    task = local.read_task(prompt)
    docs = [local.scan(rel, data.encode("utf-8") if isinstance(data, str) else data, task) for rel, data in files.items()]
    return local.rank(prompt, docs, n)


def count(word: str, text: str) -> int:
    task = local.read_task(word)
    return local.scan("x", text.encode("utf-8"), task).counts.get(task.terms[0].stem, 0)


class WordTests(unittest.TestCase):
    def test_words_inside_identifiers(self):
        self.assertEqual(count("http", "XMLHttpRequest xmlHttp XML_HTTP http2 HTTP"), 5)
        self.assertEqual(count("xml", "XMLHttpRequest xmlHttp XML_HTTP"), 3)
        self.assertEqual(count("limit", "RATE_LIMIT rateLimiter limits limited limiting"), 4)
        self.assertEqual(count("filename", "fileName filename FILENAME"), 3)

    def test_not_inside_other_words(self):
        self.assertEqual(count("port", "import report PORT airport ports"), 2)
        self.assertEqual(count("auth", "author unauth auth"), 1)

    def test_endings(self):
        self.assertEqual(count("queries", "query queries Query"), 3)
        self.assertEqual(count("caching", "cache caches cached"), 3)

    def test_camel_case_in_the_task(self):
        self.assertIn("github", [t.word for t in local.parse_task("GitHub login")])

    def test_filler_words_are_searched_only_when_nothing_else_is_left(self):
        self.assertEqual([t.word for t in local.parse_task("please fix the login code")], ["login"])
        self.assertEqual([t.word for t in local.parse_task("update the class")], ["update", "class"])
        self.assertEqual(local.parse_task("the a of"), [])


class RankTests(unittest.TestCase):
    def test_finds_a_file_by_its_contents(self):
        files = {"src/session.py": "def login():\n    timeout = 5\n", "src/other.py": "print(1)\n"}
        self.assertEqual(pick("fix login timeout", files), ["src/session.py"])

    def test_says_which_words_matched_as_the_task_spells_them(self):
        (match,) = find("limiting the logins", {"a.py": "login_limit = 1"})
        self.assertEqual(match.words, ("limiting", "logins"))

    def test_tests_docs_and_data_rank_lower_unless_asked_for(self):
        text = "login login"
        files = {"tests/test_a.py": text, "docs/a.md": text, "a.json": text, "src/zz.py": text}
        self.assertEqual(pick("login broken", files)[0], "src/zz.py")
        self.assertEqual(pick("login tests are flaky", files)[0], "tests/test_a.py")

    def test_old_migrations_rank_lower_unless_asked_for(self):
        files = {"db/20240101_reply.rb": "reply email", "app/reply.rb": "reply email " + "x " * 50}
        self.assertEqual(pick("reply email", files)[0], "app/reply.rb")
        self.assertEqual(pick("reply email migration", files)[0], "db/20240101_reply.rb")

    def test_a_file_the_task_names_comes_first(self):
        files = {"src/session.py": "login redirect " * 5, "src/routes.py": "x = 1"}
        self.assertEqual(pick("login redirect in routes.py", files)[0], "src/routes.py")
        self.assertEqual(pick(r"login redirect in src\routes.py", files)[0], "src/routes.py")

    def test_how_a_task_can_name_a_file(self):
        paths = ["src/routes.py", ".env", "app/[id]/(main)/page.tsx", *(f"{d}/index.ts" for d in "abcd")]
        for task in ("fix `routes.py`.", "(see ./src/routes.py)", r"SRC\Routes.py is slow", '"routes.py", please'):
            with self.subTest(task=task):
                self.assertEqual(local._mentioned(task, paths), ["src/routes.py"])
        self.assertEqual(local._mentioned("document .env", paths), [".env"])
        self.assertEqual(local._mentioned("app/[id]/(main)/page.tsx breaks", paths), ["app/[id]/(main)/page.tsx"])
        self.assertEqual(local._mentioned("index.ts is slow, e.g. v1.2 ...", paths), [])  # four files share that name

    def test_a_very_long_word_is_not_slow(self):
        started = time.perf_counter()
        pick("l" * 200_000 + " login", {"a.py": "login"})
        self.assertLess(time.perf_counter() - started, 2)

    def test_defining_a_word_beats_using_it(self):
        files = {"a.py": "x = login()\n", "b.py": "def login():\n"}
        self.assertEqual(pick("login", files)[0], "b.py")

    def test_words_of_the_task_next_to_each_other_beat_the_same_words_apart(self):
        apart = "limit = 1\nx = 2\nrate = 3\n"
        self.assertEqual(pick("rate limit", {"a.py": apart, "b.py": "rateLimit = 1\nx = 2\ny = 3\n"})[0], "b.py")
        self.assertEqual(find("rate limit", {"a.py": "rate_limit, RATE-LIMIT rate xx limit"})[0].path, "a.py")

    def test_words_close_together_beat_the_same_words_far_apart(self):
        gap = "x = 1\n" * 60
        files = {"a.py": f"session\n{gap}cookie\n", "b.py": f"session\ncookie\n{gap}"}
        self.assertEqual(pick("cookie expires with the session", files)[0], "b.py")

    def test_a_name_spelled_like_code(self):
        files = {"a.py": "hosts_trusted = trusted.hosts\n", "b.py": "x = trusted_hosts\n"}
        self.assertEqual(pick("check `trusted_hosts`", files)[0], "b.py")

    def test_a_matching_test_raises_the_file_it_tests(self):
        body = "discount\n"
        files = {"src/cart.py": body, "src/bill.py": body, "tests/test_cart.py": "discount rounding\n" * 5}
        found = pick("discount rounding", files)
        self.assertLess(found.index("src/cart.py"), found.index("src/bill.py"))
        files = {"a/Order.java": body, "a/Bill.java": body, "a/OrderTest.java": "discount rounding\n" * 5}
        found = pick("discount rounding", files)
        self.assertLess(found.index("a/Order.java"), found.index("a/Bill.java"))

    def test_a_file_that_shares_no_word_is_left_out_whatever_its_tests_say(self):
        self.assertNotIn("src/cart.py", pick("discount", {"src/cart.py": "x", "tests/test_cart.py": "discount"}))

    def test_nothing_in_common(self):
        for prompt in ("repaint the garage", "", "   ", "!!! ???", "the of a", "42"):
            with self.subTest(prompt=prompt):
                self.assertEqual(pick(prompt, {"a.py": "print(1)"}), [])
        self.assertEqual(pick("login", {}), [])

    def test_other_languages(self):
        files = {"a.py": "# вход в систему", "b.py": "# 登录超时处理", "c.py": "# sesión caducada", "d.py": "# ログイン画面", "e.py": "# 로그인 오류", "f.py": "x"}
        self.assertEqual(pick("исправь Вход", files), ["a.py"])
        self.assertEqual(pick("修复登录超时", files)[0], "b.py")
        self.assertEqual(pick("arregla la sesión", files), ["c.py"])
        self.assertEqual(pick("ログインを直して", files), ["d.py"])
        self.assertEqual(pick("로그인을 고쳐줘", files), ["e.py"])
        self.assertEqual(pick("修复login页面", {"a.py": "login", "b.py": "x"}), ["a.py"])

    def test_strange_input_never_raises(self):
        files = {"a.py": b"\xff\xfe\x80 login \xc3", "b.py": b"", "c.py": "\u0130 login ß".encode()}
        for prompt in ("login \udc80 \U0001f600", "l" * 50_000, "\u0130stanbul ß login", "a.b.c ../../x.py [red]"):
            with self.subTest(prompt=prompt[:20]):
                pick(prompt, files)

    def test_minified_files_count_by_path_only(self):
        blob = "login();" * 5000
        self.assertEqual(pick("login", {"vendor.js": blob, "a.js": "login()"}), ["a.js"])
        self.assertEqual(pick("vendor", {"vendor.js": blob}), ["vendor.js"])

    def test_same_order_every_time(self):
        files = {f"src/f{i}.py": "login timeout" for i in range(30)}
        expected = pick("login timeout", files)
        self.assertEqual(expected, sorted(files)[:10])
        self.assertEqual(pick("login timeout", dict(reversed(list(files.items())))), expected)


class SearchTests(TempProject):
    def search(self, prompt: str, *rels: str, size: int | None = None) -> list[local.Match]:
        tree = [(rel, size if size is not None else 100) for rel in rels]
        return local.search(prompt=prompt, project_dir=self.root, file_tree=tree)

    def test_secret_files_are_never_opened(self):
        self.write(".env", f"LOGIN_TOKEN={SECRET}\n")
        self.write("certs/server.pem", f"login {SECRET}\n")
        self.write("app.py", "login\n")
        opened: list[str] = []
        real_open = builtins.open

        def spy(file, *args, **kwargs):
            opened.append(Path(str(file)).name)
            return real_open(file, *args, **kwargs)

        with mock.patch.object(builtins, "open", spy):
            found = self.search(f"login token {SECRET}", ".env", "certs/server.pem", "app.py")
        self.assertEqual([m.path for m in found], ["app.py"])
        self.assertEqual(opened, ["app.py"])

    def test_a_secret_file_can_still_be_found_by_name(self):
        self.write(".env", f"X={SECRET}\n")
        self.assertEqual([m.path for m in self.search("document the .env variables", ".env")], [".env"])

    def test_spring_passwords_cannot_be_searched_for(self):
        self.write("src/main/resources/application.properties", f"spring.datasource.password={SECRET}\nserver.port=1\n")
        rel = "src/main/resources/application.properties"
        self.assertEqual(self.search(SECRET, rel), [])
        self.assertEqual([m.path for m in self.search("datasource", rel)], [rel])

    def test_files_that_vanish_or_cannot_be_read(self):
        self.write("a.py", "login")
        (self.root / "login_dir.py").mkdir()  # opening it fails like a permission error
        found = [m.path for m in self.search("login", "a.py", "gone_login.py", "login_dir.py")]
        self.assertEqual(sorted(found), ["a.py", "login_dir.py"])

    def test_huge_files_count_by_path_only(self):
        self.write("big.py", "login\n")
        self.assertEqual(self.search("login", "big.py", size=local.MAX_CONTENT_BYTES + 1), [])
        self.assertEqual(len(self.search("big", "big.py", size=local.MAX_CONTENT_BYTES + 1)), 1)


class PromptTests(TempProject):
    """The whole command, with a project, no network, and whatever key each test gives it."""

    def setUp(self) -> None:
        super().setUp()
        self.write("pyproject.toml", "[project]\nname='x'\n")
        self.write("app/session.py", "def login_redirect():\n    return 1\n")
        self.write("app/colors.py", "RED = 1\n")
        self.write("app/login_page.py", "title = 1\n")
        # Whatever is set up on this machine, smart search is off here.
        off = mock.patch.object(model_store, "model_dir", return_value=self.tmp / "no-model")
        off.start()
        self.addCleanup(off.stop)

    def run_cli(self, *args: str, prompt: str = "fix the login redirect", key: str | None = None):
        def no_network(*_a, **_k):
            raise AssertionError("tried to use the network")

        with chdir(self.root), mock.patch.object(cli, "get_api_key", return_value=key), mock.patch.object(
            cli, "diagnose_api_key", return_value=None
        ), mock.patch.object(socket.socket, "connect", no_network), mock.patch.object(socket, "getaddrinfo", no_network):
            return CliRunner().invoke(cli.main, ["-p", prompt, "--no-clipboard", *args])

    def run_json(self, *args: str, code: int = 0, **kwargs) -> dict:
        result = self.run_cli("--json", *args, **kwargs)
        self.assertEqual(result.exit_code, code, result.output)
        return json.loads(result.stdout)

    def names(self, data: dict) -> list[str]:
        with zipfile.ZipFile(data["zip"]["path"]) as zf:
            return zf.namelist()

    def config(self, **ai) -> None:
        self.write(".contextzip/config.json", json.dumps({"ai": ai}))

    def test_no_key_needs_no_setup_and_no_network(self):
        data = self.run_json()
        self.assertEqual(data["ai"]["prompt"], "fix the login redirect")
        self.assertEqual(data["ai"]["method"], "local")
        self.assertEqual(data["ai"]["selected"], ["app/session.py", "app/login_page.py"])
        self.assertEqual(data["ai"]["matches"]["app/session.py"], ["login", "redirect"])
        names = self.names(data)
        self.assertTrue(any(n.endswith("app/session.py") for n in names))
        self.assertFalse(any(n.endswith("colors.py") for n in names))

    def test_terminal_output_never_claims_gemini(self):
        for args in ((), ("--dry-run",)):
            result = self.run_cli("--plain", *args)
            self.assertEqual(result.exit_code, 0, result.output)
            self.assertIn("app/session.py  matches: login, redirect", result.output)
            self.assertNotIn("Gemini selected", result.output)
            self.assertNotIn("Asking Gemini", result.output)

    def test_prompt_txt_and_report(self):
        self.config(prompt_template="We use pytest.")
        data = self.run_json()
        with zipfile.ZipFile(data["zip"]["path"]) as zf:
            text = zf.read("prompt.txt").decode()
        self.assertTrue(text.startswith("Project conventions:\nWe use pytest."))
        self.assertIn("  - app/session.py", text)
        self.assertNotIn("Gemini", text)
        report = Path(data["report"]).read_text(encoding="utf-8")
        self.assertIn("a search on this machine", report)
        self.assertIn("matches: login, redirect", report)

    def test_dry_run_reports_the_files_and_writes_nothing(self):
        data = self.run_json("--dry-run")
        self.assertEqual(data["ai"]["selected"][0], "app/session.py")
        self.assertIsNone(data["zip"])
        self.assertFalse((self.root / ".contextzip").exists())

    def test_nothing_matches(self):
        data = self.run_json(prompt="repaint the garage", code=1)
        self.assertEqual(data["error"], "No files match that task.")
        self.assertEqual(data["ai"]["selected"], [])
        dry = self.run_json("--dry-run", prompt="repaint the garage")
        self.assertEqual(dry["warnings"], ["No files match that task."])

    def test_markup_in_the_task_is_plain_text(self):
        result = self.run_cli("--plain", "--dry-run", prompt="login [/red] [bold]")
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("[/red]", result.output)

    def test_max_files(self):
        self.config(max_files=1)
        self.assertEqual(self.run_json("--dry-run")["ai"]["selected"], ["app/session.py"])

    def test_warnings_are_about_the_picked_files_only(self):
        self.write("app/huge.csv", "a,b\n" * 400_000)
        self.write("app/logo.bin", b"\0\1")
        self.write("app/login_data.csv", "login redirect\n" * 100_000)
        for args in ((), ("--dry-run",)):
            data = self.run_json(*args)
            self.assertIn("app/login_data.csv", data["ai"]["selected"])
            self.assertEqual(len([w for w in data["warnings"] if "1 large file" in w]), 1, data["warnings"])
            self.assertFalse([w for w in data["warnings"] if "binary" in w])

    def test_disabled(self):
        self.config(enabled=False)
        self.assertIn("disabled", self.run_json("--dry-run", code=1)["error"])

    def test_max_tokens_and_trim(self):
        self.assertTrue(self.run_json("--max-tokens", "1", code=1)["over_budget"])
        self.write("app/big.py", "login redirect\n" + "x = 1\n" * 500)
        data = self.run_json("--max-tokens", "100", "--trim")
        self.assertFalse(data["over_budget"])
        self.assertFalse(any(n.endswith("app/big.py") for n in self.names(data)))

    def test_only_searches_what_the_run_includes(self):
        data = self.run_json("--dry-run", "-e", "app/session.py")
        self.assertEqual(data["ai"]["selected"], ["app/login_page.py"])

    @unittest.skipUnless(HAS_GIT, "needs git")
    def test_git_changes(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "x")
        self.write("app/colors.py", "RED = 1  # login\n")
        self.assertEqual(self.run_json("--git-changes")["ai"]["selected"], ["app/colors.py"])

    def test_no_secret_reaches_anything_written(self):
        self.write(".contextzip/config.json", json.dumps({"always_include": [".env"]}))
        self.write(".env", f"LOGIN_REDIRECT_TOKEN={SECRET}\n")
        self.write("app/hard.py", f"login_redirect_password = '{SECRET}'\n")
        self.write(".gitignore", "ignored/\n")
        self.write("ignored/login_redirect.py", f"login redirect {SECRET}\n")
        data = self.run_json(prompt="login redirect token password")
        self.assertNotIn(".env", data["ai"]["selected"])  # its contents match, its name doesn't
        self.assertNotIn("ignored/login_redirect.py", data["ai"]["selected"])
        self.assertNotIn(SECRET, json.dumps(data))
        for path in (self.root / ".contextzip").rglob("*"):
            if path.is_file() and path.suffix != ".zip":
                self.assertNotIn(SECRET.encode(), path.read_bytes(), path)
        with zipfile.ZipFile(data["zip"]["path"]) as zf:
            self.assertNotIn(SECRET.encode(), zf.read("prompt.txt"))

    # ── Gemini ───────────────────────────────────────────────────────────────

    def test_a_key_still_means_gemini(self):
        for provider in (None, "gemini"):
            if provider:
                self.config(provider=provider)
            with mock.patch.object(gemini, "select_files", return_value=["app/colors.py"]) as asked:
                data = self.run_json(key="AIza-test")
            self.assertEqual((data["ai"]["method"], data["ai"]["selected"]), ("gemini", ["app/colors.py"]))
            self.assertNotIn("RED", repr(asked.call_args))  # paths and sizes, never contents

    def test_gemini_in_the_config_without_a_key_searches_locally(self):
        self.config(provider="gemini")
        self.assertEqual(self.run_json("--dry-run")["ai"]["method"], "local")

    def test_local_provider_never_uses_the_key(self):
        self.config(provider="local")
        with mock.patch.object(gemini, "select_files", side_effect=AssertionError("asked Gemini")):
            self.assertEqual(self.run_json("--dry-run", key="AIza-test")["ai"]["method"], "local")

    def test_unknown_provider(self):
        self.config(provider="acme")
        self.assertEqual(self.run_json("--dry-run", code=1)["error"], "Unsupported AI provider: acme")

    def test_rate_limit_falls_back_and_says_so(self):
        with mock.patch.object(gemini, "select_files", side_effect=gemini.GeminiRateLimitError("429")):
            data = self.run_json("--dry-run", key="AIza-test")
        self.assertEqual((data["ai"]["method"], data["ai"]["selected"][0]), ("local", "app/session.py"))
        self.assertIn("rate limited", data["warnings"][0])

    def test_other_gemini_errors_still_stop(self):
        with mock.patch.object(gemini, "select_files", side_effect=gemini.GeminiError("Network error: x")):
            data = self.run_json(key="AIza-test", code=1)
        self.assertEqual(data["error"], "Gemini error: Network error: x")
        self.assertIsNone(data["zip"])
        self.assertNotIn("ai", data)


class ImportTests(TempProject):
    def test_a_local_search_never_loads_the_http_client(self):
        self.write("a.py", "login\n")
        code = (
            "import sys\nfrom contextzip.cli import main\n"
            "try: main(['-p', 'login', '--dry-run', '--json'])\n"
            "except SystemExit as e: assert not e.code, e.code\n"
            "bad = [m for m in ('httpx', 'contextzip.ai.gemini', 'numpy') if m in sys.modules]\n"
            "assert not bad, bad\n"
        )
        env = {**os.environ, "APPDATA": str(self.tmp), "LOCALAPPDATA": str(self.tmp), "HOME": str(self.tmp), "XDG_CONFIG_HOME": str(self.tmp), "XDG_DATA_HOME": str(self.tmp), "PYTHONPATH": str(Path(cli.__file__).parents[1])}
        env.pop("GEMINI_API_KEY", None)
        proc = subprocess.run([sys.executable, "-c", code], cwd=self.root, env=env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main()
