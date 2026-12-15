"""End-to-end change checks with deliberately stale work and verification."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent
EXAMPLE = TOOLS.parent / "benchmarks/examples/revised-dispatch"


class IntentChangeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "case"
        shutil.copytree(EXAMPLE, self.root, ignore=shutil.ignore_patterns("*.kr.md", "__pycache__"))
        self.specs = self.read("spec.json")
        self.spec = self.specs["dispatch"]
        self.rule = self.spec["intent_change"]

    def read(self, name):
        return json.loads((self.root / name).read_text(encoding="utf8"))

    def write(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf8")

    def replace(self, name, old, new):
        p = self.root / name
        body = p.read_text(encoding="utf8")
        self.assertIn(old, body)
        p.write_text(body.replace(old, new), encoding="utf8")

    def invoke(self, tool, *args, code=0):
        self.write("spec.json", self.specs)
        p = subprocess.run([sys.executable, "-B", str(TOOLS / tool), "spec.json", *args], cwd=self.root,
                           capture_output=True, timeout=30)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        return p.stderr if code == 2 else json.loads(p.stdout)

    def capture(self, name="result.json", code=0, approve=True):
        args = ["--intent-oracle", "verify.py"] if approve else []
        return self.invoke("run_evidence.py", "dispatch", "--out", name, *args, "--", *self.spec["run"], code=code)

    def audit(self, pin, code=0, name="result.json"):
        return self.invoke("check_evidence.py", "--results", name, "--trusted", pin,
                           "--require-intent", "dispatch", code=code)

    def test_replay_both_changes_and_check_each_binding(self):
        plan = self.invoke("check_evidence.py", "--plan", "--require-intent", "dispatch")
        self.assertIn("per-field reversal", str(plan))
        result = self.capture()
        self.assertEqual(result["intent_change"]["additional_runs"], 5)
        runs = self.read("result.json")["dispatch"]["execution"]["intent_runs"]
        self.assertEqual([r["stdout"].strip() for r in runs],
                         ["9,13,12,11|0", "9,13,10,11|0", "9,13,10,11|0", "9,13,12|1", "9,13,12|1"])
        self.assertEqual(self.audit(result["sha256"])["verified_changes"], {"dispatch": ["capacity", "release_h"]})
        self.replace("latest.txt", "both", "neither")
        self.audit(result["sha256"], 1)
        self.assertIn(b"Latest request", self.invoke("check_evidence.py", "--plan", code=2))

    def test_clause_review_blocks_unrelated_quote_before_replay(self):
        # The earlier check only requires an excerpt somewhere in the turn.
        self.rule["changes"]["capacity"]["quote"] = "Release H in the ordinary queue"
        self.invoke("check_evidence.py", "--plan")
        items = {
            "1.1": dict(kind="goal", claim="Release both reserved units", fields=["capacity"], check="remaining usable units"),
            "1.2": dict(kind="goal", claim="Release H in the ordinary queue", fields=["release_h"], check="Load IDs"),
            "1.3": dict(kind="preserve", claim="Keep the relative priority", check="dispatch order"),
            "1.4": dict(kind="goal", claim="and skip oversized loads", check="Load IDs"),
        }
        self.spec["intent_review"] = dict(turns=["latest.txt"], items=items)
        self.assertIn(b"unrelated changed field", self.capture(code=2))
        self.rule["changes"]["capacity"]["quote"] = "Release both reserved units"
        pin = self.capture()["sha256"]
        self.audit(pin)
        del items["1.1"]["fields"]
        self.assertIn(b"unmapped change", self.audit(pin, code=2))

    def test_verifier_only_stale_and_work_only_stale(self):
        for i, (name, role) in enumerate((("verify.py", "oracle"), ("dispatch.py", "work"))):
            with self.subTest(name=name):
                self.replace(name, 'data["capacity"]', '8')
                file = f"bad{i}.json"
                result = self.capture(file, 1)
                self.assertIn(role + " current", result["reason"])
                self.audit(result["sha256"], 1, file)
                shutil.copyfile(EXAMPLE / name, self.root / name)

    def test_shared_hardcoded_latest_value_fails_reversal(self):
        for name in ("dispatch.py", "verify.py"):
            self.replace(name, 'data["capacity"]', "10")
        result = self.capture(code=1)
        self.assertIn("work reverting capacity", result["reason"])
        self.assertIn("oracle reverting capacity", result["reason"])
        self.assertNotIn("release_h", result["reason"])
        self.assertEqual(self.read("result.json")["dispatch"]["observed"], self.spec["expected"])

    def test_omitted_change_wrong_value_and_weak_witness(self):
        changes = self.rule["changes"]
        del changes["release_h"]
        self.assertIn(b"release_h", self.capture(code=2))
        changes["release_h"] = dict(quote="Release H", before=False, after=1, reverted="other")
        self.assertIn(b"before/after", self.capture(code=2))
        changes["release_h"]["after"] = True
        changes["capacity"]["quote"] = "invented"
        self.assertIn(b"excerpt", self.capture(code=2))
        changes["capacity"].update(quote="reserved units", reverted=self.spec["expected"])
        self.assertIn(b"distinguishing", self.capture(code=2))

    def test_explicit_opt_in_and_independent_code(self):
        self.assertIn(b"--intent-oracle", self.capture(approve=False, code=2))
        shutil.copyfile(self.root / "dispatch.py", self.root / "verify.py")
        self.assertIn(b"separate implementation", self.capture(code=2))
        del self.spec["intent_change"]
        self.assertIn(b"Missing required intent_change",
                      self.invoke("check_evidence.py", "--plan", "--require-intent", "dispatch", code=2))

    def test_forged_incomplete_or_cross_run_evidence(self):
        pin = self.capture()["sha256"]
        self.capture("other.json")
        other = self.read("other.json")["dispatch"]["execution"]["intent_runs"]
        saved = self.read("result.json")
        for change in ("missing", "copied", "id", "stdout", "field"):
            data = copy.deepcopy(saved)
            runs = data["dispatch"]["execution"]["intent_runs"]
            if change == "missing":
                runs.pop()
            elif change == "copied":
                runs[0] = other[0]
            elif change == "id":
                runs[1]["id"] = runs[2]["id"]
            elif change == "field":
                runs[1]["inputs"]["field"] = "release_h"
            else:
                runs[-1]["stdout"] = "0"
            self.write("altered.json", data)
            # Even an artificially re-pinned malformed record must fail the internal checks.
            fake = hashlib.sha256((self.root / "altered.json").read_bytes()).hexdigest()
            self.audit(fake, 1, "altered.json")
        self.audit(pin, 2, "altered.json")

    def test_dependent_gate_and_stale_input(self):
        self.specs["publish"] = dict(source="dispatch", check="display", expected="ok", targets=["view.py"],
                                     run=["view.py"], depends_on=["dispatch"])
        (self.root / "view.py").write_text('print("ok")', encoding="utf8")
        result = self.capture()
        args = ("--before", "publish", "--results", "result.json", "--trusted", result["sha256"])
        self.assertTrue(self.invoke("check_evidence.py", *args)["ready"])
        self.replace("verify.py", "Independent", "Revised")
        self.assertFalse(self.invoke("check_evidence.py", *args, code=1)["ready"])

    def test_add_remove_and_no_leak_between_scripts(self):
        self.write("previous.json", {"removed": 1})
        self.write("current.json", {"added": 2})
        self.spec["request"] = "Add added. Drop removed."
        (self.root / "latest.txt").write_text(self.spec["request"], encoding="utf8")
        self.rule["changes"] = dict(added=dict(quote="Add added", after=2, reverted="0"),
                                    removed=dict(quote="Drop removed", before=1, reverted="3"))
        self.spec["expected"] = "2"
        for name, hidden in (("dispatch.py", "verify.py"), ("verify.py", "dispatch.py")):
            code = ("import json, sys\nfrom pathlib import Path\n"
                    f"assert not Path({hidden!r}).exists() and not Path('previous.json').exists()\n"
                    "print(sum(json.loads(Path(sys.argv[1]).read_text()).values()))")
            (self.root / name).write_text(code, encoding="utf8")
        self.audit(self.capture()["sha256"])


if __name__ == "__main__":
    unittest.main()
