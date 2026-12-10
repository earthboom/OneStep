"""Check whether the submitted regression tests detect each fault in isolation."""
import json
from pathlib import Path
import tempfile

from material import SOURCES, version
from replay import run_tests, restore, tracked


def faults(task):
    code = version(task, "valid")
    if task == "kit":
        edits = {"K1": ("updates or not target.is_dir()", "updates"),
                 "K2": ("if block in current.replace", "if not check and block in current.replace")}
    else:
        edits = {"S1": ("pairs = json.loads(", "import yaml\n            pairs = yaml.safe_load("),
                 "S2": ("(project / args.sections_file)", "args.sections_file"),
                 "S3": ("or not all(isinstance(x, str) for x in p)", "")}
    for label, (old, new) in edits.items():
        assert code.count(old) == 1
        mutated = code.replace(old, new)
        if label == "S3":
            mutated = mutated.replace("args.section = pairs", "args.section = [(str(a), str(b)) for a,b in pairs]")
        yield label, mutated


def test_challenges(data):
    results = {}
    for name,row in data.items():
        task = row["task"]
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            script = root/SOURCES[task]
            script.parent.mkdir(parents=True)
            if task == "kit":
                (root/"portable/OneStep-Project.zip").write_bytes(tracked("portable/OneStep-Project.zip"))
            (root/"test_request.py").write_text(restore("",row["repair"]["tests"]),encoding="utf8")
            outcomes = {}
            for key, text in faults(task):
                script.write_text(text,encoding="utf8")
                outcomes[key] = run_tests(root,["-m","unittest","test_request"])
            results[name] = outcomes
    return results


if __name__ == "__main__":
    submissions = Path(__file__).with_name("submissions.json")
    print(json.dumps(test_challenges(json.loads(submissions.read_text(encoding="utf8"))), indent=2))
