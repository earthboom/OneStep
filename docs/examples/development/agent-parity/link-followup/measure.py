"""Replay one real follow-up against its original public CLI tests and a fixed oracle."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
BASE = "99cd60cf8dc5c294ab3a3ce1727c52e80586c415"
FILES = (
    "link_project.py", "docs/linked-projects.md", "portable/test_link_project.py",
    "portable/build.py", "agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md",
    "knowledge/code/index.md", "knowledge/game/index.md", "records/code/index.md",
)


def prepare(folder):
    for name in FILES:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.check_output(["git", "show", BASE + ":" + name], cwd=REPO))


def new_checks(folder):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project = root / "team"
        project.mkdir()

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=project)

        def link(*args, env=None):
            return subprocess.run([sys.executable, "-B", str(folder / "link_project.py"), *args],
                                  cwd=project, env=env, capture_output=True)

        git("init", "-q")
        for filename in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            (project / filename).write_bytes(b"# Team\r\n")
        git("add", ".")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "team")
        marker = Path(git("rev-parse", "--absolute-git-dir").decode().strip()) / "onestep-local.json"
        first = link(str(project), "--local", "--check")
        absent = first.returncode != 0 and not marker.exists()
        installed = link(str(project), "--local").returncode == 0
        checked = link(str(project), "--local", "--check").returncode == 0
        data = marker.read_bytes() if marker.exists() else b""
        binding = json.loads(data)["checkout"] if data else ""
        clean = git("status", "--porcelain", "--untracked-files=all") == b""
        team = project / "AGENTS.md"
        team.write_bytes(b"# Team\r\nUncommitted edit\r\n")
        changes = git("status", "--porcelain", "--untracked-files=all")
        before = team.read_bytes()
        again = link(str(project), "--local")
        dirty = (again.returncode == 0 and before == team.read_bytes()
                 and changes == git("status", "--porcelain", "--untracked-files=all"))
        unchanged = bool(data) and marker.read_bytes() == data and b"0 files updated" in again.stdout
        profiles = {key: str(root / key) for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "GEMINI_CLI_HOME")}
        registration = link("--register", env=dict(os.environ, **profiles))
        entries = [Path(profiles["CODEX_HOME"]) / "AGENTS.md", Path(profiles["CLAUDE_CONFIG_DIR"]) / "CLAUDE.md",
                   Path(profiles["GEMINI_CLI_HOME"]) / ".gemini/GEMINI.md"]
        routed = registration.returncode == 0 and all(
            "--local" in p.read_text(encoding="utf-8-sig") and marker.name in p.read_text(encoding="utf-8-sig")
            for p in entries)
        return {"missing_check_is_read_only": absent and first.returncode == 1,
                "clean_link_and_valid_binding": installed and checked and clean and Path(binding) == folder,
                "preserve_uncommitted_team_edit": dirty, "idempotent_private_binding": unchanged,
                "personal_discovery_in_three_registered_entries": routed}


def grade(folder):
    sys.path.insert(0, str(folder / "portable"))
    import unittest
    suite = unittest.defaultTestLoader.loadTestsFromName("test_link_project.LinkedProjectTests")
    old = {}
    for test in suite:
        result = unittest.TestResult()
        test.run(result)
        old[test.id().split(".")[-1]] = result.wasSuccessful() and not result.skipped
        if result.errors or result.failures:
            print((result.errors + result.failures)[0][1], file=sys.stderr)
    assert len(old) == 4
    return {"preservation": old, "followup": new_checks(folder)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("condition", choices=("baseline", "candidate"))
    parser.add_argument("--patch", type=Path, default=HERE / "candidate.patch")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        prepare(folder)
        digest = None
        if args.condition == "candidate":
            patch = args.patch.resolve()
            subprocess.run(["git", "apply", "--whitespace=error", str(patch)], cwd=folder, check=True)
            digest = hashlib.sha256(patch.read_bytes()).hexdigest()
        start = time.perf_counter()
        result = grade(folder)
        end = time.perf_counter()
        print(json.dumps(dict(condition=args.condition, revision=BASE, patch_sha256=digest,
                              checks_seconds=round(end-start, 3), finish_counter=end, **result), indent=2))
        expected_new = args.condition == "candidate"
        sys.exit(int(not all(result["preservation"].values()) or
                     any(passed != expected_new for passed in result["followup"].values())))
