"""Offline controls for the free-response interpretation benchmark."""
import copy
from pathlib import Path
import tempfile
import unittest

import check_interpretation as check
import interpretation as bench
import scope_recheck
import report
import run


class InterpretationTests(unittest.TestCase):
    def setUp(self):
        self.cases = report.read(bench.SOURCE)
        self.rows, self.ratings = [], {}
        for i, (case, r, arm) in enumerate(bench.schedule(self.cases)):
            row = dict(id=str(i), case=case["id"], repeat=r, arm=arm, answer=case["request"],
                       metrics=dict(input=120, cached=70, uncached=50, output=8, seconds=1))
            self.rows.append(row)
            self.ratings[str(i)] = dict(missed=[], asked=bool(case["ask"]), extra=[], needless=[],
                                        fingerprint=report.fingerprint(row["answer"]))

    def test_pair_order_blinding_and_accounting(self):
        self.assertEqual(sum(r["arm"] == "old" for r in self.rows[::2]), 9)
        for case in self.cases:
            self.assertEqual({r["arm"] for r in self.rows[::2] if r["case"] == case["id"]}, {"new", "old"})
        for item in check.blind(self.rows).values():
            self.assertEqual(set(item), {"case", "answer", "fingerprint"})
        data = check.evaluate(self.rows, self.cases, self.ratings)
        self.assertEqual(data["pairs"]["both"], 18)
        stats = data["summary"]["new"]
        self.assertEqual((stats["rounds"], stats["asked"], stats["mean"]["total"]), ([6]*3, 9, 128))
        self.assertEqual(stats["mean"]["uncached"], 50)

    def test_each_defect_breaks_complete_pass(self):
        for field, wrong in [("missed", [2]), ("needless", ["deadline?"]), ("extra", ["20%"])]:
            ratings = copy.deepcopy(self.ratings)
            ratings["0"].update({field: wrong}, reason="control")
            data = check.evaluate(self.rows, self.cases, ratings)
            self.assertEqual(data["pairs"]["gain"], 1)
            self.assertEqual(data["summary"]["old"][field], 1)
        self.ratings["2"].update(asked=False, reason="left unresolved")
        self.assertEqual(check.evaluate(self.rows, self.cases, self.ratings)["pairs"]["loss"], 1)

    def test_published_results_recompute_from_answer_scores(self):
        data = report.read(bench.run.HERE / "results/2026-12-15-interpretation.json")
        self.assertEqual(data["source"], run.digest(bench.SOURCE))
        rows = copy.deepcopy(data["trials"])
        ratings = {r["id"]: dict(r.pop("score"), fingerprint=report.fingerprint(r["answer"])) for r in rows}
        calculated = check.evaluate(rows, self.cases, ratings)
        for key in ("summary", "pairs", "trials"):
            self.assertEqual(calculated[key], data[key])
        self.assertEqual(check.sensitivity(rows), data["sensitivity"])
        self.assertEqual(len({row["events"] for row in rows}), 36)
        for row in rows:
            metrics = row["metrics"]
            self.assertEqual(metrics["input"], metrics["uncached"] + metrics["cached"])

    def test_scope_results_are_distinct_and_reproducible(self):
        cases = report.read(bench.SCOPE_SOURCE)
        results = run.HERE / "results"
        paired = report.read(results / "2026-12-15-interpretation-scope.json")
        final = report.read(results / "2026-12-15-scope-recheck.json")
        self.assertEqual(paired["guides"]["old"], report.read(bench.BASELINE)["guides"]["new"])
        self.assertNotEqual(paired["guides"]["new"], final["guide"])
        seen = set()
        for data in (paired, final):
            self.assertEqual(data["source"], run.digest(bench.SCOPE_SOURCE))
            rows = copy.deepcopy(data["trials"])
            grades = {r["id"]: dict(r.pop("score"), fingerprint=report.fingerprint(r["answer"])) for r in rows}
            for row in rows:
                self.assertNotIn(row["events"], seen)
                seen.add(row["events"])
                case = next(c for c in cases if c["id"] == row["case"])
                row["score"] = check.grade(case, row, grades[row["id"]])
            if data is paired:
                result = check.evaluate(rows, cases, grades)
                self.assertEqual(result["pairs"], data["pairs"])
                self.assertEqual(result["summary"], data["summary"])
            else:
                self.assertEqual(check.summary(rows), data["summary"])
                self.assertEqual({(r["case"], r["repeat"]) for r in rows},
                                 {(c["id"], count) for c in cases for count in (1, 2, 3)})
        self.assertEqual(len(seen), 54)

    def test_scope_recheck_requires_own_pin_and_only_current_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "trials"
            plan = scope_recheck.prepare(root)
            plan.update(model=bench.MODEL, cli="fixture")
            path = root / "plan.json"
            run.save(path, plan)
            runner = run.digest(Path(scope_recheck.__file__))
            check.validate(root, run.digest(path), followup=runner)
            with self.assertRaises(ValueError):
                check.validate(root, run.digest(path))
            plan["trials"][0]["arm"] = "old"
            run.save(path, plan)
            with self.assertRaises(ValueError):
                check.validate(root, run.digest(path), followup=runner)

    def test_invalid_or_stale_ratings(self):
        for bad in (dict(missed=[0]), dict(missed=[1, 1]), dict(asked=True), dict(missed=[2]),
                    dict(extra=[""]), dict(fingerprint="stale")):
            with self.assertRaises(ValueError):
                check.grade(self.cases[0], self.rows[0], dict(self.ratings["0"], **bad))
        self.ratings.pop("0")
        with self.assertRaises(ValueError):
            check.evaluate(self.rows, self.cases, self.ratings)

    def test_reject_altered_prompt_and_duplicate_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "trials"
            plan = bench.prepare(folder)
            plan.update(model=bench.MODEL, cli="fixture")
            path = folder / "plan.json"
            run.save(path, plan)
            check.validate(folder, run.digest(path))
            for edit in [dict(id=plan["trials"][1]["id"]), dict(prompt="other"), dict(arm="new")]:
                changed = copy.deepcopy(plan)
                changed["trials"][0].update(edit)
                run.save(path, changed)
                with self.assertRaises(ValueError):
                    check.validate(folder, run.digest(path))


if __name__ == "__main__":
    unittest.main()
