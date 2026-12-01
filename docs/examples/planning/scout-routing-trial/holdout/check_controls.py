"""Check a passing submission at the command line and after controlled faults."""

import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from score import score


PROJECT = Path(__file__).resolve().parents[5]


def cli_check(task, source, root):
    inbox = root / "feedback"
    inbox.mkdir()
    script = root / "tools" / source.name
    script.parent.mkdir()
    shutil.copyfile(source, script)

    def invoke(*args):
        return subprocess.run([sys.executable, str(script), *args], cwd=root,
                              env={**os.environ, "PATH": ""}, capture_output=True, text=True)

    if task == "help":
        r = invoke("--onestep-help")
        original = PROJECT / "tools/codex_cli.py"
        doc = ast.get_docstring(ast.parse(original.read_text(encoding="utf-8-sig")), clean=False)
        return r.returncode == 0 and r.stdout == doc.strip() + "\n" and not r.stderr

    a, b = "2026-01-11-a.md", "2026-01-12-b.md"
    left, right = inbox / a, inbox / b
    left.touch()
    right.write_text("fixture", encoding="utf8")
    right.with_suffix(".kr.md").write_text("fixture", encoding="utf8")
    r = invoke(b, a, b)
    if r.returncode != 1:
        return False
    complete = {"pair_present": True, "files": {str(right): "present", str(right.with_suffix(".kr.md")): "present"}}
    partial = {"pair_present": False, "files": {str(left): "empty", str(left.with_suffix(".kr.md")): "missing"}}
    return json.loads(r.stdout) == [complete, partial, complete]


def controls(task, source):
    baseline = score(task, source)
    if not all(baseline.values()):
        raise ValueError("Mutation controls require a passing unmodified submission")
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        cli = cli_check(task, source, root)
        if task == "help":
            suffix = """
original_main = main
def main(argv=None):
    if argv is not None and '--onestep-help' in argv:
        print(__doc__.strip())
        return 0
    return original_main(argv)
"""
            expected_failures = {"mixed", "repeated"}
        else:
            suffix = """
original_state = file_state
def file_state(path):
    if path.name.endswith('.kr.md'):
        path = path.with_name(path.name[:-6] + '.md')
    return original_state(path)
"""
            expected_failures = {"single", "partial_pair_order_duplicates", "directory_pair"}
        mutant = root / source.name
        mutant.write_text(source.read_text(encoding="utf-8-sig") + suffix, encoding="utf8")
        faults = {name for name, passed in score(task, mutant).items() if not passed}
        return {"public_cli": cli, "mutation_rejected": expected_failures <= faults,
                "failed_checks_after_mutation": sorted(faults)}


if __name__ == "__main__":
    print(json.dumps(controls(sys.argv[1], Path(sys.argv[2])), indent=2))
