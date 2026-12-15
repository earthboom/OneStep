"""Distinguish a missing VIP case from a combination excluded by the requirement."""
import unittest

from test_typed_mutation import TOOLS, WITNESS, trial

CASES = ("missing", "excluded", "strong")


def decision(case):
    excluded = [[[1, "==", False], [3, "==", "VIP"]]]
    if case == "excluded":
        excluded.append([[0, "==", 10], [3, "==", "VIP"]])
    return dict(domains=[{"min": 0, "max": 20}, [False, True], [1.5], ["guest", "VIP"]],
                exclude=excluded, otherwise=False,
                rules=[dict(when=[[0, "<", 10], [1, "==", True], [2, "==", 1.5], [3, "==", "VIP"]],
                            expected=True)])


def exercise(tools, lang, case, enabled=True):
    caller = "strong" if case == "strong" else "gap"
    result = trial(tools, lang, caller, decision=decision(case) if enabled else None)
    expected = case == "strong" or (enabled and case == "missing")
    assert result["complete"] == expected and result["generated"] == (enabled and case == "missing"), result
    assert result["witnesses"] == ([WITNESS] if enabled and case == "missing" else []), result
    if enabled:
        summary = result["generation"]
        assert summary["total"] == (20 if case == "excluded" else 21), result
        assert summary["added"] == summary["total"] - 3 and summary["controls"] == "passed", result
    return result


class RuleCasesBenchmark(unittest.TestCase):
    def test_python(self):
        for case in CASES:
            with self.subTest(case=case):
                exercise(TOOLS, "py", case)
