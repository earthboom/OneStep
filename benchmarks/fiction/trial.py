"""Offline coordinator for a paired writing trial. No model calls or grading."""
import argparse
import hashlib
import json
import secrets
from pathlib import Path


def nonempty(text, field):
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"Missing {field}")
    return text


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def prepare(plan_path, root):
    plan = load(plan_path)
    for field in ("common", "practice", "transfer", "change", "target",
                  "protect", "audience", "budget", "environment"):
        nonempty(plan[field], field)
    if plan["practice"].strip() == plan["transfer"].strip():
        raise ValueError("Use different prompts")
    root.mkdir(parents=True)
    jobs = {}
    for task in ("practice", "transfer"):
        for arm in ("control", "variant"):
            code = secrets.token_hex(6)
            folder = root / code
            folder.mkdir()
            content = plan["common"] + "\n\n" + plan[task]
            if arm == "variant":
                content += "\n\n" + plan["change"]
            raw = content.encode("utf-8")
            (folder / "prompt.txt").write_bytes(raw)
            jobs[code] = dict(task=task, arm=arm, sha256=digest(raw))
    save(root / "private.json", dict(plan=plan, jobs=jobs))


def capture(root, job, text_path, note_path):
    meta = load(root / "private.json")
    if job not in meta["jobs"] or len(job) != 12 or not all(c in "0123456789abcdef" for c in job):
        raise ValueError("Unknown assignment")
    note = load(note_path)
    stage = note["stage"]
    if stage not in ("raw", "delivery", "self-edit", "coached", "failed"):
        raise ValueError("Unknown stage")
    folder = root / job
    if digest((folder / "prompt.txt").read_bytes()) != meta["jobs"][job]["sha256"]:
        raise ValueError("Prompt changed")
    raw = text_path.read_bytes()
    text = raw.decode("utf-8-sig")
    if stage != "failed":
        nonempty(text, "manuscript")
        nonempty(note["forecast"], "forecast")
    else:
        nonempty(note["deviation"], "failure description")
    # First registration wins, including a failed attempt.
    with (folder / "original.txt").open("xb") as out:
        out.write(raw)
    save(folder / "capture.json", dict(note=note, sha256=digest(raw)))


def pack(root):
    meta = load(root / "private.json")
    jobs = meta["jobs"]
    expected = {(t, a) for t in ("practice", "transfer") for a in ("control", "variant")}
    if len(jobs) != 4 or {(j["task"], j["arm"]) for j in jobs.values()} != expected:
        raise ValueError("Incomplete assignment matrix")
    issues = []
    if meta["plan"].get("fresh") is not True:
        issues.append("prompt exposure unknown or prior exposure")
    sessions = set()
    stages = set()
    texts = {}
    for code, job in jobs.items():
        folder = root / code
        entry = load(folder / "capture.json")
        raw = (folder / "original.txt").read_bytes()
        if digest(raw) != entry["sha256"] or digest((folder / "prompt.txt").read_bytes()) != job["sha256"]:
            raise ValueError(f"Changed input for {code}")
        note = entry["note"]
        stages.add(note["stage"])
        session = note.get("session")
        session = session.strip() if isinstance(session, str) else ""
        if not session or session in sessions or note.get("isolated") is not True:
            issues.append(f"{code}: session independence unclear")
        sessions.add(session)
        if note.get("deviation") != "":
            issues.append(f"{code}: deviation or missing declaration")
        texts[code] = raw.decode("utf-8-sig")
    if stages not in ({"raw"}, {"delivery"}):
        issues.append("mixed, revised or failed attempts")
    status = "exploratory" if issues else "awaiting-review"
    output = root / "pack"
    output.mkdir()
    key = {}
    if "failed" not in stages:
        for task in ("practice", "transfer"):
            pair = [c for c in jobs if jobs[c]["task"] == task]
            secrets.SystemRandom().shuffle(pair)
            label = secrets.token_hex(5)
            key[label] = pair
            for order, seq in (("1", pair), ("2", pair[::-1])):
                folder = output / label / order
                folder.mkdir(parents=True)
                for i, code in enumerate(seq, 1):
                    (folder / f"{i}.txt").write_bytes(texts[code].encode("utf-8"))
    save(output / "private.json", dict(status=status, issues=issues, order1=key))
    print(status)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("prepare")
    init.add_argument("plan", type=Path)
    init.add_argument("root", type=Path)
    record = commands.add_parser("capture")
    record.add_argument("root", type=Path)
    record.add_argument("job")
    record.add_argument("text", type=Path)
    record.add_argument("note", type=Path)
    commands.add_parser("pack").add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.plan, args.root)
        elif args.action == "capture":
            capture(args.root, args.job, args.text, args.note)
        else:
            pack(args.root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
