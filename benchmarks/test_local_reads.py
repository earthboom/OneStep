import tempfile
import unittest
from pathlib import Path

from check_local_reads import EXPECTED, documents, full_reads


def command(output, kind="item.completed"):
    return dict(type=kind, item=dict(type="command_execution", aggregated_output=output))


class LocalReadTests(unittest.TestCase):
    def test_complete_body_only(self):
        texts = {"skills/code.md": "# Code Example text"}
        events = [command("# Code Example text", "item.started"),
                  command("skills/code.md # Code Example"),
                  dict(type="item.completed", item=dict(type="agent_message", text="# Code Example text"))]
        self.assertFalse(full_reads(events, texts))

    def test_repeated_and_batched(self):
        texts = {f: f"# Guide {i}." for i, f in enumerate(EXPECTED)}
        batch = "\r\n".join(texts.values())
        seen = full_reads([command(batch + "\r\n# Guide\n  1.")], texts)
        self.assertFalse(EXPECTED - seen)
        self.assertEqual(seen - EXPECTED, {"skills/vegabond-scout/SKILL.md": 1})

    def test_excludes_translations_and_project_material_before_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills").mkdir()
            (root / "skills/file.md").write_text("# One\nTwo", encoding="utf-8")
            files = ["skills/file.md", "skills/file.kr.md", "skills/example.py", "README.md"]
            self.assertEqual(documents(root, files), {"skills/file.md": "# One Two"})
