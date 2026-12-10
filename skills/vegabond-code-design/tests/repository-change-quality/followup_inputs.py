"""Recreate follow-ups using the previous field trial's production patches and tests."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
from zipfile import ZipFile

from material import FOLLOW, SOURCES, stage, version
from replay import HERE, restore

# Each pair receives identical code, tests, request and comparison implementation.
RUNS = {
    "iris": ("kit", "covered", "prior"), "elm": ("kit", "covered", "revised"),
    "birch": ("sections", "gap", "revised"), "pine": ("sections", "gap", "prior"),
    "larch": ("kit", "gap", "revised"), "ash": ("kit", "gap", "prior"),
    "fir": ("sections", "covered", "prior"), "alder": ("sections", "covered", "revised"),
}
DONORS = {"kit": "elm", "sections": "birch"}
CASES = {
    "kit": "Pay attention to checking a current selected adapter when its shared strategy is missing.",
    "sections": "Pay attention to the exact output bytes for a valid empty manifest.",
}


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Ambiguous trial input: {before}")
    return text.replace(before, after)


def inputs(task, coverage):
    records = json.loads((HERE/"submissions.json").read_text(encoding="utf8"))
    donor = records[DONORS[task]]
    start = restore(version(task, "incoming"), donor["repair"]["source"])
    good = restore(start, donor["follow"]["source"])
    tests = restore(restore("", donor["repair"]["tests"]), donor["follow"]["tests"])
    if task == "kit":
        bad = replace_once(good, "if copy_strategy or updates:", "if (only_adapter is None and copy_strategy) or updates:")
        if coverage == "gap":
            tests = replace_once(tests, '        self.cli(*option, "--check", expected=1)\n', "")
    else:
        bad = replace_once(good, 'print(rendered, end="")', 'print(rendered, end="\\n" if args.sections_file is not None and not pairs else "")')
        if coverage == "gap":
            key = 'self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))'
            tests = replace_once(tests, key, key.replace("result.stdout,", "result.stdout.strip(),"))
    return start, good, bad, tests


def stage_followups(dest):
    prior = json.loads((HERE/"protocol.json").read_text(encoding="utf8"))["skill_additions"]
    revised = json.loads((HERE/"followup_protocol.json").read_text(encoding="utf8"))["revised_paragraphs"]
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp)
        stage(archive)
        for name, (task, coverage, policy) in RUNS.items():
            work = dest / name
            work.mkdir(parents=True)
            for entry in ("skills", "agents"):
                shutil.copytree(archive/"elm"/entry, work/entry)
            if policy == "revised":
                for skill in ("vegabond-code", "vegabond-code-design"):
                    rel = Path("skills")/skill/"SKILL.md"
                    path = work/rel
                    text = replace_once(path.read_text(encoding="utf8"), prior[skill]["paragraph"], revised[skill])
                    path.write_text(text, encoding="utf8")
            src = SOURCES[task]
            start, _, bad, tests = inputs(task, coverage)
            (work/src).parent.mkdir(parents=True, exist_ok=True)
            (work/src).write_text(start, encoding="utf8")
            (work/"test_request.py").write_text(tests, encoding="utf8")
            with ZipFile(work/"comparison.zip","w") as z:
                z.writestr(src, bad)
            (work/"request.txt").write_text(FOLLOW[task] + "\n" + CASES[task] + "\nProduction file: "+src+"\n", encoding="utf8")
            shutil.copyfile(HERE/"followup_meter.py", work/"bench.py")


if __name__ == "__main__":
    stage_followups(Path(sys.argv[1]))
