"""Requirements-only decisions, order partitions and post-resolution verification."""
import copy
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import requirement_cases as cases
import requirement_readiness as gate
import requirement_text as source
import test_requirement_text as integration


CONFLICT = """수량은 0부터 20까지다.
수량이 10 이하이면 허용한다.
수량이 10 이상이면 거부한다."""
VALID = CONFLICT.replace("이하", "미만")
GAP = VALID.replace("이상", "초과")


def check(text, names=("수량",), types=("int",), resolution=None):
    binding = dict(arguments=list(names), path="policy.txt")
    if resolution is not None:
        binding["resolution"] = resolution
    return gate.evaluate(text.encode(), binding, list(types), "bool", source.extract)


def change(report, text, location=None, index=0):
    edit = dict(issue=report["issues"][index]["id"], basis="Example policy A, section 2", text=text)
    if location:
        edit["replace"] = location
    return dict(review_id=report["review_id"], changes=[edit])


class SourceReadiness(unittest.TestCase):
    def test_clash_has_both_sources_outcomes_and_boundary(self):
        report = check(CONFLICT)
        self.assertEqual(report["status"], "blocked")
        item, = report["issues"]
        self.assertEqual(item["kind"], "contradiction")
        self.assertEqual(item["inputs"], {"수량": 10})
        self.assertEqual(item["outcomes"], [True, False])
        self.assertEqual([ref["line"] for ref in item["locations"]], [2, 3])
        self.assertEqual(check(CONFLICT)["issues"], report["issues"])

    def test_hidden_ordering_conflict(self):
        text = ("x ranges from 0 to 10. y ranges from 0 to 10. z ranges from 0 to 10.\n"
                "If x is greater than 0 and x is less than y, return true.\n"
                "If y is less than z and z is less than 10, return false. Otherwise, return false.")
        report = check(text, "xyz", ["int"]*3)
        self.assertEqual(report["issues"][0]["arguments"], [1, 2, 3])
        self.assertEqual(report["issues"][0]["kind"], "contradiction")
        self.assertEqual(report["combinations"], 125)

    def test_partition_agrees_with_full_enumeration(self):
        domains = [dict(min=-3, max=8), dict(min=0, max=12), dict(min=-2, max=9)]
        groups = [[[0, "<", {"arg": 1}]], [[1, "<=", {"arg": 2}]], [[0, "==", {"arg": 2}]],
                  [[2, ">", 4]], [[1, "==", 6]]]
        axes = gate.partitions(["int"]*3, domains, groups)

        def outcomes(grid):
            return {tuple(cases.matches(group, row) for group in groups) for row in itertools.product(*grid)}

        self.assertEqual(outcomes(axes), outcomes([range(d["min"], d["max"]+1) for d in domains]))

    def test_double_adjacent_values_have_no_interior(self):
        x = math.nextafter(1.0, math.inf)
        interval = [dict(min=1.0, max=x)]
        self.assertEqual(gate.partitions(["double"], interval, []), [[1.0, x]])

    def test_priority_and_unreachable(self):
        self.assertEqual(check(CONFLICT + "\n단, 수량이 10이면 거부한다.")["status"], "ready")
        report = check(VALID + "\n단, 수량이 30이면 거부한다.")
        self.assertEqual(report["issues"][0]["kind"], "unreachable")
        self.assertEqual(check(VALID + "\n수량이 0 이상이면 제외한다.")["issues"][0]["kind"], "contradiction")

    def test_duplicate_domain_and_default(self):
        for extra in ("수량은 0부터 10까지다.", "그 외에는 허용한다. 그 외에는 거부한다."):
            self.assertEqual(check(VALID + "\n" + extra)["issues"][0]["kind"], "contradiction")

    def test_missing_domain_and_gap(self):
        self.assertEqual(check("수량이 10 미만이면 허용한다.")["issues"][0]["kind"], "incomplete")
        item, = check(GAP)["issues"]
        self.assertEqual(item["inputs"], {"수량": 10})
        self.assertEqual(item["kind"], "incomplete")

    def test_ambiguous_mixed_logic_and_unsupported(self):
        for sentence, kind in (("대체로 허용한다.", "ambiguous"), ("수량이 약 5이면 거부한다.", "ambiguous"),
                               ("수량이 1이거나 수량이 5 이상이고 수량이 10 미만이면 허용한다.", "ambiguous"),
                               ("담당자와 협의한다.", "unsupported")):
            report = check(VALID + "\n" + sentence)
            self.assertEqual(report["issues"][0]["kind"], kind)
            self.assertEqual(report["issues"][0]["line"], 4)
            self.assertIn("question", report["issues"][0])

    def test_partial_resolution_and_multiple_findings(self):
        text = CONFLICT + "\n대체로 허용한다."
        result = check(text)
        self.assertEqual([item["kind"] for item in result["issues"]], ["ambiguous", "contradiction"])
        self.assertTrue(result["issues"][1]["provisional"])
        edit = change(result, "단, 수량이 4이면 거부한다.", [4, 1])
        partial = check(text, resolution=edit)
        self.assertEqual(partial["status"], "blocked")
        self.assertEqual(partial["issues"][0]["inputs"], {"수량": 10})

    def test_two_sentence_edit_positions(self):
        text = "수량은 0부터 20까지다. 대체로 허용한다. 보통 거부한다."
        report = check(text)
        resolution = dict(review_id=report["review_id"], changes=[])
        for item, replacement in zip(report["issues"], VALID.splitlines()[1:]):
            resolution["changes"].append(dict(issue=item["id"], basis="Policy A",
                                               replace=[item["line"], item["column"]], text=replacement))
        self.assertEqual(check(text, resolution=resolution)["status"], "ready")

    def test_no_silent_truncation(self):
        names = list("abcdefgh")
        text = "\n".join(f"{n} is 1, 2, 3, 4, 5." for n in names)
        report = check(text + "\nIf a is 1, return true. Otherwise, return false.", names, ["int"]*8)
        self.assertEqual(report["issues"][0]["kind"], "limit")

    def test_replace_and_append_are_rechecked(self):
        for text, answer, location in ((CONFLICT, "수량이 10 미만이면 허용한다.", [2, 1]),
                                       (GAP, "수량이 10이면 거부한다.", None),
                                       (VALID + "\n대체로 허용한다.", "단, 수량이 12이면 허용한다.", [4, 1])):
            original = check(text)
            fixed = check(text, resolution=change(original, answer, location))
            self.assertEqual(fixed["status"], "ready", fixed)
            self.assertEqual(original["issues"], fixed["original_issues"])
            self.assertEqual(original["sha256"], fixed["sha256"])
            self.assertNotEqual(original["sha256"], fixed["resolved_sha256"])

    def test_stale_and_unrelated_edits_cannot_clear_issues(self):
        original = check(CONFLICT)
        update = change(original, "수량이 10 미만이면 허용한다.", [2, 1])
        with self.assertRaisesRegex(ValueError, "Stale"):
            check(CONFLICT + "\n", resolution=update)
        for altered in (dict(basis=" "), dict(issue="unknown"), dict(replace=[1, 1]), dict(status="resolved")):
            bad = copy.deepcopy(update)
            bad["changes"][0].update(altered)
            with self.assertRaises(ValueError):
                check(CONFLICT, resolution=bad)
        update["changes"][0]["text"] = "수량이 9 미만이면 허용한다."
        failed = check(CONFLICT, resolution=update)
        self.assertEqual(failed["status"], "blocked")
        self.assertEqual(failed["issues"][0]["kind"], "incomplete")


class GateCLI(unittest.TestCase):
    def test_preimplementation_and_dependent_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            specs = {name: dict(requirement_text=dict(path=name+".txt", arguments=["수량"]),
                                strengthen=dict(parameters=["int"], returns="bool")) for name in "ABC"}
            specs["B"]["depends_on"] = ["A"]
            for name in "ABC":
                (root/(name+".txt")).write_text(CONFLICT if name == "A" else VALID, encoding="utf8")

            def run(code, *args):
                (root/"spec.json").write_text(json.dumps(specs))
                proc = subprocess.run([sys.executable, "-B", gate.__file__, "spec.json", *args],
                                      cwd=root, capture_output=True, timeout=25)
                self.assertEqual(proc.returncode, code, proc.stderr)
                return json.loads(proc.stdout)["checks"]

            blocked = run(1)
            self.assertEqual(blocked["B"]["waiting_for"], ["A"])
            self.assertEqual(blocked["C"]["status"], "ready")
            specs["A"]["requirement_text"]["resolution"] = change(blocked["A"], "수량이 10 미만이면 허용한다.", [2, 1])
            self.assertEqual(set(run(0, "B")), {"A", "B"})
            self.assertEqual(run(1, "B", "--original")["A"]["status"], "blocked")
            self.assertEqual((root/"A.txt").read_text(encoding="utf8"), CONFLICT)
            self.assertFalse((root/".git").exists())

    def test_resolution_is_bound_to_current_execution(self):
        h = integration.SourceGate()
        h.setUp()
        self.addCleanup(h.doCleanups)
        text = integration.KOREAN.replace("10 미만", "10 이하") + '\n수량이 10이면 거부한다.'
        h.h.write("policy.txt", text)
        self.assertIn(b"Source review blocked", h.h.call("check", "--plan", code=2))
        prior = h.h.out / "empty.json"
        prior.write_text("{}")
        self.assertIn(b"Source review blocked", h.h.call("check", "--results", prior, "--before", "A", code=2))
        h.runner.capture(extra=("--strengthen", h.path), code=2)
        self.assertFalse(h.path.exists())
        # Resolve the ambiguity by putting the original priority exception in place.
        text = integration.KOREAN.replace("5이면", "약 5이면")
        h.h.write("policy.txt", text)
        report = source.preflight(h.h.root, h.spec, integration.check_evidence.document)
        update = change(report, "단, 수량이 5이면 거짓을 반환한다.", [6, 1])
        h.spec["requirement_text"]["resolution"] = update
        pin = h.runner.capture(extra=("--strengthen", h.path))
        result = h.h.call("check", *pin, "--require-source")
        self.assertTrue(result["complete"])
        inputs = json.loads(pin[1].read_bytes())["A"]["execution"]["inputs"]
        self.assertIn("readiness_tool", inputs)
        self.assertIn("resolved_sha256", inputs["source_review"])
        update["changes"][0]["basis"] = "Different decision record"
        self.assertIn("A", h.h.call("check", *pin, code=1)["issues"])
