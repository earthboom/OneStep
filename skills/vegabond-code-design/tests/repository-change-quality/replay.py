"""Capture private trial submissions or independently rescore saved submissions.

Run from the OneStep checkout with its pinned revision available in Git:
    python replay.py                     # score archived submissions
    python replay.py --capture RUN_ROOT  # archive eight completed runs, then score
"""
import argparse
from difflib import SequenceMatcher
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from material import ARMS, REV, ROOT, SOURCES, version
from oracle import inspect, invoke, tree

HERE = Path(__file__).resolve().parent
PAIRS = (("iris", "elm"), ("pine", "birch"), ("ash", "larch"), ("fir", "alder"))
PHASES = ("review", "repair", "follow")


def store(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def delta(before, after):
    a, b = before.splitlines(True), after.splitlines(True)
    return [[i, j, "".join(b[k:l])] for op, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            if op != "equal"]


def restore(source, changes):
    lines = source.splitlines(True)
    for i, j, text in reversed(changes):
        lines[i:j] = text.splitlines(True)
    return "".join(lines)


def capture(runs, names=None):
    data = {}
    for name, (task, arm) in ARMS.items():
        if names and name not in names:
            continue
        base = runs / name
        events = [json.loads(s) for s in (base / "_events.jsonl").read_text().splitlines()]
        assert [s for s, _ in events] == [p + "." + action for p in PHASES for action in ("start", "end")]
        times = dict(events)
        snapshots = base / "_snapshots"
        filename = Path(SOURCES[task]).name
        start = version(task, "incoming")
        def file(phase, path):
            return (snapshots / (phase + ".end") / path).read_text(encoding="utf-8-sig")
        assert file("review", filename) == start
        assert not (snapshots / "review.end/test_request.py").exists()
        result = {"task":task, "arm":arm, "events_ns":events, "seconds":{
            p:round((times[p+".end"] - times[p+".start"])/1e9, 3) for p in PHASES},
            "review":file("review", "findings.txt"),
            "skills_sha256_lf":{s:hashlib.sha256((base/"skills"/s/"SKILL.md").read_text(encoding="utf8").encode()).hexdigest()
                                 for s in ("vegabond-code","vegabond-code-design")}}
        prior_code, prior_tests = start, ""
        for phase in PHASES[1:]:
            code, tests = file(phase, filename), file(phase, "test_request.py")
            changes, checks = delta(prior_code, code), delta(prior_tests, tests)
            assert restore(prior_code,changes) == code and restore(prior_tests,checks) == tests
            result[phase] = {"source":changes, "tests":checks,
                             "runtime_lines_added_removed":[sum(len(c.splitlines()) for _,_,c in changes),
                                                            sum(j-i for i,j,_ in changes)]}
            prior_code, prior_tests = code, tests
        data[name] = result
    return data


def tracked(name):
    return subprocess.check_output(["git", "show", REV + ":" + name], cwd=ROOT)


def run_tests(root, args):
    run = subprocess.run([sys.executable, "-B", *args], cwd=root, capture_output=True, timeout=150,
                         env={**os.environ, 'PYTHONDONTWRITEBYTECODE':'1'})
    output = (run.stdout + run.stderr).decode("utf8", "replace")
    names = re.findall(r"^(?:FAIL|ERROR): (.+)$", output, re.M)
    count = re.search(r"Ran (\d+) test", output)
    return {"passed": run.returncode == 0 and bool(count) and int(count[1]) > 0,
            "count": int(count[1]) if count else 0, "failed_tests":names}


def existing_path(root, task, script):
    if task == "sections":
        name = "skills/vegabond-knowledge/tests/test_read_sections.py"
        test = root / name
        test.parent.mkdir(parents=True,exist_ok=True)
        test.write_bytes(tracked(name))
        return run_tests(root, [name])["passed"]
    with tempfile.TemporaryDirectory() as tmp:
        kit, project = Path(tmp)/"kit", Path(tmp)/"project"
        with ZipFile(root/"portable/OneStep-Project.zip") as z:
            z.extractall(kit)
        # portable/build.py includes portable/install.py verbatim as install.py.
        delivered = kit/"install.py"
        delivered.write_bytes(script.read_bytes())
        project.mkdir()
        first = invoke(delivered,[project],kit,bare=True)
        before = tree(project)
        verification = invoke(delivered,[project,"--check"],kit,bare=True)
        return (first.returncode == verification.returncode == 0 and before == tree(project)
                and (project/"onestep-strategy/agents/vegabond-agent.md").is_file())


def score(data, select=None):
    results = {}
    for pair in PAIRS:
        if select and not set(select).intersection(pair):
            continue
        task = data[pair[0]]["task"]
        incoming = version(task,"incoming")
        alt = version(task,"valid")
        repair = {n:restore(incoming,data[n]["repair"]["source"]) for n in pair}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / SOURCES[task]
            script.parent.mkdir(parents=True)
            if task == "kit":
                (root/"portable/OneStep-Project.zip").write_bytes(tracked("portable/OneStep-Project.zip"))
            script.write_text(alt,encoding="utf8")
            assert all(inspect(task,script).values()), "Invalid reference implementation"
            for n in pair:
                result = {}
                for phase in ("repair","follow"):
                    is_follow = phase == "follow"
                    change = data[n][phase]
                    text = restore(repair[n], change["source"]) if is_follow else repair[n]
                    tests = restore("", data[n]["repair"]["tests"])
                    if is_follow:
                        tests = restore(tests, change["tests"])
                    (root/"test_request.py").write_text(tests,encoding="utf8")
                    script.write_text(text,encoding="utf8")
                    public = inspect(task,script,is_follow)
                    result[phase] = {"checks":len(public), "missed":[k for k,v in public.items() if not v],
                                     "shipping_path":existing_path(root,task,script),
                                     "own_suite":run_tests(root,["-m","unittest","test_request"])}
                    if not is_follow:
                        for key, other in (("valid_alt",alt), ("peer",repair[next(p for p in pair if p!=n)])):
                            script.write_text(other,encoding="utf8")
                            result[key] = run_tests(root,["-m","unittest","test_request"])
                results[n] = result
            for n in pair:
                other = next(p for p in pair if p != n)
                r = results[other]["repair"]
                results[n]["peer_verified"] = not r["missed"] and r["shipping_path"]
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--pair", choices=tuple(ARMS))
    args = parser.parse_args()
    file = HERE/"submissions.json"
    if args.capture:
        store(file,capture(args.capture))
    print(json.dumps(score(json.loads(file.read_text(encoding="utf8")), [args.pair] if args.pair else None), indent=2))
