"""Check automatic selection through the same public commands used at handoff."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent
CONTROL = dict(case="different input", expected="other")


class VerificationLevels(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.specs = {}
        self.add("A", scope="spelling")

    def write(self, path, value):
        (self.root / path).write_text(value, encoding="utf8")

    def add(self, key, **options):
        self.specs[key] = dict(source="request", check="compare", targets=[key],
                               proof=key + ".txt", expected="ok", **options)
        self.write(key, "original")
        self.write(key + ".txt", "ok")

    def call(self, *args, code=0, script="check_evidence.py"):
        self.write("spec.json", json.dumps(self.specs))
        p = subprocess.run([sys.executable, "-B", TOOLS / script, "spec.json", *args],
                           cwd=self.root, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        return p.stderr if code == 2 else json.loads(p.stdout)

    def passed(self):
        return {key: dict(status="PASS", snapshot=value, observed="ok")
                for key, value in self.call("--snapshot").items()}

    def audit(self, results, *args, code=0):
        self.write("rows", json.dumps(results))
        return self.call("--results", "rows", *args, code=code)

    def test_explicit_mechanical_only_and_preservation(self):
        self.add("B")
        self.add("C", scope="formatting", when="present")
        self.add("D", scope="integration")
        self.add("E", scope="formatting")
        self.specs["E"]["targets"].append("A")
        out = self.call("--plan")
        self.assertNotIn("complete", out)
        self.assertEqual([r["level"] for r in out["plan"].values()],
                         ["direct", "focused", "focused", "expanded", "focused"])
        self.assertIn("applicability", out["plan"]["C"]["checks"])
        self.assertEqual(self.audit(self.passed())["level"], "expanded")

    def test_risky_small_change_requires_real_contrast(self):
        self.assertEqual(self.audit(self.passed())["level"], "direct")
        spec = self.specs["A"]
        spec["risks"] = ["release"]
        out = self.call("--plan", code=1)
        self.assertEqual(out["level"], "expanded")
        self.assertIn("A", out["gaps"])
        self.assertIn("control", self.audit(self.passed(), code=1)["issues"]["A"])
        spec["control"] = CONTROL
        self.write("A.txt", json.dumps(dict(primary="ok", control="other")))
        self.assertTrue(self.audit(self.passed())["complete"])
        self.write("A.txt", json.dumps(dict(primary="ok", control="ok")))
        self.assertFalse(self.audit(self.passed(), code=1)["complete"])

    def test_controlled_prerequisite_and_stricter_override(self):
        self.specs["A"].update(control=CONTROL, when="applicable")
        self.write("A.txt", json.dumps(dict(primary="ok", control="other")))
        self.add("B", scope="cross-system", mode="review", depends_on=["A"], risk_check="A")
        rows = self.passed()
        rows["B"]["reason"] = "observed matches the agreed decision"
        self.assertTrue(self.audit(rows)["complete"])
        self.assertIn("B", self.audit(rows, "--require-control", code=1)["issues"])
        rows["A"].update(status="N/A", reason="disabled", observed=(self.root / "A.txt").read_text())
        self.assertIn("B", self.audit(rows, code=1)["issues"])
        self.assertFalse(self.audit(rows, "--before", "B", code=1)["ready"])

    def test_missing_control_blocks_ancestor_not_unrelated_check(self):
        self.specs["A"]["scope"] = "cross-system"
        self.add("B", depends_on=["A"])
        self.add("C")
        rows = self.passed()
        self.assertTrue(self.audit(rows, "--before", "C")["ready"])
        self.assertIn("control", self.audit(rows, "--before", "B", code=1)["issues"]["A"])

    def test_reselect_after_stale_failure_and_correction(self):
        self.add("B", depends_on=["A"])
        self.add("C")
        rows = self.passed()
        self.write("A", "changed")
        out = self.audit(rows, "--plan", code=1)
        self.assertEqual(out["plan"]["A"]["level"], "expanded")
        self.assertEqual(out["plan"]["B"]["action"], "wait")
        self.assertEqual(out["plan"]["C"]["action"], "reuse")
        self.assertEqual(out["plan"]["C"]["level"], "focused")
        self.assertEqual(out["recheck_order"], ["A", "B"])
        rows["A"].update(status="FAIL", reason="wrong result", cause="implementation")
        self.assertEqual(self.audit(rows, "--plan", code=1)["plan"]["A"]["action"], "correct")
        self.assertEqual(self.audit(self.passed(), "--plan")["plan"]["A"]["level"], "direct")

    def test_unattempted_and_reopened(self):
        self.add("B", depends_on=["A"])
        self.assertEqual(self.audit({}, "--plan", code=1)["plan"]["A"]["level"], "direct")
        rows = self.passed()
        rows["B"].update(status="FAIL", reason="wrong contract", cause="requirements", origin="A")
        out = self.audit(rows, "--plan", code=1)
        self.assertEqual(out["plan"]["A"]["level"], "expanded")
        self.assertEqual(out["recovery"]["A"]["return_to"], 2)

    def test_preflight_and_runner_refuse_missing_control_before_execution(self):
        self.write("probe.py", "open('ran', 'w').close()\nprint('ok')")
        spec = self.specs["A"]
        del spec["proof"]
        spec.update(run=["probe.py"], targets=["probe.py"])
        self.assertEqual(self.call("--plan")["level"], "focused")
        spec["risks"] = ["unknown impact"]
        self.call("--plan", code=1)
        error = self.call("A", "--out", "out", "--", "probe.py", code=2, script="run_evidence.py")
        self.assertIn("control", error)
        self.assertFalse((self.root / "ran").exists())
        self.assertFalse((self.root / "out").exists())
        spec["control"] = CONTROL
        self.write("probe.py", """print('{"primary":"ok","control":"other"}')""")
        record = self.call("A", "--out", "out", "--", "probe.py", script="run_evidence.py")
        verified = self.call("--results", "out", "--trusted", record["sha256"], "--plan")
        self.assertEqual(verified["plan"]["A"]["action"], "reuse")
        self.assertEqual(verified["level"], "expanded")

    def test_structural_complexity(self):
        spec = self.specs["A"]
        del spec["proof"]
        spec.update(run=["app.exe"], build=["cl.exe", "app.cpp"], targets=["app.cpp"])
        self.assertEqual(self.call("--plan")["level"], "expanded")
        spec["targets"].extend(["lib.cpp", "worker.cpp", "oracle.py", "queue.json",
                                "handler.py", "effects.json"])
        spec.update(modules={"lib.dll": dict(sources=["lib.cpp"], functions=["apply"])},
                    children={"worker.exe": dict(sources=["worker.cpp"], entry="start")},
                    tasks=dict(oracle="oracle.py", receiver="queue.json",
                               processing=dict(handler="handler.py", contract="effects.json")))
        row = self.call("--plan")["plan"]["A"]
        self.assertCountEqual(row["reasons"], ["build", "children", "modules", "tasks"])
        for check in ("module calls", "process tree", "task oracle",
                      "writer and delivery", "committed state"):
            self.assertIn(check, row["checks"])
        spec["risks"] = ["irreversible writes"]
        prior = json.dumps({"A": {"status": "BLOCKED"}})
        self.write("prior", prior)
        error = self.call("A", "--results", "prior", "--trusted", hashlib.sha256(prior.encode()).hexdigest(),
                          "--out", "out", "--handler", "handler.py", code=2, script="recover_evidence.py")
        self.assertIn("Missing risk control", error)
        self.assertFalse((self.root / "out").exists())

    def test_inferred_risk_gate_and_reuse(self):
        self.add("B", depends_on=["A"])
        self.add("C")
        old = self.passed()
        self.assertTrue(self.audit(old)["complete"])
        self.specs["A"].update(request="Do not forget to deploy to production", risks=[])
        self.assertIn("stale", self.audit(old, code=1)["issues"]["A"])
        rows = self.passed()
        out = self.audit(rows, "--plan", code=1)
        self.assertEqual(out["plan"]["A"]["signals"], [dict(category="release", field="request")])
        self.assertIn("Missing risk control", out["issues"]["A"])
        self.assertEqual(out["plan"]["B"]["action"], "wait")
        self.assertEqual(out["plan"]["C"]["action"], "reuse")
        self.assertFalse(self.audit(rows, "--before", "B", code=1)["ready"])
        self.specs["A"]["control"] = CONTROL
        self.write("A.txt", json.dumps(dict(primary="ok", control="other")))
        self.assertTrue(self.audit(self.passed())["complete"])
        self.write("A.txt", json.dumps(dict(primary="ok", control="ok")))
        self.assertIn("A", self.audit(self.passed(), code=1)["issues"])

    def test_mixed_intent_and_explicit_precedence(self):
        spec = self.specs["A"]
        for request in ("Do not delete customer records or grant admin access",
                        "Update permissions.py documentation", "Publish to npm in dry run mode",
                        "운영 DB 초기화 금지", "운영 서버에 배포하지 마세요"):
            spec["request"] = request
            self.assertEqual(self.call("--plan")["level"], "direct", request)
        spec["risks"] = ["independent risk"]
        self.assertIn("A", self.call("--plan", code=1)["gaps"])
        spec.update(risks=[], check="Send the newsletter to all users",
                    request="운영 서버에 배포하지 말고 관리자 권한 부여", plan="Delete all users")
        signals = self.call("--plan", code=1)["plan"]["A"]["signals"]
        self.assertEqual(signals, [dict(category="access", field="request"),
                                   dict(category="external", field="check"),
                                   dict(category="data", field="plan")])

    def test_detected_risk_respects_controlled_ancestor(self):
        self.specs["A"]["control"] = CONTROL
        self.write("A.txt", json.dumps(dict(primary="ok", control="other")))
        self.add("B", request="Update customer permissions", depends_on=["A"], risk_check="A")
        self.assertEqual(self.call("--plan")["plan"]["B"]["signals"][0]["category"], "access")
        rows = self.passed()
        self.assertTrue(self.audit(rows)["complete"])
        self.assertIn("B", self.audit(rows, "--require-control", code=1)["issues"])
        self.write("A", "changed")
        self.assertIn("B", self.audit(rows, code=1)["issues"])

    def test_inferred_run_and_recovery_block_before_writes(self):
        self.write("deploy.py", "open('ran', 'w').close()\nprint('ok')")
        spec = self.specs["A"]
        del spec["proof"]
        args = ["deploy.py", "--env=production", "--description=private-example"]
        spec.update(run=args, targets=["deploy.py"])
        plan = self.call("--plan", code=1)
        self.assertNotIn("private-example", json.dumps(plan))
        error = self.call("A", "--out", "out", "--", *args, code=2, script="run_evidence.py")
        self.assertIn("release in run", error)
        self.assertNotIn("private-example", error)
        self.assertFalse((self.root / "ran").exists())
        prior = json.dumps({"A": {"status": "BLOCKED"}})
        self.write("prior", prior)
        error = self.call("A", "--results", "prior", "--trusted", hashlib.sha256(prior.encode()).hexdigest(),
                          "--out", "out", "--handler", "handler.py", code=2, script="recover_evidence.py")
        self.assertIn("release in run", error)
        self.assertFalse((self.root / "out").exists())

    def test_invalid_policy_and_modes(self):
        original = self.specs["A"]
        for bad in (dict(scope="direct"), dict(risk="high"), dict(risks="low"),
                    dict(risks=[" "]), dict(risks=["x", "x"]), dict(risk_check="Z"),
                    dict(proof=""), dict(request=[]), dict(request=" ")):
            self.specs["A"] = dict(original, **bad)
            self.call("--plan", code=2)
        self.specs["A"] = original
        self.add("B", depends_on=["A"], risk_check="A")
        self.assertIn("prerequisite", self.call("--plan", code=2))
        self.call("--plan", "--snapshot", code=2)
        self.call("--plan", "--before", "A", code=2)
        self.call(code=2)


if __name__ == "__main__":
    unittest.main()
