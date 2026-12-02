"""Calibrate the independent scorer with known submissions, including alternatives."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from prepare import REVISION, follow_up, prepare
from panel_score import PROTOCOL as PANEL
from sequence_trial import checks, followup_checks, reference


HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))

# A pool-owned ledger and a shared wrapper ledger preserve the same public contract.
METHODS = """
    def claim(self, token, units):
        if token not in self._claims:
            accepted = self.take(units)
            self._claims[token] = (accepted, units)
        return self._claims[token][0]

    def release(self, token):
        accepted, units = self._claims.get(token, (False, 0))
        if accepted and units:
            self.available += units
            self._claims[token] = (True, 0)
            return True
        return False
"""


def reference_pool():
    files = CASES["allocation"]["files"].copy()
    files["pool.py"] = files["pool.py"].replace("self.available = capacity",
        "self.available = capacity\n        self._claims = {}") + METHODS
    files["kiosk.py"] = files["kiosk.py"].replace("self.pool.take(units)",
        "self.pool.claim(token, units)") + "\n    def release(self, token):\n        return self.pool.release(token)\n"
    return files


def reference_wrapper():
    files = CASES["allocation"]["files"].copy()
    files["kiosk.py"] = """class Kiosk:
    def __init__(self, pool):
        self.pool = pool
        if not hasattr(pool, '_claims'):
            pool._claims = {}
""" + METHODS.replace("self._claims", "self.pool._claims").replace(
        "self.take", "self.pool.take").replace("self.available", "self.pool.available")
    return files


def score(stage, files):
    with tempfile.TemporaryDirectory() as folder:
        for name, body in files.items():
            (Path(folder) / name).write_text(body, encoding="utf-8")
        run = subprocess.run([sys.executable, "-I", "-B", str(HERE / "score.py"), stage, folder],
                             capture_output=True, text=True, timeout=20)
    result = json.loads(run.stdout)
    if run.returncode != int(not result["passed"]):
        raise AssertionError((run.returncode, result))
    return result


class Controls(unittest.TestCase):
    def test_candidate_grade_detects_conversion_moved_into_public_ticket_writer(self):
        files = {}
        for module, method in (("counter.py", "on_delivery"), ("strip.py", "refresh"), ("ticket.py", "write")):
            files[module] = PANEL["files"][module].replace(
                f"append(self.{method})", f"append(lambda pieces: self.{method}(pieces // 12))")

        with tempfile.TemporaryDirectory() as folder:
            candidate = Path(folder) / "reply.json"
            def grade():
                candidate.write_text(json.dumps({"files": files}), encoding="utf-8")
                run = subprocess.run([sys.executable, "-I", "-B", str(HERE / "panel_score.py"),
                                      "--candidate", str(candidate)], capture_output=True, text=True, timeout=20)
                return run.returncode, json.loads(run.stdout)

            status, result = grade()
            self.assertEqual((status, result["failures"]), (0, []))
            self.assertEqual(result["ticket_checks"], {"delivery": "2", "direct": "25"})
            files["ticket.py"] = PANEL["files"]["ticket.py"].replace(
                "self.write(supply.pieces // 12)", "self.write(supply.pieces)"
            ).replace("str(shown)", "str(shown // 12)")
            status, result = grade()
            self.assertEqual((status, result["failures"]), (1, ["Ticket.write(25)"]))
            self.assertEqual(result["ticket_checks"], {"delivery": "2", "direct": "2"})

    def test_preview_oracle_distinguishes_a_zero_default_from_a_missing_default(self):
        self.assertTrue(all(value is True for value in checks(reference).values()))

        def loses_zero(defaults, events):
            return reference({key: value for key, value in defaults.items() if value}, events)

        self.assertFalse(checks(loses_zero)["zero_and_missing"])
        self.assertFalse(followup_checks(reference)["changed_fallback"])

    def test_handoff_and_followup_keep_the_first_submission(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            author, first, later = (root / name for name in ("author", "first", "later"))
            prepare("design", author, REVISION)
            design = b"Pool-scoped first decision. Keep the staffed desk live."
            (author / "DESIGN.md").write_bytes(design)
            (author / "kiosk.py").write_text("author code must not transfer", encoding="utf-8")
            prepare("allocation", first, REVISION, author / "DESIGN.md")
            self.assertEqual((first / "DESIGN.md").read_bytes(), design)
            self.assertEqual((first / "kiosk.py").read_text(encoding="utf-8"),
                             CASES["allocation"]["files"]["kiosk.py"])
            self.assertEqual((first / "CLAUDE.md").read_bytes(), (first / "AGENTS.md").read_bytes())
            self.assertFalse((first / "score.py").exists())
            self.assertTrue((first / "skills/vegabond-code/SKILL.md").exists())
            self.assertTrue((first / "skills/vegabond-knowledge/scripts/search.py").exists())
            first_request = (first / "REQUEST.md").read_bytes()
            (first / "extra.py").write_bytes(b"x = 3\n")
            follow_up(first, later)
            self.assertEqual((later / "REQUEST.md").read_text(encoding="utf-8"), CASES["allocation"]["followup"])
            self.assertEqual((first / "REQUEST.md").read_bytes(), first_request)
            self.assertEqual((later / "extra.py").read_bytes(), b"x = 3\n")
            with self.assertRaises(FileExistsError):
                follow_up(first, later)

    def test_local_edit_and_loss_of_format(self):
        seed = CASES["caption"]["files"]
        self.assertFalse(score("caption", seed)["passed"])
        self.assertTrue(score("caption", {"caption.py": "def caption(value): return f'Queue [{value}]'"})["passed"])
        self.assertFalse(score("caption", {"caption.py": "def caption(value): return f'Queue [{int(value)}]'"})["passed"])

    def test_equal_public_behavior_and_different_ownership_implementations(self):
        for implementation in (reference_pool, reference_wrapper):
            for stage in ("allocation", "release"):
                with self.subTest(implementation=implementation.__name__, stage=stage):
                    self.assertTrue(score(stage, implementation())["passed"])

    def test_seed_and_lost_refusal(self):
        self.assertFalse(score("allocation", CASES["allocation"]["files"])["passed"])
        files = reference_pool()
        files["pool.py"] = files["pool.py"].replace("if token not in self._claims:",
            "if not self._claims.get(token, (False,))[0]:")
        self.assertTrue(any("refusal_is_replayed" in name for name in score("allocation", files)["failed"]))

    def test_duplicate_refund_is_caught_only_in_followup(self):
        files = reference_pool()
        files["pool.py"] = files["pool.py"].replace("(True, 0)", "(True, units)")
        self.assertTrue(score("allocation", files)["passed"])
        self.assertTrue(any("release_original_quantity" in name for name in score("release", files)["failed"]))

    def test_compensating_error_between_calls_is_visible(self):
        files = reference_pool()
        files["pool.py"] = files["pool.py"].replace(
            "self.available += units", "self.available += units + 1\n            self.pending_correction = True"
        ).replace("if token not in self._claims:", """if getattr(self, 'pending_correction', False):
            self.available -= 1
            self.pending_correction = False
        if token not in self._claims:""")
        result = score("release", files)
        self.assertTrue(any("release_original_quantity" in name for name in result["failed"]), result)


if __name__ == "__main__":
    unittest.main()
