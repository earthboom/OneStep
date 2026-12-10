from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from read_sections import matching_lines


class ReadSectionsTests(unittest.TestCase):
    def test_selects_original_lines_and_nested_sections(self):
        lines = ["# Guide", "Intro", "## Approval", "Rule", "### Exceptions",
                 "Legitimate exception", "## Pricing", "Prices", "## Recovery", "Retry"]
        selected = matching_lines(lines, re.compile("approval|exceptions|recovery", re.I))
        self.assertEqual(selected, [(3, "## Approval"), (4, "Rule"), (5, "### Exceptions"),
                                    (6, "Legitimate exception"), (9, "## Recovery"), (10, "Retry")])

    def test_ignores_fenced_headings(self):
        lines = ["# Guide", "~~~md", "## Approval", "fake example", "~~~",
                 "## Recovery ###", "actual original"]
        self.assertEqual(matching_lines(lines, re.compile(r"^Recovery$")),
                         [(6, "## Recovery ###"), (7, "actual original")])
        self.assertEqual(matching_lines(lines, re.compile("Approval")), [])

    def test_document_title_matches_only_the_intro_before_subsections(self):
        lines = ["# Operations guide", "Intro", "## Approval", "Rule", "## Pricing", "Prices"]
        self.assertEqual(matching_lines(lines, re.compile("operations|approval", re.I)),
                         [(1, "# Operations guide"), (2, "Intro"), (3, "## Approval"), (4, "Rule")])

    def test_top_level_chapters_keep_their_nested_sections(self):
        lines = ["# Setup", "Intro", "## Approval", "Rule", "# Recovery", "Retry"]
        self.assertEqual(matching_lines(lines, re.compile("Setup")),
                         [(1, "# Setup"), (2, "Intro"), (3, "## Approval"), (4, "Rule")])

    def test_cli_keeps_the_document_path_and_reports_output_over_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "rules.md").write_text("# Guide\n\n## Recovery\nRetry once.\n", encoding="utf-8")
            command = [sys.executable, "-I", "-B", str(SCRIPTS / "read_sections.py"),
                       "--project", directory, "--section", "rules.md", "Recovery"]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=True)
            self.assertIn("rules.md\n3: ## Recovery\n4: Retry once.", result.stdout)
            capped = subprocess.run([*command, "--max-chars", "10"],
                                    capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(capped.returncode, 2)
            self.assertEqual(capped.stdout, "")
            self.assertIn("rules.md:3-4", capped.stderr)

    def test_cli_rejects_human_only_translation_before_reading(self):
        with tempfile.TemporaryDirectory() as directory:
            command = [sys.executable, "-I", "-B", str(SCRIPTS / "read_sections.py"),
                       "--project", directory, "--section", "정책😀.kr.md", "policy"]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("translation", result.stderr)
            self.assertIn("정책😀.kr.md", result.stderr)

    def run_cli(self, directory, *arguments):
        # Capture bytes so the caller cannot repair the child's output encoding.
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(SCRIPTS / "read_sections.py"),
             "--project", str(directory), *arguments], capture_output=True)
        stdout = result.stdout.decode("utf-8").replace("\r\n", "\n")
        stderr = result.stderr.decode("utf-8").replace("\r\n", "\n")
        return result.returncode, stdout, stderr

    def test_cli_emits_utf8_paths_and_sections_with_character_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            name = "안내😀.md"
            (Path(directory) / name).write_text(
                "# 안내\n서문\n## 복구\n다시 시도 — 😀 café\n### 예외\n예외 €\n## 기타\n제외\n",
                encoding="utf-8")
            expected = f"{name}\n3: ## 복구\n4: 다시 시도 — 😀 café\n5: ### 예외\n6: 예외 €\n"
            arguments = ("--section", name, "^복구$")
            self.assertEqual(self.run_cli(directory, *arguments), (0, expected, ""))
            self.assertEqual(
                self.run_cli(directory, *arguments, "--max-chars", str(len(expected))),
                (0, expected, ""))
            code, stdout, stderr = self.run_cli(
                directory, *arguments, "--max-chars", str(len(expected) - 1))
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn(f"({len(expected)}/{len(expected) - 1})", stderr)
            self.assertIn(f"{name}:3-6", stderr)
            self.assertNotIn("Traceback", stderr)

    def test_cli_emits_utf8_missed_selector_diagnostics(self):
        with tempfile.TemporaryDirectory() as directory:
            name = "규칙.md"
            (Path(directory) / name).write_text("## 복구\n재시도 😀\n", encoding="utf-8")
            for include_match in (False, True):
                with self.subTest(include_match=include_match):
                    arguments = ["--section", name, "없는항목😀"]
                    if include_match:
                        arguments.extend(["--section", name, "복구"])
                    code, stdout, stderr = self.run_cli(directory, *arguments)
                    self.assertEqual(code, 1)
                    self.assertEqual(stdout, f"{name}\n1: ## 복구\n2: 재시도 😀\n" if include_match else "")
                    self.assertEqual(stderr, f"{name}: no matching Markdown heading for '없는항목😀'\n")

    def test_cli_emits_utf8_file_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            code, stdout, stderr = self.run_cli(directory, "--section", "없는파일😀.md", ".*")
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("없는파일😀.md", stderr)
            self.assertIn("error:", stderr)
            self.assertNotIn("Traceback", stderr)

    def test_cli_emits_utf8_argument_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            code, stdout, stderr = self.run_cli(
                directory, "--section", "rules.md", ".*", "--없는옵션😀")
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("unrecognized arguments: --없는옵션😀", stderr)
            self.assertNotIn("Traceback", stderr)


if __name__ == "__main__":
    unittest.main()
