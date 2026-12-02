"""Pinned real source and two approved instruction variants; no project stores in prompts."""
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CONF = json.loads((HERE / "registration.json").read_text(encoding="utf-8"))
SCRIPTS = "skills/vegabond-knowledge/scripts/"
CALLER = "skills/vegabond-knowledge/tests/information-needs/prepare.py"
RULES = ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md",
         "skills/vegabond-revise/SKILL.md", "skills/vegabond-code-design/SKILL.md",
         "skills/vegabond-code/SKILL.md", "skills/vegabond-review/SKILL.md")


def pinned(name):
    return subprocess.check_output(["git","show",CONF["revision"]+":"+name],cwd=ROOT).decode("utf-8").replace("\r\n","\n")


def edits(base, changes):
    for change in changes:
        before, after = change["before"], change["after"]
        if not before or base.count(before) != 1:
            raise ValueError("Edit anchor must match once")
        base = base.replace(before, after, 1)
    return base


def snapshot(arm, stage):
    if stage == "control":
        return pinned(SCRIPTS+"catalog.py")
    r = receipt(arm,stage)["reply"]
    if stage == "draft" or stage.startswith("repair"):
        return edits(pinned(SCRIPTS+"catalog.py"),r["edits"])
    return snapshot(arm,"draft") if r.get("keep") is True else edits(pinned(SCRIPTS+"catalog.py"),r["edits"])


def receipt(arm, stage):
    return json.loads((HERE/f"{arm}-{stage}.json").read_text(encoding="utf-8"))
