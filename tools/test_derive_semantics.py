"""Derivation from actual clauses, independent predictions and replay controls."""
import copy
import json
import subprocess
import sys
import unittest

import stage_trace
import test_semantic_replay as replay
import test_stage_trace as membership


RANK = {"derive": True, "columns": {"노선": 1, "긴급": 6, "점수": 5, "id": 0, "소유자": 2}}


def generate(claim, inputs, expected, config=None):
    spec = {"_intent_review": {"active": ["1.1"]},
            "intent_review": {"items": {"1.1": dict(claim=claim, check=claim)}},
            "stage_trace": {"semantics": {"1.1": config if config is not None else {"derive": True}}}}
    return stage_trace.challenges(spec, {"1.1": inputs}, {"1.1": expected})["1.1"]


class DerivationTests(unittest.TestCase):
    def test_drafts_from_plain_text(self):
        for text, expected in [
                ("가입일수는 30 이상.", [False, False, True, True, True]),
                ("나이는 18 이상이고 점수는 80 이상일 때만 허용한다.", [True, False, False]),
                ("If age is at least 18 or points is greater than 70, return true, otherwise return false.",
                 [False, True, True]),
                ('상태가 "활성" 또는 "체험"이면 허용하고 그 외에는 거부한다.', [True, False]),
                ('If state is "red or blue" or "green", return true, otherwise return false.', [True, False]),
                (replay.CLAIM, [[3, 1], [6, 4]])]:
            with self.subTest(text=text):
                draft = self.draft(text)
                self.assertEqual(draft["status"], "draft")
                self.assertEqual(draft["execution"], "pending")
                self.assertEqual(draft["expected"], expected)
                probes = generate(draft["claim"], draft["inputs"], expected)
                self.assertEqual([p["input"] for p in probes],
                                 [stage_trace.substitute(draft["inputs"][g["case"]-1], g["path"], g[role])
                                  for g in draft["groups"] for role in ("same", "contrast")])
        for bad in ["가입일수는 약 30 이상.", "age >= 30. days < 10.", "예시: 점수는 50 이상.",
                    '상태가 "활성" 또는 "활성"이면 허용하고 그 외에는 거부한다.']:
            self.assertEqual(self.draft(bad, 1)["status"], "blocked")

    def draft(self, text, code=0):
        proc = subprocess.run([sys.executable, "-B", replay.TOOLS / "derive_semantics.py", text],
                              capture_output=True, timeout=15, encoding="utf8")
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout)

    def test_rank_generalization_and_explicit_labels(self):
        claim = replay.CLAIM.replace("높은", "낮은").replace("두 건", "한 건")
        rows = copy.deepcopy(replay.CASES["1.1"])
        for jobs in rows:
            for job in jobs:
                job[5] = -job[5]
        probes = generate(claim, rows, [[3], [6]], RANK)
        self.assertEqual([p["expected"] for p in probes], [[3], [1], [6], [4]])
        claim = '상태가 "활성" 또는 "체험"이면 허용하고 그 외에는 거부한다'
        pair = generate(claim, ["체험", "대기"], [True, False])
        self.assertEqual(pair[0]["input"], "활성")
        self.assertNotIn(pair[1]["input"], ("체험", "활성", "대기"))
        with self.assertRaisesRegex(ValueError, "fresh"):
            generate(claim, ["체험", "대기", "활성"], [True, False, True])

    def test_both_sides_and_independent_bounds(self):
        for phrase, op in [("가입일수는 30 이상", lambda x: x >= 30), ("days is greater than 30", lambda x: x > 30),
                           ("점수는 30 미만", lambda x: x < 30), ("days <= 30", lambda x: x <= 30)]:
            with self.subTest(phrase=phrase):
                inputs = [28, 29, 30, 31, 32]
                pairs = generate(phrase, inputs, list(map(op, inputs)))
                self.assertEqual([p["relation"] for p in pairs], ["same", "contrast"])
                for p in pairs:
                    self.assertNotIn(p["input"], inputs)
                    self.assertIs(p["expected"], op(p["input"]))
                    self.assertEqual(p["expected"] == op(inputs[p["anchor"]-1]), p["relation"] == "same")

    def test_compound_decisions_require_discriminating_witness_per_field(self):
        rows = [{"나이": 21, "점수": 90}, {"나이": 17, "점수": 85}]
        claim = "나이는 18 이상이고 점수는 80 이상일 때만 허용한다"
        pairs = generate(claim, rows, [True, False])
        self.assertEqual({tuple(p["path"]) for p in pairs}, {("나이",), ("점수",)})
        self.assertEqual(len(pairs), 4)
        for probe in pairs:
            x = probe["input"]
            self.assertIs(probe["expected"], x["나이"] >= 18 and x["점수"] >= 80)
        with self.assertRaisesRegex(ValueError, "anchor"):
            generate(claim, rows, [False, True])
        with self.assertRaisesRegex(ValueError, "distinguish"):
            generate("나이는 18 이상이고 점수는 80 이상이고 경력은 1 이상일 때만 허용한다",
                     [dict(r, 경력=0) for r in rows], [False, False])

    def test_uncertain_or_unbound_is_blocked(self):
        for claim in ["대략 30 이상", "약 30 이상", "VIP 제외 30 이상", "빠르게 처리", "days is about 30",
                      "점수는 30 이상 또는 50 이하", "나이는 30.5 이상"]:
            with self.subTest(claim=claim), self.assertRaises(ValueError):
                generate(claim, [28, 29, 30, 31, 32], [False, False, True, True, True])
        for text, config in [(replay.CLAIM.replace("긴급 미기록은 일반과 같고 ", ""), RANK),
                             (replay.CLAIM, {"derive": True}),
                             (replay.CLAIM, dict(RANK, columns=dict(RANK["columns"], 점수=6))),
                             (replay.CLAIM, dict(RANK, expected=[1, 2])),
                             (replay.CLAIM, dict(RANK, derive=1))]:
            with self.assertRaises(ValueError):
                generate(text, replay.CASES["1.1"], replay.WANTED["1.1"], config)

    def test_public_scalar_replay(self):
        fixture = membership.StageTraceTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.spec["stage_trace"]["semantics"] = {
            "1.1": {"derive": True},
            "1.2": [dict(case=1, path=[], same="enabled", contrast="pending", expected=False)],
        }
        fixture.prepare()
        source = membership.WORK.replace('state == "active"', 'state in ("active", "enabled")')
        fixture.write("work.py", source)
        shown = fixture.inspect("design")
        self.assertIn("1.1", shown["derived"])
        self.assertEqual(len(shown["probes"]["1.1"]), 2)

        def capture(name, code):
            return fixture.invoke("run_evidence.py", "member", "--out", name, "--stage-replay",
                                  "--semantic-replay", "--", *fixture.spec["run"], code=code)

        good = capture("good.json", 0)
        audit = fixture.audit(good["sha256"], name="good.json")
        self.assertTrue(audit["complete"])
        self.assertEqual(audit["verified_derived"], {"member": {"1.1": 2}})
        self.assertEqual(audit["verified_semantics"], {"member": {"1.1": 2, "1.2": 2}})
        fixture.write("work.py", source.replace("day >= 30", "day in (30, 31, 32, 365)"))
        self.assertIn("semantic): 1.1", capture("bad.json", 1)["reason"])

    def test_historical_dispatch_execution(self):
        fixture = replay.SemanticTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.spec["stage_trace"]["semantics"] = {"1.1": copy.deepcopy(RANK)}
        fixture.prepare(False)
        shown = fixture.call("stage_trace.py", "dispatch", "--through", "design")
        self.assertEqual([p["expected"] for p in shown["probes"]["1.1"]], [[3, 1], [1, 3], [6, 4], [4, 6]])
        self.assertEqual(shown["derived"]["1.1"]["claim"], replay.CLAIM)
        for (arm, repeat), sql in replay.queries().items():
            fixture.write("dispatch.sql", sql)
            bad = (arm, repeat) == ("new", 3)
            name = f"{arm}{repeat}.json"
            receipt = fixture.run_sql(name, int(bad))
            result = fixture.call("check_evidence.py", "--results", name, "--trusted", receipt["sha256"],
                                  "--require-derived", "dispatch", "1.1", code=int(bad))
            if bad:
                self.assertIn("[3, 2]", receipt["reason"])
                self.assertFalse(result["complete"])
            else:
                self.assertEqual(result["verified_derived"], {"dispatch": {"1.1": 4}})
        fixture.spec["stage_trace"]["semantics"]["1.1"] = replay.RULES["1.1"]
        self.assertEqual(fixture.call("stage_trace.py", "dispatch", "--through", "design", code=1)["return_to"], 3)
        fixture.prepare()
        self.assertIn("Missing required derivation", fixture.call(
            "check_evidence.py", "--plan", "--require-derived", "dispatch", "1.1", code=2))


if __name__ == "__main__":
    unittest.main()
