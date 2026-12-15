"""Check intent before planning, execution and reuse of evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence as evidence
import intent_review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.items = {
            "1.1": dict(claim="기존 기능은 유지하면서", kind="preserve", check="동작"),
            "1.2": dict(claim="처리 속도를 개선해 줘", kind="goal", check="시간"),
            "1.3": dict(claim="단, 메모리 사용량은 늘어나면 안 돼", kind="prohibit", check="메모리"),
        }
        self.rule = dict(turns=[], items=self.items)
        self.spec = dict(source="task", check="동작 / 시간 / 메모리", expected="ok",
                         targets=["work.py"], run=["work.py"], intent_review=self.rule)
        self.turn("기존 기능은 유지하면서 처리 속도를 개선해 줘. 단, 메모리 사용량은 늘어나면 안 돼.")
        (self.root / "work.py").write_text("print('ok')", encoding="utf8")

    def turn(self, text):
        name = f"turn{len(self.rule['turns'])+1}.txt"
        self.rule["turns"].append(name)
        (self.root / name).write_text(text, encoding="utf8")
        self.spec["request"] = text

    def report(self):
        return intent_review.review(self.root, self.spec, evidence.document)

    def invoke(self, tool, *args, code=0):
        (self.root / "spec.json").write_text(json.dumps(dict(task=self.spec)), encoding="utf8")
        cmd = [sys.executable, "-B", str(Path(__file__).with_name(tool)), "spec.json", *args]
        result = subprocess.run(cmd, cwd=self.root, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
        return result.stderr if code == 2 else json.loads(result.stdout)

    def test_extract_is_independent_and_baseline_is_advisory(self):
        del self.rule["items"]
        draft = self.invoke("intent_review.py", "task", "--extract")
        self.assertEqual([v["kind"] for v in draft["clauses"].values()], ["preserve", "goal", "prohibit"])
        self.rule["items"] = self.items
        report = self.report()
        self.assertEqual(report["status"], "matched")
        self.assertIn("1.2", report["advisories"])

    def test_reverse_and_forward_mismatch(self):
        del self.items["1.3"]
        self.items["2.1"] = dict(claim="20% faster", kind="goal", check="시간")
        problems = self.invoke("intent_review.py", "task", code=1)["issues"]
        self.assertIn("1.3", str(problems))
        self.assertIn("2.1", str(problems))
        self.invoke("check_evidence.py", "--plan", code=2)
        self.invoke("run_evidence.py", "task", "--out", "result.json", "--", "work.py", code=2)
        self.assertFalse((self.root / "result.json").exists())

    def test_rewording_threshold_category_and_check_drift(self):
        for key, value in [("claim", "처리 속도를 20% 개선해 줘"), ("kind", "preserve"),
                           ("check", "different"), ("extra", "always")]:
            with self.subTest(key=key):
                old = self.items["1.2"]
                self.items["1.2"] = dict(old, **{key: value})
                self.assertEqual(self.report()["status"], "blocked")
                self.items["1.2"] = old

    def test_history_removal_and_preservation(self):
        self.turn("메모리 제한을 철회해 줘. 처리 속도를 10% 개선해 줘.")
        self.items["2.1"] = dict(claim="메모리 제한을 철회해 줘", kind="withdraw", withdraws="1.3", check="메모리")
        self.items["2.2"] = dict(claim="처리 속도를 10% 개선해 줘", kind="goal", replaces="1.2", check="시간")
        self.assertEqual(self.report()["active"], ["1.1", "2.2"])
        for target in ("1.1", "2.2", "1.2", "unknown"):
            self.items["2.1"]["withdraws"] = target
            self.assertEqual(self.report()["status"], "blocked")

    def test_assumption_needs_real_source_and_cannot_replace_user_item(self):
        self.rule["assumptions"] = [dict(path="existing.txt", quote="Preserve CSV output", check="동작")]
        (self.root / "existing.txt").write_text("Preserve CSV output", encoding="utf8")
        self.assertEqual(self.report()["status"], "matched")
        (self.root / "existing.txt").write_text("Preserve XML output", encoding="utf8")
        self.assertEqual(self.report()["status"], "blocked")

    def test_numeric_conflict_and_ambiguity(self):
        self.turn("Latency is at most 2.5. Latency is greater than 2.5.")
        for i, word in enumerate(("at most", "greater than"), 1):
            self.items[f"2.{i}"] = dict(claim=f"Latency is {word} 2.5", kind="constraint", check="시간")
        self.assertIn("conflict", str(self.report()["issues"]))
        self.turn("Latency is at least 2.5.")
        self.items["3.1"] = dict(claim="Latency is at least 2.5", kind="constraint", replaces="2.2", check="시간")
        self.assertEqual(self.report()["status"], "matched")
        self.turn("Latency should be about 2.5.")
        self.items["4.1"] = dict(claim="Latency should be about 2.5", kind="constraint", check="시간")
        self.assertIn("ambiguous", str(self.report()["issues"]))

    def test_plan_run_audit_and_old_turn_drift(self):
        plan = self.invoke("check_evidence.py", "--plan", "--require-review", "task")
        self.assertIn("intent clauses", str(plan))
        result = self.invoke("run_evidence.py", "task", "--out", "result.json", "--", "work.py")
        args = ("--results", "result.json", "--trusted", result["sha256"], "--require-review", "task")
        self.invoke("check_evidence.py", *args)
        with (self.root / "turn1.txt").open("a", encoding="utf8") as f:
            f.write("\n")
        self.invoke("check_evidence.py", *args, code=1)
        del self.spec["intent_review"]
        self.invoke("check_evidence.py", "--plan", "--require-review", "task", code=2)

    def test_scalar_field_and_check_must_match_explicit_value(self):
        self.turn("capacity == 10.")
        item = dict(claim="capacity == 10", kind="constraint", fields=["capacity"], check="capacity == 10")
        self.items["2.1"] = item
        self.spec["check"] += " / capacity == 10 / capacity == 8"
        change = dict(quote="capacity == 10", after=8)
        self.spec["intent_change"] = dict(latest="turn2.txt", changes=dict(capacity=change))
        self.assertIn("scalar", str(self.report()["issues"]))
        change["after"] = 10
        self.assertEqual(self.report()["status"], "matched")
        item["check"] = "capacity == 8"
        self.assertEqual(self.report()["status"], "blocked")

    def test_korean_limits_and_missing_replacement(self):
        self.turn("지연은 10 이하. 지연은 10 초과.")
        for n, limit in enumerate(("이하", "초과"), 1):
            self.items[f"2.{n}"] = dict(claim=f"지연은 10 {limit}", kind="constraint", check="시간")
        self.assertIn("conflict", str(self.report()["issues"]))
        self.turn("지연은 8 이상으로 변경.")
        self.items["3.1"] = dict(claim="지연은 8 이상으로 변경", kind="constraint", check="시간")
        self.assertIn("replaces", str(self.report()["issues"]))
        self.items["3.1"]["replaces"] = "2.2"
        self.assertEqual(self.report()["status"], "matched")

    def test_new_restrictions_in_acceptance_even_outside_link(self):
        for claim, extra in [
                ("부서 코드순 정렬", "부서 코드 오름차순"),
                ("UTC 0시 이전 거래만 포함", "UTC 0시에 정산 실행"),
                ("기준 시각 이전 신청 포함", "기준 시각 직전 신청만 포함"),
                ("Sort by department", "sort descending"),
                ("Improve throughput", "improve by 20%"),
                ("Keep rows before the cutoff", "only immediately before cutoff")]:
            with self.subTest(extra=extra):
                self.rule["turns"] = self.rule["turns"][:1]
                self.turn(claim)
                category = list(intent_review.clauses(claim))[0]["kind"]
                self.items["2.1"] = dict(claim=claim, kind="goal" if category == "review" else category,
                                         check="순서")
                self.spec["check"] = "동작 / 시간 / 메모리 / 순서 / " + extra
                self.assertIn("unsupported restriction", str(self.report()["issues"]))
                self.spec["check"] = "동작 / 시간 / 메모리 / 순서"
                self.assertEqual(self.report()["status"], "matched")

    def test_nonbinding_sources_and_confirmed_rule(self):
        self.turn("구현 기본값: 오름차순. 테스트 예시: 20% 개선.")
        self.items["2.1"] = dict(kind="default", claim="구현 기본값: 오름차순")
        self.items["2.2"] = dict(kind="example", claim="테스트 예시: 20% 개선")
        self.assertEqual(self.report()["active"], ["1.1", "1.2", "1.3"])
        self.assertEqual(self.report()["status"], "matched")
        self.spec["check"] += " / 오름차순 / 20% 개선"
        self.assertIn("unsupported restriction", str(self.report()["issues"]))
        self.turn("오름차순 정렬. 20% 개선.")
        self.items["3.1"] = dict(kind="constraint", claim="오름차순 정렬", check="오름차순")
        self.items["3.2"] = dict(kind="goal", claim="20% 개선", check="20% 개선")
        self.assertEqual(self.report()["status"], "matched")
        self.items["2.2"]["check"] = "20% 개선"
        self.assertEqual(self.report()["status"], "blocked")

    def test_example_alone_is_not_an_obligation(self):
        self.rule["turns"].clear()
        self.items.clear()
        self.turn("Example: 5% faster.")
        self.items["1.1"] = dict(kind="example", claim="Example: 5% faster")
        self.assertIn("context alone", str(self.report()["issues"]))

    def test_confirmed_schedule_and_cross_clause_leak(self):
        self.turn("Run at 08:00. Sort units ascending. Sort teams by name.")
        self.items["2.1"] = dict(kind="goal", claim="Run at 08:00", check="run at 08:00")
        self.items["2.2"] = dict(kind="goal", claim="Sort units ascending", check="units ascending")
        self.items["2.3"] = dict(kind="goal", claim="Sort teams by name", check="teams by name")
        self.spec["check"] += " / run at 08:00 / units ascending / teams by name"
        self.assertEqual(self.report()["status"], "matched")
        self.spec["check"] += " ascending"
        self.items["2.3"]["check"] += " ascending"
        self.assertIn("2.3: unsupported restriction", str(self.report()["issues"]))

    def test_contract_and_example_do_not_share_authority(self):
        contract = self.root / "policy.txt"
        self.spec["check"] += " / 부서 코드 오름차순"
        self.rule["assumptions"] = [dict(path="policy.txt", quote="부서 코드 오름차순", check="부서 코드 오름차순")]
        for body, status in [("부서 코드 오름차순", "matched"), ("예시: 부서 코드 오름차순", "blocked"),
                             ("부서 코드 내림차순", "blocked")]:
            contract.write_text(body, encoding="utf8")
            self.assertEqual(self.report()["status"], status)

    def test_withdrawn_and_nonbinding_rules_do_not_authorize_execution(self):
        self.turn("Sort invoices ascending.")
        self.items["2.1"] = dict(kind="constraint", claim="Sort invoices ascending", check="ascending")
        self.spec["check"] += " / ascending"
        self.invoke("check_evidence.py", "--plan", "--require-review", "task")
        self.turn("Withdraw the invoices order.")
        self.items["3.1"] = dict(kind="withdraw", claim="Withdraw the invoices order",
                                 withdraws="2.1", check="동작")
        self.assertIn(b"unsupported restriction", self.invoke("run_evidence.py", "task", "--out",
                      "result.json", "--", "work.py", code=2))
        self.assertFalse((self.root / "result.json").exists())

    def test_documented_example_before_implementation(self):
        doc = Path(__file__).resolve().parents[1] / "agents/references/intent-review.md"
        sample = json.loads(doc.read_text(encoding="utf8").split("```json")[1].split("```")[0])
        self.spec = sample["speed"]
        (self.root / "request.txt").write_text("\n" + self.spec["request"], encoding="utf8")
        draft = self.invoke("intent_review.py", "task", "--extract")
        self.assertEqual(draft["clauses"]["1.1"]["line"], 2)
        self.assertEqual(self.invoke("intent_review.py", "task")["status"], "matched")
        self.invoke("check_evidence.py", "--plan", "--require-review", "task")

    def test_latest_and_injected_metadata(self):
        self.spec["request"] = "different"
        self.invoke("check_evidence.py", "--plan", code=2)
        del self.spec["intent_review"]
        self.spec["_intent_review"] = {}
        self.invoke("check_evidence.py", "--plan", code=2)


if __name__ == "__main__":
    unittest.main()
