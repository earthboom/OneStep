"""Exercise the published evidence example via the public CLI."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/check_evidence.py"


class EvidenceChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        guide = (ROOT / "agents/references/checking-evidence.md").read_text(encoding="utf8")
        parts = re.split(r"^## (.+)$", guide, flags=re.M)
        sections = dict(zip(parts[1::2], parts[2::2]))

        def example(title):
            blocks = re.findall(r"```json\n(.*?)\n```", sections[title], re.S)
            self.assertEqual(len(blocks), 1, title)
            return json.loads(blocks[0])

        self.specs = example("Before work")
        self.results = example("After checking")
        for spec in self.specs.values():
            for path in spec["targets"]:
                self.write(path, "v1")
            self.write(spec["proof"], spec["expected"] + "\n")
        self.save()
        self.fingerprints = self.call("--snapshot")
        self.results["R1.amount"]["snapshot"] = self.fingerprints["R1.amount"]

    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def save(self):
        self.write("requirements.json", json.dumps(self.specs))
        self.write("results.json", json.dumps(self.results))

    def call(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), "requirements.json", *args],
                              cwd=self.root, capture_output=True, timeout=20)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        if code == 2:
            return proc.stderr
        return json.loads(proc.stdout)

    def check(self, *open_ids):
        self.save()
        data = self.call("--results", "results.json", code=int(bool(open_ids)))
        self.assertEqual(data["complete"], not open_ids)
        self.assertCountEqual(data["issues"], open_ids)
        return data["issues"]

    def complete(self):
        self.results["R1.retry"] = dict(status="PASS", snapshot=self.fingerprints["R1.retry"],
                                        observed="credits=1")

    def test_example_blocker_then_completion(self):
        self.assertIn("BLOCKED", self.check("R1.retry")["R1.retry"])
        self.complete()
        self.check()

    def test_missing_and_unexpected_rows(self):
        self.results["other"] = self.results.pop("R1.retry")
        self.check("R1.retry", "other")

    def test_independent_and_shared_changes(self):
        self.complete()
        self.write("app.py", "v2")
        self.assertIn("stale", self.check("R1.amount")["R1.amount"])
        fresh = self.call("--snapshot", "R1.amount")
        self.assertEqual(list(fresh), ["R1.amount"])
        self.results["R1.amount"]["snapshot"] = fresh["R1.amount"]
        self.check()
        self.write("contract.txt", "v2")
        self.check("R1.amount", "R1.retry")

    def test_missing_and_replaced_proof(self):
        self.complete()
        (self.root / "amount.txt").unlink()
        self.write("credits.txt", "credits=2")
        self.check("R1.amount", "R1.retry")

    def test_exact_comparison_rejects_cherry_picked_line_even_with_new_hash(self):
        self.complete()
        self.write("amount.txt", "$12.00\n$1200.00")
        self.results["R1.amount"]["snapshot"] = self.call("--snapshot")["R1.amount"]
        self.assertIn("differ", self.check("R1.amount")["R1.amount"])

    def test_changed_check_and_swapped_snapshot(self):
        self.complete()
        self.specs["R1.retry"]["check"] = "Different protocol"
        self.results["R1.amount"]["snapshot"] = self.fingerprints["R1.retry"]
        self.check("R1.amount", "R1.retry")

    def test_conditional_exclusion_needs_observation_and_reason(self):
        key = "R1.retry"
        row = self.results[key]
        row.update(status="N/A", observed="offline only", snapshot=self.fingerprints[key])
        self.write("credits.txt", "offline only")
        row["snapshot"] = self.call("--snapshot")[key]
        self.assertIn("Unconditional", self.check(key)[key])
        self.specs[key]["when"] = "Online delivery enabled"
        row.pop("reason")
        self.save()
        row["snapshot"] = self.call("--snapshot")[key]
        self.check(key)
        row["reason"] = "Offline deployment excludes online delivery"
        self.check()

    def test_qualitative_review_needs_real_excerpt_and_reason(self):
        self.complete()
        spec = self.specs["R1.amount"]
        spec.update(mode="review", expected="Display uses dollars")
        self.save()
        row = self.results["R1.amount"]
        row["snapshot"] = self.call("--snapshot")["R1.amount"]
        self.check("R1.amount")
        row["reason"] = "The dollar sign and two decimal places match the source amount."
        row["observed"] = "$1"
        self.check("R1.amount")
        row["observed"] = "$12.00"
        self.check()

    def test_required_control_blocks_single_result_and_consumer(self):
        self.prepare_chain()
        self.call("--results", "results.json")
        strict = ("--results", "results.json", "--require-control")
        data = self.call(*strict, "--before", "A", code=1)
        self.assertIn("control", data["issues"]["D"])
        self.assertFalse(data["ready"])
        self.call(*strict, "--before", "D")
        self.call("--snapshot", "--require-control", code=2)

    def test_contrast_rejects_fixed_output_even_with_fresh_snapshot(self):
        self.prepare_chain()
        self.specs["D"]["control"] = {"case": "Broken input", "expected": "invalid"}
        self.save()
        for control, ready in [("invalid", True), ("ok", False), ("other", False)]:
            self.write("D.out", json.dumps(dict(primary="ok", control=control)))
            self.results["D"]["snapshot"] = self.call("--snapshot", "D")["D"]
            issues = self.before("A", ready)
            if not ready:
                self.assertIn("control", issues["D"])
                self.check("D", "A", "I")
            self.before("U", True)

    def test_control_validates_both_observations_and_their_revision(self):
        self.complete()
        for spec in self.specs.values():
            spec["control"] = {"case": "No refund", "expected": "none"}
            self.write(spec["proof"], json.dumps(dict(primary=spec["expected"], control="none")))
        self.save()
        for key, value in self.call("--snapshot").items():
            self.results[key]["snapshot"] = value
        self.save()
        self.call("--results", "results.json", "--require-control")
        self.write("amount.txt", '{"primary":"$12.00","control":"none"}')
        self.assertIn("stale", self.check("R1.amount")["R1.amount"])
        for proof in ['{"primary":"$1200.00","control":"none"}', 'PASS', '{}',
                      '{"primary":"$12.00","control":"none","extra":1}',
                      '{"primary":"$12.00","control":"fixed","control":"none"}']:
            self.write("amount.txt", proof)
            self.results["R1.amount"]["snapshot"] = self.call("--snapshot", "R1.amount")["R1.amount"]
            self.check("R1.amount")

    def test_ambiguous_or_invalid_controls_do_not_give_credit(self):
        self.complete()
        spec = self.specs["R1.amount"]
        for control in [None, {}, {"case": " ", "expected": "other"},
                        {"case": "different", "expected": "$12.00"},
                        {"case": "different", "expected": 5}]:
            spec["control"] = control
            self.save()
            self.call("--snapshot", code=2)
        spec.update(mode="review", control={"case": "other", "expected": "different"})
        self.save()
        self.call("--snapshot", code=2)

    def test_failure_and_unknown_status_remain_open(self):
        self.complete()
        self.results["R1.amount"].update(status="FAIL", reason="Wrong currency")
        self.results["R1.retry"]["status"] = "DONE"
        self.check("R1.amount", "R1.retry")

    def test_duplicate_keys_and_empty_baseline_rejected(self):
        for data in ('{"R": {}, "R": {}}', '{}', '[]'):
            self.write("requirements.json", data)
            self.call("--snapshot", code=2)

    def test_reject_unsafe_paths(self):
        self.complete()
        for name in ("../secret", str(self.root / "amount.txt"), "notes.kr.md"):
            self.specs["R1.amount"]["proof"] = name
            self.check("R1.amount")

    def prepare_chain(self):
        # Deliberately declare the consumer first. U is independent.
        self.specs = {}
        for key, parents in (("I", ["A"]), ("U", []), ("A", ["D"]), ("D", [])):
            self.write(key + ".txt", "v1")
            self.write(key + ".out", "ok")
            self.specs[key] = dict(source="contract", check="exercise", expected="ok",
                                   targets=[key + ".txt"], proof=key + ".out",
                                   depends_on=parents)
        self.save()
        self.results = {k: dict(status="PASS", observed="ok", snapshot=v)
                        for k, v in self.call("--snapshot").items()}
        self.check()

    def recovery(self):
        self.save()
        return self.call("--results", "results.json", code=1)

    def before(self, key, ready):
        self.save()
        data = self.call("--results", "results.json", "--before", key, code=0 if ready else 1)
        self.assertEqual(data["before"], key)
        self.assertIs(data["ready"], ready)
        self.assertNotIn("complete", data)
        return data["issues"]

    def test_before_checks_only_ancestors_without_target_proof(self):
        self.prepare_chain()
        del self.results["I"]
        (self.root / "I.out").unlink()
        (self.root / "U.out").unlink()
        self.assertEqual(self.before("I", True), {})
        self.assertEqual(self.before("D", True), {})
        self.check("I", "U")

    def test_green_consumer_cannot_override_unmet_prerequisite(self):
        self.prepare_chain()
        original = self.results["D"]
        for bad in [dict(status="FAIL", reason="Wrong units"),
                    dict(status="BLOCKED", reason="Offline"), None,
                    dict(original, snapshot="old"), dict(original, observed="incorrect")]:
            with self.subTest(bad=bad):
                if bad is None:
                    del self.results["D"]
                else:
                    self.results["D"] = bad
                self.assertCountEqual(self.before("I", False), ["D", "A"])
                self.before("U", True)
        self.results["D"] = original
        self.before("I", True)

    def test_before_requires_fresh_results_on_every_branch(self):
        self.prepare_chain()
        self.specs["I"]["depends_on"].append("U")
        self.write("D.txt", "changed")
        self.write("U.txt", "changed")
        self.assertCountEqual(self.before("I", False), ["D", "A", "U"])
        for key in ("D", "A", "U"):
            self.before(key, True)
            self.results[key]["snapshot"] = self.call("--snapshot", key)[key]
            self.before("I", key == "U")
        self.check("I")

    def test_before_respects_diagnoses_outside_selected_branch(self):
        self.prepare_chain()
        self.results["I"] = dict(status="FAIL", reason="Wrong units", cause="design", origin="D")
        self.assertIn("Reopened", self.before("A", False)["D"])
        self.before("D", True)
        self.before("U", True)

    def test_before_rejects_na_and_unknown_target(self):
        self.prepare_chain()
        self.specs["D"]["when"] = "Feature enabled"
        self.save()
        self.results["D"] = dict(status="N/A", observed="ok", reason="Disabled",
                                 snapshot=self.call("--snapshot", "D")["D"])
        self.assertIn("N/A", self.before("A", False)["D"])
        self.call("--results", "results.json", "--before", "typo", code=2)
        self.call("--snapshot", "--before", "A", code=2)
        self.call("--results", "results.json", "--before", "A", "--before", "U", code=2)
        self.results["typo"] = self.results["U"]
        self.save()
        self.call("--results", "results.json", "--before", "U", code=2)

    def test_transitive_recheck_cannot_be_closed_by_refreshing_only_the_root(self):
        self.prepare_chain()
        self.write("D.txt", "v2")
        data = self.recovery()
        self.assertEqual(data["recheck_order"], ["D", "A", "I"])
        self.assertEqual(data["unaffected"], ["U"])
        self.assertEqual(data["recovery"]["I"]["waiting_for"], ["A"])
        for key, remaining in [("D", ["A", "I"]), ("A", ["I"])]:
            self.results[key]["snapshot"] = self.call("--snapshot", key)[key]
            self.assertEqual(self.recovery()["recheck_order"], remaining)
        self.results["I"]["snapshot"] = self.call("--snapshot", "I")["I"]
        self.check()

    def test_multiple_causes_survive_waiting_and_diamond_dependencies(self):
        self.prepare_chain()
        self.specs["I"]["depends_on"] = ["A", "U"]
        self.specs["U"]["depends_on"] = ["D"]
        self.results["D"] = dict(status="FAIL", reason="Wrong units", cause="design")
        self.results["A"] = dict(status="FAIL", reason="Extra division", cause="implementation")
        data = self.recovery()
        self.assertCountEqual(data["recheck_order"], ["D", "A", "U", "I"])
        self.assertEqual(data["recheck_order"][0], "D")
        self.assertEqual(data["recheck_order"][-1], "I")
        actions = data["recovery"]
        self.assertEqual(actions["D"]["return_to"], 5)
        self.assertEqual(actions["A"]["return_to"], 7)
        self.assertEqual(actions["A"]["waiting_for"], ["D"])
        self.assertEqual(actions["I"]["waiting_for"], ["A", "U"])

    def test_failure_routes_and_same_premise_limit(self):
        self.complete()
        key = "R1.amount"
        self.specs[key]["defined_at"] = 6
        failure = self.results[key] = dict(status="FAIL", reason="Mismatch")
        self.assertEqual(self.recovery()["recovery"][key]["action"], "diagnose")
        for cause, stage in (("scope", 1), ("requirements", 2), ("plan", 3),
                             ("design", 5), ("implementation", 7), ("verification", 6)):
            with self.subTest(cause=cause):
                failure["cause"] = cause
                action = self.recovery()["recovery"][key]
                self.assertEqual(action["return_to"], stage)
                self.assertEqual(action["action"], "repair_check" if stage == 6 else "correct")
        failure.update(cause="implementation", failed_corrections=2)
        self.assertEqual(self.recovery()["recovery"][key]["action"], "reassess")
        failure.update(failed_corrections=-1)
        self.assertEqual(self.recovery()["recovery"][key]["action"], "correct_diagnosis")

    def test_missing_blocked_and_failed_have_different_actions(self):
        self.prepare_chain()
        del self.results["D"]
        self.results["A"] = dict(status="BLOCKED", reason="Replay unavailable")
        self.results["I"] = dict(status="FAIL", reason="Wrong amount")
        actions = self.recovery()["recovery"]
        self.assertEqual(actions["D"]["action"], "verify")
        self.assertEqual(actions["A"]["action"], "unblock")
        self.assertEqual(actions["I"]["action"], "diagnose")
        self.assertEqual(actions["I"]["waiting_for"], ["A"])
        self.assertIsNone(actions["I"]["return_to"])

    def test_integration_failure_reopens_shared_design_and_sibling(self):
        self.prepare_chain()
        self.specs["B"] = dict(self.specs["A"])
        self.save()
        self.results["B"] = dict(status="PASS", observed="ok",
                                 snapshot=self.call("--snapshot", "B")["B"])
        self.check()
        self.results["I"] = dict(status="FAIL", reason="Both clients follow the wrong unit contract",
                                 cause="design", origin="D")
        data = self.recovery()
        self.assertEqual(data["unaffected"], ["U"])
        self.assertCountEqual(data["recheck_order"], ["D", "A", "B", "I"])
        self.assertEqual(data["recovery"]["D"]["return_to"], 5)
        self.assertEqual(data["recovery"]["I"]["origin"], "D")
        self.assertEqual(data["recovery"]["B"]["waiting_for"], ["D"])
        self.results["B"] = dict(status="FAIL", reason="Contract missed a requirement",
                                 cause="requirements", origin="D")
        self.assertEqual(self.recovery()["recovery"]["D"]["action"], "diagnose")

    def test_local_diagnosis_conflicting_with_integration_requires_investigation(self):
        self.prepare_chain()
        self.results["D"] = dict(status="FAIL", reason="Missing obligation", cause="requirements")
        self.results["I"] = dict(status="FAIL", reason="Wrong design", cause="design", origin="D")
        self.assertEqual(self.recovery()["recovery"]["D"]["action"], "diagnose")

    def test_new_revision_reopens_consumers_even_with_identical_files(self):
        self.prepare_chain()
        self.specs["D"]["revision"] = "replay-2"
        self.save()
        self.results["D"]["snapshot"] = self.call("--snapshot", "D")["D"]
        self.assertEqual(self.recovery()["recheck_order"], ["A", "I"])
        self.specs["D"]["revision"] = ""
        self.save()
        self.call("--snapshot", code=2)

    def test_unsupported_origin_cannot_redirect_work(self):
        self.prepare_chain()
        for origin, cause in [("U", "plan"), ("A", "unknown"), ("missing", "scope")]:
            self.results["I"] = dict(status="FAIL", reason="Mismatch", origin=origin, cause=cause)
            self.save()
            self.call("--results", "results.json", code=2)

    def test_reject_invalid_graph_even_when_snapshot_is_partial(self):
        self.prepare_chain()
        for value in ("D", ["I"], ["D", "D"], ["absent"], [42], ["A"]):
            with self.subTest(value=value):
                self.specs["A"]["depends_on"] = value
                self.save()
                self.call("--snapshot", "U", code=2)
                self.call("--results", "results.json", code=2)

    def test_unavailable_ancestor_does_not_block_unrelated_snapshot(self):
        self.prepare_chain()
        (self.root / "D.out").unlink()
        self.call("--snapshot", "I", code=2)
        self.assertEqual(self.call("--snapshot", "U"), {"U": self.results["U"]["snapshot"]})
        self.assertEqual(self.recovery()["recheck_order"], ["D", "A", "I"])

    def test_optional_prerequisite_does_not_authorize_applicable_result(self):
        self.prepare_chain()
        self.specs["D"]["when"] = "Extra display enabled"
        self.save()
        for key, version in self.call("--snapshot").items():
            self.results[key]["snapshot"] = version
        self.results["D"].update(status="N/A", reason="Extra display disabled")
        data = self.recovery()
        self.assertEqual(data["recheck_order"], ["A", "I"])
        self.assertEqual(data["recovery"]["A"]["waiting_for"], ["D"])


if __name__ == "__main__":
    unittest.main()
