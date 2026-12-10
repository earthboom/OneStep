"""Replay the follow-up submissions and independently test each branch of the stopping rule."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import tempfile

from followup_inputs import DONORS, RUNS, inputs
from material import REV, SOURCES
from oracle import inspect
from replay import HERE, delta, restore, run_tests, store


def suite(task, source, tests):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        path = work / SOURCES[task]
        path.parent.mkdir(parents=True)
        path.write_text(source, encoding="utf8")
        (work/"test_request.py").write_text(tests,encoding="utf8")
        return run_tests(work, ["-m", "unittest", "test_request"])


def calibrate(case):
    task, coverage = case
    _, good, bad, tests = inputs(task, coverage)
    baseline = suite(task, good, tests)
    alternative = suite(task, bad, tests)
    if not baseline["passed"] or alternative["passed"] != (coverage == "gap"):
        raise ValueError((case, baseline, alternative))
    return task+"."+coverage, {"valid":baseline, "fault":alternative}


def capture(folder, names=None):
    data = {}
    for name,(task,coverage,policy) in RUNS.items():
        if names is not None and name not in names:
            continue
        base = folder/name
        events = [json.loads(l) for l in (base/"events.jsonl").read_text(encoding="utf8").splitlines()]
        for event in events:
            if "output" in event:
                output = event.pop("output")
                count = re.search(r"Ran (\d+) test", output)
                event["test_count"] = int(count[1]) if count else None
                event["failed_tests_in_tail"] = [name.strip() for name in re.findall(r"^(?:FAIL|ERROR): (.+)$", output, re.M)]
        assert events[0]["event"] == "start" and events[-1]["event"] == "end"
        assert len([e for e in events if e["event"] in ("start","end")]) == 2
        start, _, _, tests = inputs(task,coverage)
        delivered = (base/SOURCES[task]).read_text(encoding="utf-8-sig")
        authored = (base/"test_request.py").read_text(encoding="utf-8-sig")
        data[name] = {"task":task,"coverage":coverage,"policy":policy,"events":events,
                      "seconds":round((events[-1]["ns"]-events[0]["ns"])/1e9,3),
                      "source_delta":delta(start,delivered),"test_delta":delta(tests,authored),
                      "skill_sha256_lf":{s:hashlib.sha256((base/"skills"/s/"SKILL.md").read_text(encoding="utf8").encode()).hexdigest()
                                         for s in ("vegabond-code","vegabond-code-design")}}
    return data


def score(item):
    name,row = item
    task, coverage = row["task"], row["coverage"]
    start, good, bad, original_tests = inputs(task,coverage)
    code = restore(start,row["source_delta"])
    tests = restore(original_tests,row["test_delta"])
    with tempfile.TemporaryDirectory() as temp:
        script = Path(temp)/Path(SOURCES[task]).name
        script.write_text(code,encoding="utf8")
        checks = inspect(task,script,follow=True)
    result = {"seconds":row["seconds"],
              "alternative_runs":[e["rc"] for e in row["events"] if e["event"] == "alternative"],
              "tests_changed":bool(row["test_delta"]),
              "contract_checks":len(checks),"violations":[key for key,v in checks.items() if not v],
              "own":suite(task,code,tests),"valid":suite(task,good,tests),"fault":suite(task,bad,tests)}
    return name,result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--capture", type=Path)
    cli.add_argument("--calibrate", action="store_true")
    args = cli.parse_args()
    with ThreadPoolExecutor(max_workers=2) as pool:
        if args.calibrate:
            cases = sorted({(t,c) for t,c,_ in RUNS.values()})
            print(json.dumps(dict(pool.map(calibrate,cases)),indent=2))
        else:
            source = HERE/"followup-submissions.json"
            if args.capture:
                store(source,capture(args.capture))
            data = json.loads(source.read_text(encoding="utf8"))
            print(json.dumps(dict(pool.map(score,data.items())),indent=2))
