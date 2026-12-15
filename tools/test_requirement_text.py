"""Source-to-table comparisons, decision exceptions and trusted CLI gates."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence
import requirement_cases
import requirement_text
import test_mutation_evidence as original

KOREAN = """수량은 0부터 20까지다.
회원 여부는 참 또는 거짓이다.
등급은 "guest" 또는 "VIP"이다.
회원 여부가 거짓이고 등급이 "VIP"이면 제외한다.
수량이 10 미만이고 회원 여부가 참이고 등급이 "VIP"이면 참을 반환한다.
단, 수량이 5이면 거짓을 반환한다.
그 외에는 거짓을 반환한다."""
ENGLISH = """Count ranges from 0 to 20.
Member is true or false.
Tier is "guest" or "VIP".
Exclude when Member is false and Tier is "VIP".
If Count is less than 10 and Member is true and Tier is "VIP", return true.
Except when Count is 5, return false.
Otherwise, return false."""


def contract():
    return dict(source="member policy", caller="test.py", function="app.rate", parameters=["int", "bool", "string"],
                returns="bool", decision=dict(domains=[dict(min=0, max=20), [False, True], ["guest", "VIP"]],
                                              exclude=[[[1, "==", False], [2, "==", "VIP"]]],
                                              rules=[dict(when=[[0, "<", 10], [1, "==", True], [2, "==", "VIP"]],
                                                          expected=True)],
                                              exceptions=[dict(when=[[0, "==", 5]], expected=False)],
                                              otherwise=False))


def binding():
    return dict(path="policy.txt", arguments=["수량", "회원 여부", "등급"])


class SourceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.spec = dict(strengthen=contract(), requirement_text=binding())
        self.table = self.spec["strengthen"]["decision"]

    def review(self, source=KOREAN, draft=False):
        (self.root / "policy.txt").write_text(source, encoding="utf8")
        return requirement_text.review(self.root, self.spec, check_evidence.document, draft)

    def test_independent_draft_and_bilingual_mapping(self):
        del self.spec["strengthen"]["decision"]
        ko = self.review(draft=True)
        self.assertEqual(ko["status"], "draft")
        self.assertEqual(ko["sources"]["exceptions/0"]["line"], 6)
        self.assertEqual(ko["decision"]["rules"], self.table["rules"])
        self.spec["requirement_text"]["arguments"] = ["Count", "Member", "Tier"]
        en = self.review(ENGLISH, draft=True)
        self.assertEqual(ko["decision"], en["decision"])

    def test_changed_boundary_reproduced(self):
        self.table["rules"][0]["when"][0][1] = "<="
        report = self.review()
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["issues"][0]["line"], 5)
        self.assertEqual(report["counterexample"], dict(arguments=[10, True, "VIP"],
                                                        required={"result": False}, actual={"result": True}))

    def test_omitted_exception_reproduced(self):
        del self.table["exceptions"]
        report = self.review()
        self.assertEqual(report["issues"][0]["line"], 6)
        self.assertEqual(report["counterexample"]["arguments"], [5, True, "VIP"])

    def test_omitted_constraint_is_not_false(self):
        del self.table["exclude"]
        counter = self.review()["counterexample"]
        self.assertEqual(counter["required"], {"status": "excluded"})
        self.assertEqual(counter["actual"], {"result": False})

    def test_even_redundant_predicate_must_be_traced(self):
        # An eligible VIP is already a member because of the exclusion.
        self.table["rules"][0]["when"].pop(1)
        report = self.review()
        self.assertEqual(report["status"], "blocked")
        self.assertNotIn("counterexample", report)

    def test_extra_repeated_condition_or_changed_domain(self):
        self.table["domains"][0]["max"] = 19
        self.assertEqual(self.review()["counterexample"]["actual"], {"status": "outside"})
        self.table["domains"][0]["max"] = 20
        self.table["rules"].append(copy.deepcopy(self.table["rules"][0]))
        self.assertEqual(self.review()["issues"][0]["problem"], "unsupported by source")

    def test_reordering_preserves_meaning(self):
        self.table["rules"][0]["when"].reverse()
        self.table["domains"][2].reverse()
        report = self.review(KOREAN.replace("\n", " "))
        self.assertEqual(report["status"], "matched")
        self.assertGreater(report["sources"]["exclude/0"]["column"], 1)

    def test_ambiguous_or_unknown_never_skipped(self):
        for extra in ("대부분 허용한다.", "수량이 약 5이면 거부한다.", "수량이 5 이상이고 등급이 \"VIP\" 또는 회원 여부가 참이면 허용한다.",
                      "회원 여부가 1이면 거부한다.", "그 외에는 참을 반환한다."):
            with self.subTest(extra=extra):
                report = self.review(KOREAN + "\n" + extra)
                self.assertEqual(report["status"], "blocked")
                self.assertEqual(report["issues"][0]["line"], 8)

    def test_disjunction_and_quoted_conjunction(self):
        text = ('종류는 "A and B. C" 또는 "D"이다. 값은 1 이상 5 이하이다.\n'
                '종류가 "A and B. C"이거나 값이 3 이상이면 허용한다. 그 외에는 거부한다.')
        table, links, errors = requirement_text.extract(text, ["종류", "값"], ["string", "int"], "bool")
        self.assertEqual(errors, [])
        self.assertEqual(table["rules"][0]["when"], [[0, "==", "A and B. C"]])
        self.assertEqual(table["rules"][1]["when"], [[1, ">=", 3]])
        self.assertEqual(links["rules/0"], links["rules/1"])

    def test_missing_default_and_unreachable_exception(self):
        del self.table["otherwise"]
        self.assertEqual(self.review()["issues"][0]["line"], 7)
        self.assertEqual(self.review(KOREAN.replace("5이면", "50이면"), True)["status"], "blocked")

    def test_exception_precedence_and_conflicts(self):
        rows = requirement_cases.plan(self.spec["strengthen"])
        self.assertEqual(rows["exception_hits"], [3])
        self.assertIn([[5, True, "VIP"], False], rows["missing"])
        self.assertIn([[4, True, "VIP"], True], rows["missing"])
        self.table["exceptions"].append(dict(when=[[0, "==", 5]], expected=True))
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            requirement_cases.plan(self.spec["strengthen"])

    def test_source_path_and_forged_metadata(self):
        for name in ("../policy.txt", "file.kr.md", "run.py"):
            self.spec["requirement_text"]["path"] = name
            with self.assertRaises((ValueError, OSError)):
                self.review()
        with self.assertRaises(ValueError):
            requirement_text.bind(self.root, {"_source_review": {}}, check_evidence.document)


class SourceGate(unittest.TestCase):
    def setUp(self):
        self.runner = original.MutationChecks()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.h = self.runner.h
        self.spec = self.h.specs["A"]
        self.spec.update(strengthen=contract(), requirement_text=binding())
        source = ('def rate(n, member, tier):\n    if n < 10:\n'
                  '        return member and tier=="VIP" and n!=5\n    return False\n')
        self.runner.prepare(source.replace("< 10", "< 8"), source,
                            '[app.rate(x,True,"VIP") for x in (9,10,11)]')
        self.h.write("policy.txt", KOREAN)
        self.path = self.h.out / "generated.py"

    def test_plan_run_verified_and_stale(self):
        plan = self.h.call("check", "--plan", "--require-source")
        self.assertIn("policy.txt", plan["coverage"]["evidence"])
        data = plan["mutation_testing"]["case_generation"]["A"]
        self.assertEqual(data["source_review"]["lines"]["exceptions/0"], 6)
        pin = self.runner.capture(extra=("--strengthen", self.path))
        report = self.h.call("check", *pin, "--require-source", "--require-execution-coverage")
        self.assertTrue(report["complete"])
        self.assertEqual(report["mutation_testing"]["mutants"][0]["checks"]["A"]["witnesses"], [[10, True, "VIP"]])
        self.assertTrue(self.path.exists())
        inputs = json.loads(pin[1].read_bytes())["A"]["execution"]["inputs"]
        self.assertEqual(inputs["source_review"], data["source_review"])
        self.assertIn("source_tool", inputs)
        self.h.write("policy.txt", "\n" + KOREAN)
        self.assertIn("A", self.h.call("check", *pin, code=1)["issues"])

    def test_mismatch_blocks_preview_capture_audit_and_prerequisite(self):
        pin = self.runner.capture(extra=("--strengthen", self.path))
        self.spec["strengthen"]["decision"].pop("exceptions")
        self.h.specs["B"] = self.h.spec("both", depends_on=["A"])
        for args in (("--plan",), pin, (*pin, "--before", "B")):
            self.assertIn(b"Source review blocked", self.h.call("check", *args, code=2))
        self.assertIn(b"Source review blocked", self.runner.capture(extra=("--strengthen", self.path), code=2))
        for tool, expected in (("requirement_cases", 2), ("requirement_text", 1)):
            proc = subprocess.run([sys.executable, "-B", Path(__file__).with_name(tool+".py"), "spec.json", "A"],
                                  cwd=self.h.root, capture_output=True)
            self.assertEqual(proc.returncode, expected, proc.stderr)

    def test_strict_mode_detects_absent_binding(self):
        del self.spec["requirement_text"]
        self.spec["targets"].append("policy.txt")
        self.h.call("check", "--plan")
        self.assertIn(b"Missing requirement text", self.h.call("check", "--plan", "--require-source", code=2))
