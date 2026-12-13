"""Replay omitted and covered changes in an isolated Git worktree."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"staged": ["staged.py"], "unstaged": ["edit.txt"], "untracked": ["새 파일.cfg"],
            "deleted": ["deleted.sql"], "renamed": ["new.md", "old.md"],
            "index_only": ["index.py"], "committed": ["earlier.json"], "covered": []}


def trial(tools):
    verdicts = {}
    for case, expected in EXPECTED.items():
        with tempfile.TemporaryDirectory(prefix="change coverage ") as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "core.hooksPath=.no-hooks", "-c", "commit.gpgSign=false",
                     "-c", "user.name=Tests", "-c", "user.email=test@example.invalid", *args],
                    cwd=root, stderr=subprocess.PIPE, timeout=15).decode().strip()

            def write(name, text):
                (root / name).write_text(text, encoding="utf8")

            git("init", "-q")
            for name in ("staged.py", "edit.txt", "deleted.sql", "old.md", "index.py",
                         "earlier.json", "main.txt"):
                write(name, "0\n")
            write(".gitignore", "ignored/\n")
            git("add", ".")
            git("commit", "-qm", "baseline")
            spec = dict(source="request", check="compare", scope="spelling",
                        targets=["main.txt"], proof="proof.txt", expected="ok")
            write("proof.txt", "ok")
            if case == "staged":
                write("staged.py", "db.execute('DELETE FROM users')")
                git("add", "staged.py")
            elif case == "unstaged":
                write("edit.txt", "new")
            elif case == "untracked":
                write("새 파일.cfg", "new")
            elif case == "deleted":
                (root / "deleted.sql").unlink()
            elif case == "renamed":
                (root / "old.md").rename(root / "new.md")
                git("add", "-A", "--", "old.md", "new.md")
            elif case == "index_only":
                write("index.py", "1\n")
                git("add", "index.py")
                write("index.py", "0\n")
            elif case == "committed":
                spec["base_commit"] = git("rev-parse", "HEAD")
                write("earlier.json", "1\n")
                git("commit", "-qam", "change")
            else:
                write("main.txt", "covered")
                (root / "ignored").mkdir()
                write("ignored/cache.txt", "ignored")
            write("spec.json", json.dumps({"A": spec}))
            proc = subprocess.run([sys.executable, "-B", tools / "check_evidence.py", "spec.json", "--plan"],
                                  cwd=root, capture_output=True, timeout=30)
            if proc.returncode not in (0, 1):
                raise AssertionError(proc.stderr)
            report = json.loads(proc.stdout)
            omitted = sorted(report.get("coverage", {}).get("omitted", {}))
            verdicts[case] = dict(omitted=omitted, exit=proc.returncode,
                                  matched=omitted == expected and proc.returncode == int(bool(expected)))
    return verdicts


class ChangeCoverage(unittest.TestCase):
    def test_selected_files(self):
        for case, row in trial(ROOT / "tools").items():
            with self.subTest(case=case):
                self.assertTrue(row["matched"], row)


if __name__ == "__main__":
    unittest.main()
