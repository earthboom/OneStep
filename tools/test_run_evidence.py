"""Exercise the separate execution and read-only audit entry points."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent


class ExecutionEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("app.py", "def display(n): return '$%.2f' % (int(n)/100)")
        self.write("probe.py", "import sys, app\nprint(app.display(sys.argv[1]))")
        self.spec = dict(source="contract", check="amount", expected="$12.00",
                         targets=["app.py", "probe.py"], run=["probe.py", "1200"])
        self.specs = {"A": self.spec}
        self.save()

    def write(self, name, value):
        (self.root / name).write_text(value, encoding="utf-8")

    def save(self):
        self.write("spec.json", json.dumps(self.specs))

    def invoke(self, tool, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(TOOLS / tool), "spec.json", *args],
                              cwd=self.root, capture_output=True, timeout=20)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def capture(self, name="run.json", key="A", prior=(), code=0):
        item = self.invoke("run_evidence.py", key, "--out", name, *prior, "--",
                           *self.specs[key]["run"], code=code)
        if code == 2:
            return item
        self.assertEqual(item["status"], "FAIL" if code else "PASS")
        return ("--results", name, "--trusted", item["sha256"])

    def audit(self, *args, code=0):
        return self.invoke("check_evidence.py", *args, code=code)

    def test_cannot_refresh_an_old_pass_or_forge_a_snapshot(self):
        pin = self.capture()
        self.assertTrue(self.audit(*pin)["complete"])
        self.audit("--results", "run.json", code=1)
        self.write("app.py", "def display(n): return '$1200.00'")
        self.assertIn("stale", self.audit(*pin, code=1)["issues"]["A"])
        self.audit("--snapshot", code=2)
        rejected = self.capture("wrong.json", code=1)
        self.audit(*rejected, code=1)

    def test_tamper_replay_and_exclusive_output(self):
        pin = self.capture()
        self.capture(code=2)
        second = self.capture("second.json")
        self.assertNotEqual(pin[-1], second[-1])
        self.audit(*pin[:-1], second[-1], code=2)
        self.write("run.json", (self.root / "run.json").read_text().replace("$12.00", "$1.00"))
        self.audit(*pin, code=2)

    def test_explicit_command_required_and_legacy_audit_never_executes(self):
        self.write("probe.py", "raise Exception('not requested')")
        for command in [[], ["--", "app.py"], ["--", "probe.py", "999"]]:
            self.invoke("run_evidence.py", "A", "--out", "out.json", *command, code=2)
        self.assertFalse((self.root / "out.json").exists())
        self.write("old.json", '{"A":{"status":"PASS","snapshot":"old","observed":"$12.00"}}')
        self.audit("--results", "old.json", code=1)

    def test_replay_in_another_workspace_fails(self):
        import shutil
        pin = self.capture()
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(self.root, tmp, dirs_exist_ok=True)
            self.root = Path(tmp)
            self.audit(*pin, code=1)

    def test_prerequisite_reexecution_invalidates_prior_consumer(self):
        self.specs["I"] = dict(self.spec, depends_on=["A"])
        self.save()
        self.capture(key="I", code=2)
        one = self.capture()
        self.audit(*one, "--before", "I")
        two = self.capture("second.json", "I", one)
        self.audit(*two)
        three = self.capture("third.json", "A", two)
        self.assertEqual(self.audit(*three, code=1)["recheck_order"], ["I"])
        self.audit(*self.capture("last.json", "I", three))
        self.write("app.py", "def display(n): return 'wrong'")
        self.capture("blocked.json", "I", two, code=2)

    def test_unlisted_old_build_and_nonzero_exit_never_pass(self):
        self.write("old.py", "value = '$12.00'")
        for i, script in enumerate(["import old\nprint(old.value)",
                                    "print('$12.00')\nraise SystemExit(1)"]):
            self.write("probe.py", script)
            pin = self.capture(f"fail{i}.json", code=1)
            self.audit(*pin, code=1)

    def test_changes_during_execution_prevent_capture(self):
        self.write("probe.py", "open('app.py','w').close()\nprint('$12.00')")
        self.capture(code=2)
        self.assertFalse((self.root / "run.json").exists())
        self.assertTrue((self.root / "app.py").stat().st_size)
        source = str(self.root / "app.py")
        self.write("probe.py", f"open({source!r},'w').close()\nprint('$12.00')")
        self.capture(code=2)
        self.assertFalse((self.root / "run.json").exists())

    def test_control_and_changed_arguments(self):
        self.spec["control"] = dict(case="1250 cents", expected="$12.50")
        self.write("probe.py", "import app, sys, json\nprint(json.dumps(dict("
                   "primary=app.display(sys.argv[1]), control=app.display('1250'))))")
        self.save()
        pin = self.capture()
        self.audit(*pin, "--require-control")
        self.spec["run"][1] = "1201"
        self.save()
        self.audit(*pin, code=1)
        self.capture("wrong.json", code=1)

    def test_unsafe_or_untracked_entry_is_rejected(self):
        self.write("app.pyc", "cached")
        self.spec["targets"].append("app.pyc")
        self.save()
        self.capture(code=2)
        self.spec["targets"].pop()
        for path in ("../probe.py", "note.kr.md", "-c", "missing.py"):
            self.spec["run"] = [path]
            self.save()
            self.capture(code=2)
        self.spec.update(run=["../probe.py"], targets=["../probe.py"])
        self.save()
        self.capture(code=2)

    def test_missing_or_changed_proof_blocks_even_with_matching_amount(self):
        pin = self.capture()
        self.audit("--results", "run.json", "--trusted", "0" * 64, code=2)
        self.audit("--snapshot", "--trusted", pin[-1], code=2)
        self.spec["revision"] = "new runtime"
        self.save()
        self.audit(*pin, code=1)

    def test_prerequisite_failure_prevents_launch_and_preserves_independent_run(self):
        self.specs["I"] = dict(self.spec, depends_on=["A"])
        self.specs["U"] = dict(self.spec)
        self.spec["expected"] = "different"
        self.save()
        failed = self.capture(code=1)
        self.capture("blocked.json", "I", failed, code=2)
        self.assertFalse((self.root / "blocked.json").exists())
        ok = self.capture("other.json", "U", failed)
        self.assertEqual(self.audit(*ok, code=1)["unaffected"], ["U"])
