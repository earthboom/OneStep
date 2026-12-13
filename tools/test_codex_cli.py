"""Protect standalone launch, environment isolation and argument forwarding."""

import json
import os
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
import venv
from unittest.mock import patch

import codex_cli
import check_search_runtime


class StandaloneCliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.prefix = Path(temp.name) / "npm prefix"
        self.package = self.prefix / "node_modules/@openai/codex"
        (self.package / "bin").mkdir(parents=True)
        (self.package / "package.json").write_text(
            json.dumps({"name": "@openai/codex"}), encoding="utf-8")
        (self.package / "bin/codex.js").touch()
        self.shim = self.prefix / "codex.cmd"
        self.shim.touch()

    def lookup(self, name):
        return str(self.shim) if name == "codex" else "C:/Program Files/nodejs/node.exe"

    def test_resolves_npm_entry_without_shell_or_app_binary(self):
        with patch("codex_cli.shutil.which", side_effect=self.lookup):
            self.assertEqual(codex_cli.command(), [
                "C:/Program Files/nodejs/node.exe", str(self.package / "bin/codex.js")])

    def test_only_child_runtime_selector_is_removed(self):
        original = {"CODEX_WINDOWS_REGISTERED_CORE": "1", "CODEX_PERMISSION_PROFILE": "managed",
                    "CODEX_WINDOWS_SANDBOX_PACKAGE_FAMILY": "app", "PATH": "same"}
        child = codex_cli.child_environment(original, windows=True)
        self.assertNotIn("CODEX_WINDOWS_REGISTERED_CORE", child)
        self.assertEqual(original["CODEX_WINDOWS_REGISTERED_CORE"], "1")
        self.assertEqual(child, {key: value for key, value in original.items()
                                 if key != "CODEX_WINDOWS_REGISTERED_CORE"})

    def test_windows_variable_names_are_case_insensitive(self):
        self.assertEqual(codex_cli.child_environment(
            {"Codex_Windows_Registered_Core": "1", "keep": "yes"}, windows=True), {"keep": "yes"})

    def test_non_windows_environment_is_unchanged(self):
        original = {"CODEX_WINDOWS_REGISTERED_CORE": "1"}
        self.assertEqual(codex_cli.child_environment(original, windows=False), original)

    def test_prepared_python_precedes_aliases_and_preserves_policy(self):
        original = {"Path": "C:/old tools;C:/Windows", "CODEX_PERMISSION_PROFILE": "managed",
                    "CODEX_WINDOWS_REGISTERED_CORE": "1"}
        child = codex_cli.child_environment(original, windows=True, python_dir="C:/project/runtime/Scripts")
        self.assertEqual(child, {"PATH": "C:/project/runtime/Scripts;C:/old tools;C:/Windows",
                                 "CODEX_PERMISSION_PROFILE": "managed"})
        self.assertEqual(original["Path"], "C:/old tools;C:/Windows")

    def test_windows_prepared_runtime_ignores_parent_python_home_only_for_child(self):
        parent = {"PythonHome": "parent launcher", "PATH": "other", "PYTHONUTF8": "1",
                  "CODEX_PERMISSION_PROFILE": "read-only"}
        child = codex_cli.child_environment(parent, windows=True, python_dir="prepared")
        self.assertNotIn("PythonHome", child)
        self.assertEqual(parent["PythonHome"], "parent launcher")
        self.assertEqual(child["PYTHONUTF8"], "1")
        self.assertEqual(child["CODEX_PERMISSION_PROFILE"], "read-only")
        self.assertEqual(codex_cli.child_environment(parent, windows=True), parent)
        self.assertIn("PythonHome", codex_cli.child_environment(parent, windows=False, python_dir="bin"))

    def test_windows_runtime_override_is_explicit_and_does_not_hide_a_broken_setup(self):
        root = self.prefix
        generic = root / "python"
        windows = root / "python-win"
        generic.mkdir()
        self.assertEqual(codex_cli.runtime_path(root, windows=True), generic)
        windows.mkdir()
        self.assertEqual(codex_cli.runtime_path(root, windows=False), generic)
        self.assertEqual(codex_cli.runtime_path(root, windows=True), windows)
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            codex_cli.python_directory(codex_cli.runtime_path(root, windows=True))

    def test_incomplete_runtime_is_not_silently_used(self):
        runtime = self.prefix / "runtime"
        runtime.mkdir()
        with self.assertRaisesRegex(RuntimeError, "runtime"):
            codex_cli.python_directory(runtime)

    def test_read_only_probe_needs_both_stores_and_the_selected_executable(self):
        exe = self.prefix / "Scripts/python.exe"
        pages = [dict(store=store, ok=True, retrieval_ok=True, query=query, results=[dict(id=ident)])
                 for query in ("agent instructions audit", "도구 호출 전 브리프")
                 for store, ident in (("knowledge", "K-CODE-AGENT-INSTRUCTION-AUDIT"),
                                      ("records", "R-CODE-AGENT-BRIEF-ORDER"))]

        def output():
            return json.dumps(str(exe)) + "\n" + json.dumps(dict(ok=True, queries=pages, index=dict(entries=2)))

        self.assertEqual(check_search_runtime.verify(output(), exe)["pages"], 4)
        with self.assertRaisesRegex(ValueError, "prepared Python"):
            check_search_runtime.verify(output(), self.prefix / "other.exe")
        pages[-1]["results"] = []
        with self.assertRaisesRegex(ValueError, "Missing expected"):
            check_search_runtime.verify(output(), exe)
        pages.pop()
        with self.assertRaisesRegex(ValueError, "complete pairs"):
            check_search_runtime.verify(output(), exe)

    def test_absent_runtime_keeps_general_cli_available(self):
        self.assertIsNone(codex_cli.python_directory(self.prefix / "absent"))

    def test_runtime_missing_pyyaml_is_rejected_before_cli_launch(self):
        runtime = self.prefix / "empty runtime"
        venv.create(runtime, with_pip=False)
        with self.assertRaisesRegex(RuntimeError, "cannot load PyYAML"):
            codex_cli.python_directory(runtime)

    def test_missing_or_non_npm_install_fails_without_fallback(self):
        with patch("codex_cli.shutil.which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "npm"):
                codex_cli.command()
        (self.package / "package.json").write_text('{"name":"unrelated"}', encoding="utf-8")
        with patch("codex_cli.shutil.which", side_effect=self.lookup):
            with self.assertRaisesRegex(RuntimeError, "@openai/codex"):
                codex_cli.command()

    def test_missing_node_or_entry_is_an_error(self):
        with patch("codex_cli.shutil.which", side_effect=lambda name: str(self.shim) if name == "codex" else None):
            with self.assertRaisesRegex(RuntimeError, "Node"):
                codex_cli.command()
        (self.package / "bin/codex.js").unlink()
        with patch("codex_cli.shutil.which", side_effect=self.lookup):
            with self.assertRaisesRegex(RuntimeError, "codex.js"):
                codex_cli.command()

    def test_arguments_streams_policy_and_exit_code_are_preserved(self):
        args = ["exec", "--sandbox", "read-only", "-C", "C:/project with spaces", "한글 `literal` $()"]
        # A real local subprocess stands in for the external npm CLI. Observe
        # the receiving process, including literal shell syntax and Unicode.
        (self.package / "bin/codex.js").write_text(
            "import json, os, sys\n"
            "print(json.dumps({'args': sys.argv[1:], 'input': sys.stdin.read(), "
            "'cwd': os.getcwd(), 'policy': os.environ['CODEX_PERMISSION_PROFILE'], "
            "'core': os.environ.get('CODEX_WINDOWS_REGISTERED_CORE')}))\n"
            "print('child stderr', file=sys.stderr)\n"
            "sys.exit(23)\n", encoding="utf-8")
        driver = self.prefix / "driver.py"
        driver.write_text(
            "import sys\nsys.path.insert(0, {!r})\nimport codex_cli\n".format(str(Path(__file__).parent))
            + "codex_cli.shutil.which = lambda name: {!r} if name == 'codex' else sys.executable\n".format(str(self.shim))
            + "sys.exit(codex_cli.main())\n", encoding="utf-8")
        env = dict(os.environ, CODEX_WINDOWS_REGISTERED_CORE="1", CODEX_PERMISSION_PROFILE="managed", PYTHONIOENCODING="utf-8")
        result = subprocess.run([sys.executable, str(driver)] + args, cwd=self.prefix,
                                input="일반적인 요청", capture_output=True, text=True, encoding="utf-8", env=env)
        self.assertEqual(result.returncode, 23, result.stderr)
        received = json.loads(result.stdout)
        self.assertEqual(received, {"args": args, "input": "일반적인 요청", "cwd": str(self.prefix),
                                    "policy": "managed", "core": None if os.name == "nt" else "1"})
        self.assertEqual(result.stderr.strip(), "child stderr")
        self.assertEqual(env["CODEX_WINDOWS_REGISTERED_CORE"], "1")


if __name__ == "__main__":
    unittest.main()
