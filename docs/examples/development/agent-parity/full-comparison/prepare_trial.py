"""Create independent synthetic workers. The grader and real project stores never enter them."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
P = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
REV = "c866d3df6cc1e7cad6aeae75467cba9a2601bf52"
SKILLS = ("scout", "knowledge", "create", "revise", "code", "code-design", "review")
PUBLIC = {
    "rota": "from inspection import visit\nassert visit(6, 7) == (6, 7)\n",
    "layers": "from theme import preview\nassert preview({'a': 2}, {'a': None}) == {'a': 2}\n",
    "signal": "from signal_bus import Bus\nfrom recorder import capture\nout = []\ncapture(Bus(), [3], out)\nassert out == [3]\n",
}


def put(root, name, body):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def procedure_files():
    folders = ["agents/vegabond-agent.md", *["skills/vegabond-" + name for name in SKILLS]]
    names = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", REV, "--", *folders],
                                    cwd=REPO, text=True).splitlines()
    return [name for name in names if name.endswith(".md") and not name.endswith(".kr.md")
            and "/tests/" not in name and "/scripts/" not in name]


def prepare(root):
    root.mkdir(exist_ok=False, parents=True)
    procedure = {name: subprocess.check_output(["git", "show", REV + ":" + name], cwd=REPO)
                 for name in procedure_files()}
    for case, spec in P["cases"].items():
        for block in (1, 2):
            for arm in ("basic", "onestep"):
                wd = root / f"{case}-{block}-{arm}"
                for name, content in spec["files"].items():
                    put(wd, name, content)
                put(wd, "REQUEST.md", spec["contract"])
                put(wd, "public_check.py", PUBLIC[case])
                put(wd, "knowledge/code/K-SYN-NOTE.md", spec["kb"])
                put(wd, "records/code/R-SYN-INCIDENT.md", spec["incident"])
                if arm == "onestep":
                    for name, blob in procedure.items():
                        path = wd / name
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(blob)
    print(f"Prepared 12 workers; {len(procedure)} English procedure files in each OneStep worker.")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
