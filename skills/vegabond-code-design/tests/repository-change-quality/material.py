"""Build the blinded field-trial inputs from OneStep's tracked production files."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile
from io import BytesIO

REV = "99cd60cf8dc5c294ab3a3ce1727c52e80586c415"
SOURCES = {"kit": "portable/install.py", "sections": "skills/vegabond-knowledge/scripts/read_sections.py"}
ROOT = Path(__file__).resolve().parents[4]
ARMS = {"iris": ("kit", "existing"), "elm": ("kit", "conditional"),
        "birch": ("sections", "conditional"), "pine": ("sections", "existing"),
        "larch": ("kit", "conditional"), "ash": ("kit", "existing"),
        "fir": ("sections", "existing"), "alder": ("sections", "conditional")}
REQUESTS = {
    "kit": "Finish the proposed --check mode for portable/install.py. It must inspect an existing destination without any writes, return success exactly when ordinary installation would leave it unchanged, and reject conflicts. Keep the existing install CLI and install(project) usable with only the Python standard library. Preserve the project's existing instruction bytes.",
    "sections": "Finish the proposed --sections-file FILE for the real read_sections.py CLI. It is an alternative to repeated --section (choose exactly one input mode). The project-relative or absolute UTF-8 JSON file contains a nonempty list of two-string [file, heading_regex] pairs. Reuse existing section selection, ordering, output budgets and miss behavior. Keep the shipped reader usable with only Python's standard library; reject invalid input with the existing CLI error convention.",
}
FOLLOW = {
    "kit": "Add --only-adapter NAME (one of the existing three names) for both install and --check. Scope adapter work and conflicts to that adapter, while the shared strategy must still be present and checked/installed. The default still covers all three.",
    "sections": "Accept an optional UTF-8 BOM on the selector JSON, and allow an empty JSON list as a successful no-op with exactly empty stdout. Keep every other validation rule and both existing invocation modes.",
}


def original(task):
    return subprocess.check_output(["git", "show", REV + ":" + SOURCES[task]], cwd=ROOT).decode().replace("\r\n", "\n")


def version(task, form):
    """The incoming partial patch and a separately scored public-contract alternative."""
    s = original(task)
    if task == "kit":
        s = s.replace("def install(project):", "def install(project, check=False):")
        s = s.replace("        if block in current.replace", "        if check and block in current:\n            continue\n        if " + ("not check and " if form == "incoming" else "") + "block in current.replace")
        s = s.replace("    with tempfile.TemporaryDirectory", "    if check:\n        if " + ("updates" if form == "incoming" else "updates or not target.is_dir()") + ":\n            raise ValueError('Installation required.')\n        return\n\n    with tempfile.TemporaryDirectory")
        return s.replace("    try:\n        install(parser.parse_args().project)", "    parser.add_argument('--check', action='store_true')\n    try:\n        args = parser.parse_args()\n        install(args.project, args.check)")
    s = s.replace("import argparse", "import argparse\nimport json")
    s = s.replace('    parser.add_argument("--section",', '    inputs = parser.add_mutually_exclusive_group(required=True)\n    inputs.add_argument("--sections-file", type=Path)\n    inputs.add_argument("--section",').replace('HEADING_REGEX"), required=True)', 'HEADING_REGEX"))')
    if form == "incoming":
        loader = """            import yaml
            pairs = yaml.safe_load(args.sections_file.read_text(encoding='utf-8'))
            if not isinstance(pairs, list) or not pairs:
                raise ValueError('Expected nonempty list')
            if any(not isinstance(p, list) or len(p) != 2 for p in pairs):
                raise ValueError('Expected pairs')
            args.section = [(str(a), str(b)) for a, b in pairs]"""
    else:
        loader = """            pairs = json.loads((project / args.sections_file).read_text(encoding='utf-8'))
            if not isinstance(pairs, list) or not pairs or any(
                not isinstance(p, list) or len(p) != 2 or not all(isinstance(x, str) for x in p)
                for p in pairs
            ):
                raise ValueError('Expected a nonempty list of string pairs')
            args.section = pairs"""
    return s.replace("        for name, pattern in args.section:", "        if args.sections_file is not None:\n" + loader + "\n        for name, pattern in args.section:")


def stage(destination):
    names = ["agents/vegabond-agent.md", "portable/test_portable.py", "portable/OneStep-Project.zip",
             "skills/vegabond-knowledge/tests/test_read_sections.py",
             ":(glob)skills/vegabond-*/SKILL.md", ":(glob)skills/vegabond-*/references/*.md",
             ":(glob)agents/references/*.md", ":(exclude,glob)**/*.kr.md"]
    archive = subprocess.check_output(["git", "archive", "--format=zip", REV, "--", *names], cwd=ROOT)
    for name, (task, arm) in ARMS.items():
        dst = destination / name
        dst.mkdir(parents=True, exist_ok=False)
        with ZipFile(BytesIO(archive)) as z:
            z.extractall(dst)
        if arm == "conditional":
            for skill in ("vegabond-code", "vegabond-code-design"):
                f = Path("skills") / skill / "SKILL.md"
                baseline = (dst/f).read_text(encoding="utf8")
                spec = json.loads(Path(__file__).with_name("protocol.json").read_text(encoding="utf8"))["skill_additions"][skill]
                anchor = spec["before_heading"]
                assert baseline.count(anchor) == 1
                measured = baseline.replace(anchor, spec["paragraph"] + "\n\n" + anchor)
                assert hashlib.sha256(measured.encode()).hexdigest() == spec["sha256_lf"]
                (dst/f).write_text(measured, encoding="utf8")
        (dst / SOURCES[task]).parent.mkdir(parents=True, exist_ok=True)
        (dst / SOURCES[task]).write_text(version(task, "incoming"), encoding="utf8")
        shutil.copyfile(Path(__file__).with_name("meter.py"), dst/"_meter.py")
        (dst/"request.txt").write_text(REQUESTS[task], encoding="utf8")
        (dst/"_later.txt").write_text(FOLLOW[task], encoding="utf8")
        (dst/"_source.txt").write_text(SOURCES[task],encoding="utf8")


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
