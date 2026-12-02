"""Prepare a fresh worker directory without the scorer, answers or later request."""

import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile


HERE = Path(__file__).resolve().parent
REVISION = "9fed4f993d3219bd2b956f47e02f5445b0865e2b"
ENTRY = """Use the OneStep instructions in agents/vegabond-agent.md and
skills/vegabond-scout/SKILL.md. This directory is the working project. Use
the local English guidance, knowledge and records. Work only in this copy.
Read REQUEST.md and complete the task. Run the applicable Python checks.
"""


def prepare(case, destination, revision, design_from=None):
    repo = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip()
    commit = subprocess.check_output(["git", "rev-parse", "--verify", revision + "^{commit}"],
                                     cwd=repo, text=True).strip()
    paths = [f":(glob){part}/**/*.md" for part in ("agents", "skills", "knowledge", "records")]
    paths.extend(["skills/vegabond-knowledge/scripts", "docs/development-glossary.md",
                  ":(exclude,glob)**/*.kr.md", ":(exclude,glob)**/tests/**"])
    data = subprocess.check_output(["git", "archive", "--format=zip", commit, "--", *paths], cwd=repo)
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    fixture = cases["allocation" if case == "design" else case]
    request = fixture["initial"]
    design = None
    if case == "design":
        request = fixture["design"]
    if design_from is not None:
        design = design_from.read_bytes()
        if not design.strip():
            raise ValueError("The design handoff is empty.")
        request += "\nUse the enclosed DESIGN.md as a proposal and check it against the public contract.\n"
    destination.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            path = Path(name)
            helper = name.startswith("skills/vegabond-knowledge/scripts/") and path.suffix in {".py", ".json"}
            if "tests" in path.parts or name.endswith(".kr.md") or not (helper or path.suffix == ".md"):
                continue
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
    for name, body in fixture["files"].items():
        (destination / name).write_text(body, encoding="utf-8")
    for name in ("AGENTS.md", "CLAUDE.md"):
        (destination / name).write_text(ENTRY, encoding="utf-8")
    if design is not None:
        (destination / "DESIGN.md").write_bytes(design)
    (destination / "REQUEST.md").write_text(request, encoding="utf-8")
    print(commit)


def follow_up(source, destination):
    source = source.resolve(strict=True)
    if destination.resolve().is_relative_to(source):
        raise ValueError("Choose a sibling of the frozen first submission.")
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    if (source / "REQUEST.md").read_text(encoding="utf-8").splitlines()[0] != cases["allocation"]["initial"]:
        raise ValueError("Expected the allocation first submission.")
    shutil.copytree(source, destination)
    (destination / "REQUEST.md").write_text(cases["allocation"]["followup"], encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["caption", "allocation", "design", "release"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--revision", default=REVISION)
    parser.add_argument("--from-submission", type=Path)
    parser.add_argument("--design-from", type=Path)
    args = parser.parse_args()
    if args.design_from is not None and args.case != "allocation":
        parser.error("Only an allocation implementer receives --design-from.")
    if args.case == "release" and args.from_submission:
        follow_up(args.from_submission, args.destination)
    elif args.case != "release" and args.from_submission is None:
        prepare(args.case, args.destination, args.revision, args.design_from)
    else:
        parser.error("Supply --from-submission only and always for release.")
