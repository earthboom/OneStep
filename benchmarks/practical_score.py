"""Rate anonymized practical answers first. Reveal treatment and usage only once locked."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import practical_blind as blind
import report
import run

PROBES = run.HERE / "practical_probes.py"
CODE = {"dispatch", "snapshot"}


def save_once(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")


def source(answer):
    fenced = re.fullmatch(r"```(?:python|py)?\s*\n(.*)\n```", answer.strip(), re.S)
    return fenced.group(1) if fenced else answer


def probes(folder, packet):
    # Explicit opt-in only. Review each masked code answer before this step.
    results = {}
    for label, item in packet.items():
        if item["case"] not in CODE:
            continue
        if not re.fullmatch("[0-9a-f]{10}", label):
            raise ValueError("Unsafe label")
        target = folder / "probes" / label
        target.mkdir(parents=True, exist_ok=True)
        path = target / "submission.py"
        path.write_bytes(source(item["answer"]).encode("utf-8"))
        command = run.LAUNCH + ["sandbox", "-c", 'sandbox_mode="read-only"', "--",
                                sys.executable, "-I", "-S", "-B", str(PROBES),
                                item["case"], str(path)]
        result = subprocess.run(command, cwd=target, capture_output=True, timeout=60, check=True)
        verdict = json.loads(result.stdout)
        if not bits(verdict, 5):
            raise ValueError("Unexpected test output")
        results[label] = dict(checks=verdict, sha256=run.digest(path))
    save_once(folder / "probes.json", dict(runner=run.digest(PROBES), results=results))
    return results


def bits(values, size):
    return isinstance(values, list) and len(values) == size and all(
        type(x) is int and x in (0, 1) for x in values)


def validate_ratings(packet, ratings, probes_data):
    cases = {c["id"]: c for c in report.read(blind.CASES)}
    if set(ratings) != set(packet):
        raise ValueError("Rate every label exactly once")
    if probes_data["runner"] != run.digest(PROBES) or set(probes_data["results"]) != {
            label for label, r in packet.items() if r["case"] in CODE}:
        raise ValueError("Invalid probe set")
    for label, item in packet.items():
        score = ratings[label]
        values = score["checks"]
        if (not bits(values, 6) or type(score["repair"]) is not int
                or not 0 <= score["repair"] <= 3 or not score["reason"].strip()
                or (not all(values) and not score["repair"])):
            raise ValueError(f"Missing or invalid rating for {label}")
        name, text = item["case"], item["answer"]
        low, high = cases[name]["length"]
        if high and not low <= len(text) <= high and values[-1]:
            raise ValueError(f"Length outside bounds for {label}")
        if name in CODE:
            probe = probes_data["results"][label]
            if (probe["checks"] != values[:5] or probe["sha256"] !=
                    hashlib.sha256(source(text).encode("utf-8")).hexdigest()
                    or (values[-1] and source(text) != text)):
                raise ValueError(f"Code rating differs from probe for {label}")


def lock(folder, packet, ratings):
    tests = report.read(folder / "probes.json")
    validate_ratings(packet, ratings, tests)
    record = dict(packet=run.digest(folder / "blind.json"), probes=run.digest(folder / "probes.json"),
                  ratings=ratings)
    save_once(folder / "locked.json", record)
    return run.digest(folder / "locked.json")


def audit(folder, plan_hash, lock_hash):
    if run.digest(folder / "plan.json") != plan_hash or run.digest(folder / "locked.json") != lock_hash:
        raise ValueError("Plan or ratings changed")
    plan = report.read(folder / "plan.json")
    blind.validate(plan)
    for key, path in [("source", blind.CASES), ("runner", Path(blind.__file__)),
                      ("base", run.HERE / "run.py"), ("observer", run.HERE / "report.py"),
                      ("launcher", run.ROOT / "tools/codex_cli.py")]:
        if plan[key] != run.digest(path):
            raise ValueError(f"Changed {key}")
    key = report.read(folder / "key.json")
    packet = report.read(folder / "blind.json")
    locked = report.read(folder / "locked.json")
    ratings = locked["ratings"]
    if (locked["packet"] != run.digest(folder / "blind.json")
            or locked["probes"] != run.digest(folder / "probes.json")
            or set(key) != set(packet) or len(key) != len(plan["trials"])
            or set(key.values()) != {t["id"] for t in plan["trials"]}):
        raise ValueError("Incomplete or altered blind packet")
    tests = report.read(folder / "probes.json")
    validate_ratings(packet, ratings, tests)
    cases = {c["id"]: c for c in report.read(blind.CASES)}
    rules = blind.guidance(plan["commit"])
    rows = []
    for i, trial in enumerate(plan["trials"]):
        name, arm = trial["case"], trial["arm"]
        f = folder / trial["id"]
        label = next(k for k, v in key.items() if v == trial["id"])
        metrics, answer = report.observe(f)
        if packet[label] != dict(case=name, answer=answer):
            raise ValueError("Wrong label or answer")
        expected = {k: v.encode() for k, v in cases[name]["files"].items()}
        expected["request.md"] = (trial["prompt"] + "\n").encode()
        if arm == "B":
            expected.update(rules)
            for store in ("knowledge", "records"):
                expected[store + "/index.md"] = b"# Synthetic domains\n\n"
        hashes = {n: hashlib.sha256(data).hexdigest() for n, data in expected.items()}
        if trial["files"] != hashes or run.snapshot(f / "project") != hashes:
            raise ValueError("Treatment or project drift")
        with (f / "events.jsonl").open(encoding="utf-8-sig") as stream:
            outputs = [e["item"]["aggregated_output"] for e in map(json.loads, stream)
                       if e["type"] == "item.completed" and e["item"]["type"] == "command_execution"]
        observed = [" ".join(o.split()) for o in outputs]
        reads = {guide: sum(" ".join(rules[guide].decode().split()) in o for o in observed)
                 for guide in ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md")}
        if arm == "A" and any(reads.values()):
            raise ValueError("OneStep output in control")
        rating = ratings[label]
        rows.append(dict(label=label, case=name, arm=arm, first=i % 2 == 0,
                         answer=answer, metrics=metrics, reads=reads, length=len(answer),
                         answer_sha256=run.digest(f / "answer.txt"),
                         events_sha256=run.digest(f / "events.jsonl"),
                         score=sum(rating["checks"]), **rating))
    return dict(plan_sha256=plan_hash, lock_sha256=lock_hash, probes=tests,
                source=plan["source"], commit=plan["commit"], cli=plan["cli"],
                model=plan["model"], protocol=plan["protocol"], packet_sha256=locked["packet"],
                scorer=run.digest(Path(__file__)), summary=summarize(rows), answers=rows)


def summarize(rows):
    out = {}
    for arm in "AB":
        group = [r for r in rows if r["arm"] == arm]
        total = {k: round(sum(r["metrics"][k] for r in group), 3)
                 for k in ("input", "cached", "uncached", "output", "seconds", "commands", "nonzero")}
        total.update(score=sum(r["score"] for r in group), possible=6 * len(group),
                     ready=sum(r["repair"] == 0 for r in group),
                     repair_counts=[sum(r["repair"] == i for r in group) for i in range(4)])
        out[arm] = total
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("probe-reviewed-code")
    sub.add_parser("lock")
    show = sub.add_parser("reveal")
    show.add_argument("plan_hash")
    show.add_argument("lock_hash")
    args = parser.parse_args()
    folder = args.folder.resolve()
    packet = report.read(folder / "blind.json")
    if args.action == "probe-reviewed-code":
        print(probes(folder, packet))
    elif args.action == "lock":
        print(lock(folder, packet, report.read(folder / "ratings.json")))
    else:
        data = audit(folder, args.plan_hash, args.lock_hash)
        save_once(folder / "result.json", data)
        print(data["summary"])


if __name__ == "__main__":
    main()
