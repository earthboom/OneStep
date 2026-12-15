"""Stage handoffs, observable behavior, stale evidence and false positive controls."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence as evidence


def dump(value):
    return json.dumps(value, sort_keys=True)


WORK = """import json
from pathlib import Path
import sys


def age(day):
    return day >= 30


def active(state):
    return state == "active"


cases = json.loads(Path(sys.argv[1]).read_text())
print(json.dumps({"1.1": [age(day) for day in cases["1.1"]],
                  "1.2": [active(state) for state in cases["1.2"]]}, sort_keys=True))
"""


class StageTraceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.request = "가입일수는 30 이상. 활성 회원만 허용."
        self.write("user.txt", self.request)
        self.input = {"1.1": [29, 30, 31, 32, 365], "1.2": ["active", "inactive"]}
        self.expected = {"1.1": [False, True, True, True, True], "1.2": [True, False]}
        self.write("cases.json", self.input)
        items = {"1.1": dict(kind="constraint", claim="가입일수는 30 이상", check="가입일수"),
                 "1.2": dict(kind="constraint", claim="활성 회원만 허용", check="활성 여부")}
        self.spec = dict(source="user.txt", request=self.request, check="가입일수 / 활성 여부",
                         expected=dump(self.expected), run=["work.py", "cases.json"],
                         targets=["work.py", "cases.json"],
                         intent_review=dict(turns=["user.txt"], items=items),
                         stage_trace=dict(plan="plan.json", design="design.json", inputs="cases.json"))
        self.specs = {"member": self.spec}
        self.plan = dict(items={k: dict(rule=i["claim"], check=i["check"], outcomes=self.expected[k],
                                         decision=step) for (k, i), step in zip(items.items(), (
                                             "가입일수는 30 이상", "비활성 회원 제외"))})
        self.design = copy.deepcopy(self.plan)
        self.design["items"]["1.1"]["handler"] = "work.py:age"
        self.design["items"]["1.2"]["handler"] = "work.py:active"
        self.design["items"]["1.1"]["decision"] = "가입일수 >= 30"
        self.design["items"]["1.2"]["decision"] = "state must equal active"

    def write(self, name, value):
        path = self.root / name
        path.write_text(value if isinstance(value, str) else dump(value), encoding="utf8")
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def invoke(self, tool, *args, code=0):
        self.write("spec.json", self.specs)
        proc = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name(tool)), "spec.json", *args],
                              cwd=self.root, timeout=30, capture_output=True, encoding="utf8")
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return proc.stderr if code == 2 else json.loads(proc.stdout)

    def inspect(self, through, code=0):
        return self.invoke("stage_trace.py", "member", "--through", through, code=code)

    def prepare(self):
        self.plan["basis"] = self.inspect("requirements")["basis"]
        self.write("plan.json", self.plan)
        self.design["basis"] = self.inspect("plan")["basis"]
        self.write("design.json", self.design)
        self.write("work.py", WORK)

    def capture(self, code=0, name="run.json", approve=True):
        flags = ["--stage-replay"] if approve else []
        return self.invoke("run_evidence.py", "member", "--out", name, *flags, "--", *self.spec["run"], code=code)

    def audit(self, pin, code=0, name="run.json"):
        return self.invoke("check_evidence.py", "--results", name, "--trusted", pin,
                           "--require-stages", "member", code=code)

    def test_incremental_handoff_then_actual_execution(self):
        self.assertIn("plan", self.inspect("plan", 1)["reason"])
        self.prepare()
        self.assertEqual(self.inspect("design")["execution"], "pending")
        plan = self.invoke("check_evidence.py", "--plan", "--require-stages", "member")
        self.assertIn("rotated execution", str(plan))
        self.assertIn("--stage-replay", self.capture(2, approve=False))
        receipt = self.capture()
        self.assertTrue(receipt["stage_trace"]["replay"])
        self.assertEqual(self.audit(receipt["sha256"])["verified_stages"], {"member": ["1.1", "1.2"]})

    def test_missing_scope_unsupported_extras_and_weakened_decisions(self):
        self.prepare()
        for stage, number in (("plan", 3), ("design", 5)):
            for defect in ("missing", "unknown", "boundary", "claim", "check", "addition", "types"):
                with self.subTest(stage=stage, defect=defect):
                    data = copy.deepcopy(getattr(self, stage))
                    item = data["items"]["1.1"]
                    if defect == "missing":
                        del data["items"]["1.2"]
                    elif defect == "unknown":
                        data["items"]["invented"] = item
                    elif defect == "boundary":
                        item["decision"] = "가입일수 > 30"
                    elif defect == "claim":
                        item["rule"] = "가입일수는 30 초과"
                    elif defect == "check":
                        item["check"] = "활성 여부"
                    elif defect == "addition":
                        item["decision"] = "가입일수 오름차순"
                    else:
                        item["outcomes"][1] = 1
                    self.write(stage + ".json", data)
                    result = self.inspect("design", 1)
                    self.assertEqual((result["phase"], result["return_to"]), (stage, number))
                    self.assertIn(f"{stage} (return to {number})", result["reason"])
                    self.write(stage + ".json", getattr(self, stage))

    def test_stale_design_stops_before_running_and_failed_plan_takes_priority(self):
        self.prepare()
        self.plan["items"]["1.2"]["decision"] += " 확인"
        self.write("plan.json", self.plan)
        self.assertIn("stale design", self.capture(2))
        del self.plan["items"]["1.1"]
        self.write("plan.json", self.plan)
        self.assertIn("return to 3", self.capture(2))
        self.assertFalse((self.root / "run.json").exists())

    def test_wrong_far_case_and_static_output_cannot_pass(self):
        self.prepare()
        self.write("work.py", WORK.replace("day >= 30", "day in (30, 31)"))
        receipt = self.capture(1)
        self.assertIn("1.1 case 4", receipt["reason"])
        self.assertFalse(self.audit(receipt["sha256"], 1)["complete"])
        self.write("work.py", WORK.split("print(")[0] + f"age(30); active('active'); print({dump(self.expected)!r})")
        self.assertIn("rotated", self.capture(1, "fake.json")["reason"])
        self.write("work.py", WORK.replace("day >= 30", "not day < 30"))
        self.audit(self.capture(name="fixed.json")["sha256"], name="fixed.json")

    def test_bypassed_handler_and_missing_function(self):
        self.prepare()
        self.write("work.py", WORK.replace("[age(day)", "[day >= 30"))
        self.assertIn("1.1 did not call", self.capture(1)["reason"])
        self.write("work.py", WORK.replace("def age(", "def renamed("))
        self.assertIn("missing or ambiguous handler", self.capture(2, "missing.json"))

    def test_changed_input_and_wrong_source_oracle(self):
        self.expected["1.1"][1] = False
        self.spec["expected"] = dump(self.expected)
        self.assertIn("source rule", self.inspect("requirements", 1)["reason"])
        self.expected["1.1"][1] = True
        self.spec["expected"] = dump(self.expected)
        self.input["1.1"][1] = 29.5
        self.write("cases.json", self.input)
        self.assertIn("boundary", self.inspect("requirements", 1)["reason"])

    def test_stale_consumer_blocked_until_parent_is_rerun(self):
        self.prepare()
        self.specs["display"] = dict(source="member", check="show", expected="ok",
                                     run=["view.py"], targets=["view.py"], depends_on=["member"])
        self.write("view.py", "print('ok')")
        first = self.capture()

        def ready(name, receipt, code=0):
            return self.invoke("check_evidence.py", "--before", "display", "--results", name,
                               "--trusted", receipt["sha256"], code=code)["ready"]

        self.assertTrue(ready("run.json", first))
        self.design["items"]["1.2"]["decision"] += " exactly"
        self.write("design.json", self.design)
        self.assertFalse(ready("run.json", first, 1))
        self.assertTrue(ready("new.json", self.capture(name="new.json")))

    def test_changed_request_invalidates_plan_even_if_identifiers_survive(self):
        self.prepare()
        self.spec["request"] = self.request.replace("활성 회원만", "인증한 활성 회원만")
        self.spec["intent_review"]["items"]["1.2"]["claim"] = "인증한 활성 회원만 허용"
        self.write("user.txt", self.spec["request"])
        self.assertIn("stale plan", self.inspect("design", 1)["reason"])

    def test_replay_integrity_staleness_and_required_flag(self):
        self.prepare()
        receipt = self.capture()
        raw = evidence.read(self.root / "run.json")
        for defect in ("absent", "reuse", "swapped"):
            altered = copy.deepcopy(raw)
            run = altered["member"]["execution"]
            if defect == "absent":
                del run["stage_replay"]
            elif defect == "reuse":
                run["stage_replay"]["id"] = run["id"]
            else:
                run["stage_replay"]["stdout"] = run["stdout"]
            pin = self.write("altered.json", altered)
            self.audit(pin, 1, "altered.json")
        self.design["items"]["1.2"]["decision"] += " exactly"
        self.write("design.json", self.design)
        self.assertIn("stale", str(self.audit(receipt["sha256"], 1)))
        del self.spec["stage_trace"]
        self.assertIn("Missing required stage_trace", self.audit(receipt["sha256"], 2))

    def test_contract_active_and_unreviewed_sources(self):
        self.write("legacy.txt", "Keep output order.")
        self.spec["check"] += " / ordering"
        self.spec["intent_review"]["assumptions"] = [dict(path="legacy.txt", quote="Keep output order", check="ordering")]
        self.assertIn("contract.1", self.inspect("requirements", 1)["reason"])
        del self.spec["intent_review"]
        self.assertIn("requires intent_review", self.inspect("requirements", 1)["reason"])


if __name__ == "__main__":
    unittest.main()
