"""Reveal scored first answers only after the blind packet and ratings are locked."""
import hashlib
import practical_blind as blind
import report
import run


def audit(folder, plan_hash, lock_hash, arms):
    """Match the frozen rubric, projects and observed answers after the masked rating lock."""
    if run.digest(folder / "plan.json") != plan_hash or run.digest(folder / "locked.json") != lock_hash:
        raise ValueError("Plan or rating lock changed")
    plan, lock = (report.read(folder / n) for n in ("plan.json", "locked.json"))
    packet, key = (report.read(folder / n) for n in ("blind.json", "key.json"))
    if run.digest(folder / "blind.json") != lock["packet"]:
        raise ValueError("Packet changed")
    ratings = lock["ratings"]
    labels = {v: k for k, v in key.items()}
    expected = {(name, label, i+1) for name in plan["cases"] for label in arms
                for i in range(plan["repeats"])}
    trials = plan["trials"]
    if (set(packet) != set(key) or set(packet) != set(ratings) or len(packet) != len(expected)
            or len(trials) != len(expected) or set(labels) != {t["id"] for t in trials}
            or {(t["case"], t["arm"], t["repeat"]) for t in trials} != expected):
        raise ValueError("Incomplete pairing")
    rows = []
    for t in trials:
        label = labels[t["id"]]
        case = plan["cases"][t["case"]]
        path = folder / t["id"]
        metrics, answer = report.observe(path)
        prompt = case["request"] + blind.SCOPE
        inputs = {k: v.encode() for k, v in case["files"].items()}
        inputs["request.md"] = (prompt + "\n").encode()
        inputs.update(arms[t["arm"]])
        hashes = {n: hashlib.sha256(v).hexdigest() for n, v in inputs.items()}
        if (t["prompt"] != prompt or run.snapshot(path / "project") != hashes
                or hashes != t["files"] or packet[label] != dict(case=t["case"], answer=answer)):
            raise ValueError("Treatment, prompt or answer drift")
        rating = ratings[label]
        bits = rating["checks"]
        if (len(bits) != 6 or any(type(b) is not int or b not in (0, 1) for b in bits)
                or not rating["reason"].strip() or len(answer) > case["length"][1] and bits[-1]):
            raise ValueError("Invalid rating")
        rows.append(dict(label=label, case=t["case"], arm=t["arm"], repeat=t["repeat"],
                         answer=answer, metrics=metrics, score=sum(bits), ready=all(bits),
                         checks=bits, reason=rating["reason"], events=run.digest(path / "events.jsonl")))
    return rows
