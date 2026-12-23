"""Offline treatment and packaging controls."""
from pathlib import Path
import tempfile
import unittest

import reform
import run


class ReformTests(unittest.TestCase):
    def test_matched_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = root / "before"
            for name in ("AGENTS.md", reform.AGENT, reform.SCOUT, reform.REVIEW):
                path = before / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_text("previous " + name, encoding="utf-8")
            trials = reform.prepare(root / "trial", before, None)["trials"]
            self.assertEqual(len(trials), 16)
            for case, (task, _) in reform.CASES.items():
                prompts = {t["arm"]: t["prompt"] for t in trials if t["case"] == case}
                self.assertEqual(set(prompts), set("ABCD"))
                self.assertTrue(all(text.endswith(task) for text in prompts.values()))
                self.assertNotIn("# OneStep", prompts["A"])
                self.assertNotIn("# Scout", prompts["B"])
                self.assertIn("# Scout", prompts["C"])
                self.assertIn("previous AGENTS.md", prompts["D"])
                for arm, text in prompts.items():
                    self.assertEqual("R-CODE-UE-MUSIC-STOP" in text, case == "restart" and arm in "CD")

    def test_entry_budget_and_published_skills(self):
        names = ("AGENTS.md", reform.AGENT, reform.SCOUT)
        words = sum(len((run.ROOT / name).read_text(encoding="utf-8").split()) for name in names)
        self.assertLessEqual(words, 500)
        for name in ("create", "revise", "research"):
            self.assertFalse((run.ROOT / "skills" / ("vegabond-" + name) / "SKILL.md").exists())
