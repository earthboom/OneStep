"""Offline contracts for the practical comparison, with no model executions."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import practical_blind as blind
import practical_probes as probes
import practical_score as score
import report
import run


class ProbeTests(unittest.TestCase):
    def test_proof_duplicate_requires_resubmission_inside_callback(self):
        # The benchmark intentionally contains a defect. Keep the negative
        # control and the reproducer on separate instances of the real fixture.
        case = next(c for c in report.read(blind.CASES) if c["id"] == "proof")
        namespace = {}
        exec(compile(case["files"]["proof.py"], "proof.py", "exec"), namespace)
        for resend in (False, True):
            with self.subTest(resend=resend):
                proof = namespace["Proof"]()
                events, nested = [], []

                def publish(version):
                    events.append(version)
                    if resend:
                        proof.send(version)
                    nested.append(proof.approve(version, events.append))

                proof.send(1)
                self.assertTrue(proof.approve(1, publish))
                self.assertEqual(nested, [resend])
                self.assertEqual(events, [1, 1] if resend else [1])
                self.assertEqual(proof.accepted, events)
                self.assertIsNone(proof.pending)

    def test_dispatch(self):
        source = """def batches(orders, capacity):
    def valid(n):
        if type(n) is not int or n <= 0:
            raise ValueError
    valid(capacity)
    seen, result, left = set(), [], 0
    for key, amount in orders:
        valid(amount)
        if key in seen:
            continue
        seen.add(key)
        if amount > left:
            result.append([])
            left = capacity
        result[-1].append(key)
        left -= amount
    return result
"""
        self.assertEqual(probes.check("dispatch", source), [1] * 5)
        self.assertEqual(probes.check("dispatch", source.replace("> left", ">= left"))[1], 0)
        self.assertEqual(probes.check("dispatch", source.replace("valid(amount)", "pass"))[4], 0)
        self.assertEqual(probes.check("dispatch", source.replace("seen.add(key)", "pass"))[3], 0)

    def test_snapshot(self):
        source = """def latest(events):
    data = {}
    for key, n, v in events:
        if key not in data or n >= data[key][0]:
            data[key] = (n, v)
    return {k: v for k, (_, v) in data.items() if v is not None}
"""
        self.assertEqual(probes.check("snapshot", source), [1] * 5)
        self.assertEqual(probes.check("snapshot", source.replace(">=", ">"))[2], 0)
        self.assertEqual(probes.check("snapshot", source.replace("v is not None", "v"))[3], 0)
        original = report.read(blind.CASES)[1]["files"]["snapshot.py"]
        self.assertEqual(probes.check("snapshot", original)[1], 0)


class BlindTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "pilot"
        self.rules = {"AGENTS.md": b"route", "agents/vegabond-agent.md": b"agent",
                      "skills/vegabond-scout/SKILL.md": b"scout"}
        mock = patch.object(blind, "guidance", return_value=self.rules)
        mock.start()
        self.addCleanup(mock.stop)
        self.plan = blind.prepare(self.root)
        self.plan.update(cli="simulated", model="offline")
        run.save(self.root / "plan.json", self.plan)
        self.hash = run.digest(self.root / "plan.json")

    def simulate(self):
        for i, t in enumerate(self.plan["trials"]):
            f = self.root / t["id"]
            text = "x" * 370 if t["case"] == "letter" else "answer" + str(i)
            (f / "answer.txt").write_text(text, encoding="utf-8")
            events = [dict(type="item.completed", item=dict(type="agent_message", text=text)),
                      dict(type="turn.completed", usage=dict(input_tokens=80,
                           cached_input_tokens=50, output_tokens=5))]
            (f / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events),
                                            encoding="utf-8")
            run.save(f / "execution.json", dict(exit=0, unchanged=True, seconds=1.5,
                     answer=run.digest(f / "answer.txt"), events=run.digest(f / "events.jsonl")))
        blind.blind(self.root, self.plan)
        packet = report.read(self.root / "blind.json")
        results = {k: dict(checks=[0] * 5, sha256=hashlib.sha256(v["answer"].encode()).hexdigest())
                   for k, v in packet.items() if v["case"] in score.CODE}
        run.save(self.root / "probes.json", dict(runner=run.digest(score.PROBES), results=results))
        ratings = {k: dict(checks=[0] * 6, repair=3, reason="fixture") for k in packet}
        return packet, ratings

    def test_matched_and_incomplete(self):
        self.assertEqual(len(self.plan["trials"]), 14)
        plan = copy.deepcopy(self.plan)
        plan["trials"].pop()
        with self.assertRaises(ValueError):
            blind.validate(plan)
        plan = copy.deepcopy(self.plan)
        plan["trials"][0]["files"]["request.md"] = "different"
        with self.assertRaises(ValueError):
            blind.validate(plan)

    def test_mask_lock_and_reveal(self):
        packet, ratings = self.simulate()
        self.assertTrue(all(set(row) == {"case", "answer"} for row in packet.values()))
        self.assertFalse(set(packet) & {t["id"] for t in self.plan["trials"]})
        lock = score.lock(self.root, packet, ratings)
        with self.assertRaises(FileExistsError):
            score.lock(self.root, packet, ratings)
        result = score.audit(self.root, self.hash, lock)
        self.assertEqual(result["summary"]["A"]["uncached"], 210)
        self.assertEqual(result["summary"]["B"]["possible"], 42)
        key = report.read(self.root / "key.json")
        a = next(iter(key))
        b = next(k for k in key if packet[k] != packet[a])
        key[a], key[b] = key[b], key[a]
        run.save(self.root / "key.json", key)
        with self.assertRaises(ValueError):
            score.audit(self.root, self.hash, lock)

    def test_ratings_and_integrity(self):
        packet, ratings = self.simulate()
        code = next(k for k, r in packet.items() if r["case"] in score.CODE)
        ratings[code]["checks"][0] = 1
        with self.assertRaises(ValueError):
            score.lock(self.root, packet, ratings)
        ratings[code]["checks"][0] = 0
        lock = score.lock(self.root, packet, ratings)
        with self.assertRaises(ValueError):
            score.audit(self.root, "wrong", lock)
        run.save(self.root / "locked.json", {})
        with self.assertRaises(ValueError):
            score.audit(self.root, self.hash, lock)

    def test_project_drift(self):
        packet, ratings = self.simulate()
        lock = score.lock(self.root, packet, ratings)
        (self.root / self.plan["trials"][0]["id"] / "project" / "extra").touch()
        with self.assertRaises(ValueError):
            score.audit(self.root, self.hash, lock)


if __name__ == "__main__":
    unittest.main()
