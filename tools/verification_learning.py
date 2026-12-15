"""Bounded per-check observations for priority and cost, separate from successful evidence."""
from pathlib import Path
import re
from statistics import median

from code_risk import SUFFIXES
import semantic_risk
from requirement_readiness import digest


FORMAT = "onestep-learning-1"
WINDOW = 20
HASH = re.compile("[0-9a-f]{64}")


def identity(node, parents):
    # Keep the oracle and executable test fixed across provider revisions.
    files, test = node["files"], node["test"]
    callers = set(node["artifacts"].get("tests", []))
    if "build" in test:
        callers.update(edge["evidence"][-1]["path"] for edge in node["edges"])
        if not callers:
            callers.update(test["build"][1:])
    else:
        callers.add(test["run"][0])
    # A changed document, fixture or oracle must not turn a failure into a code recovery.
    fixed = {p: sha for p, sha in files.items() if p in callers or Path(p).suffix.lower() not in SUFFIXES}
    signature = digest([node["definition"], node["documents"], parents,
                        node.get("compiler"), sorted(files), fixed])
    return signature, digest(files)


def identities(current):
    contracts, keys = {}, {}
    for key in current["order"]:
        node = current["checks"][key]
        parents = {p: contracts[p] for p in node["depends_on"]}
        if "test" in node:
            keys[key] = identity(node, parents)
            contracts[key] = keys[key][0]
        else:
            contracts[key] = digest([node["definition"], node["documents"], parents])
    return keys


def valid_hash(value):
    return isinstance(value, str) and bool(HASH.fullmatch(value))


def validate(row):
    required = {"signature", "observations", "durations_ms", "pending"}
    if (not isinstance(row, dict) or not required <= row.keys()
            or row.keys() - required - {"last_inputs", "deferred", "profile", "sites"}
            or "last_inputs" in row and not valid_hash(row["last_inputs"])
            or type(row.get("deferred", 0)) is not int or row.get("deferred", 0) < 0):
        raise ValueError("Invalid learning row")
    observations, durations = row["observations"], row["durations_ms"]
    if (not valid_hash(row["signature"]) or not isinstance(observations, list) or len(observations) > WINDOW
            or not isinstance(durations, list) or len(durations) > 5
            or not all(type(v) is int and 0 < v <= 86400000 for v in durations)):
        raise ValueError("Invalid learning history")
    seen = set()
    for item in observations:
        if (not isinstance(item, dict) or set(item) != {"revision", "fixed_by"}
                or not valid_hash(item["revision"]) or item["revision"] in seen
                or item["fixed_by"] is not None and
                (not valid_hash(item["fixed_by"]) or item["fixed_by"] == item["revision"])):
            raise ValueError("Invalid learning observation")
        seen.add(item["revision"])
    pending = row["pending"]
    if pending is not None and (not valid_hash(pending) or pending in seen):
        raise ValueError("Invalid pending revision")
    semantic_risk.validate(row, valid_hash)


def load(data, current):
    if data is None:
        return {}
    if (data.get("format") != FORMAT or data.get("context") != current["context"]
            or not isinstance(data.get("checks"), dict) or not valid_hash(data.get("plan"))):
        raise ValueError("Incompatible learning file or execution context. Start a fresh history")
    compatible, keys = {}, identities(current)
    for key, row in data["checks"].items():
        validate(row)
        if key in keys and row["signature"] == keys[key][0]:
            compatible[key] = row
    return compatible


def adjust(task, row):
    # Newest observations carry most weight. Two virtual clean revisions temper small samples.
    observations = row["observations"]
    hits = [i for i, item in enumerate(observations, 1) if item["fixed_by"]]
    n = len(observations)
    base = task["weight"]
    factor = 1 + 2 * sum(hits) / (n * (n + 1) / 2 + 2 * n) if n else 1
    durations = row["durations_ms"]
    if durations and task["source"] != "declared":
        task.update(ms=round(median(durations)), source="learning")
    task.update(weight=round(base * factor, 4),
                learning=dict(base_weight=base, revisions=n, recoveries=len(hits),
                              pending=bool(row["pending"]), cost_samples=len(durations)))


def input_revisions(nodes, order):
    """Fingerprint actual staged inputs, including earlier checks behind declared dependencies."""
    revisions = {}
    for key in order:
        node = nodes[key]
        revisions[key] = digest([node["files"], {p: revisions[p] for p in node["depends_on"]}])
    return revisions


def explore(tasks, nodes, order, rows):
    """Rebalance only selected tasks. Never infer a failure from a delay or a new input."""
    inputs = input_revisions(nodes, order)
    oldest = {}
    for key, task in tasks.items():
        row = rows.get(key, {})
        past = task.get("learning", {})
        base = past.get("base_weight", task["weight"])
        n = past.get("revisions", 0)
        # Shrink sparse recovery estimates and bound the influence of even a long fault streak.
        recovery = min(0.5, (task["weight"] / base - 1) * n / (n + 3))
        revision = digest(nodes[key]["files"])
        known = any(item["revision"] == revision for item in row.get("observations", []))
        if not row:
            signal = "cold"
        elif row.get("last_inputs", inputs[key]) != inputs[key]:
            signal = "changed"
        elif not known and revision != row["pending"]:
            signal = "unseen"
        else:
            signal = "observed"
        novelty = 0 if signal == "observed" else 0.75 + 0.25 / (1 + n)
        delayed = row.get("deferred", 0)
        task["exploration"] = dict(base_weight=base, signal=signal, deferred=delayed,
                                   history_bonus=round(base * recovery, 4),
                                   input_bonus=round(base * novelty, 4), delay_bonus=0)
        task["weight"] = round(base * (1 + recovery + novelty), 4)
        if delayed >= 3:
            oldest[base] = max(oldest.get(base, (0, "")), (delayed, key))

    # Rotate an opportunity within each risk tier. Keep the existing cost and budget objective.
    for base, (_, key) in oldest.items():
        task = tasks[key]
        extra = task["exploration"]
        extra["delay_bonus"] = min(0.75 * base, round(2.75 * base - task["weight"], 4))
        task["weight"] = round(task["weight"] + extra["delay_bonus"], 4)


def behavioral_failure(row, error):
    if error == "baseline_failed":
        trials = row["confirmations"][-1]["trials"]
        sample = trials[0] if trials else {}
    else:
        sample = row.get("original", {})
    return bool(sample.get("run") and sample.get("mutant") is None
                and sample.get("result") in ("mismatch", "assertion"))


def update(row, revision, outcome, duration):
    observations = row["observations"]
    known = {item["revision"] for item in observations}
    if outcome == "candidate":
        if revision not in known:
            row["pending"] = revision
        else:
            row["pending"] = None
        return
    if outcome != "pass":
        return
    row["durations_ms"] = (row["durations_ms"] + [duration])[-5:]
    previous = row["pending"]
    row["pending"] = None
    if previous and previous != revision:
        observations.append(dict(revision=previous, fixed_by=revision))
    if revision in known:
        for item in observations:
            if item["revision"] == revision:
                item["fixed_by"] = None
    else:
        observations.append(dict(revision=revision, fixed_by=None))
    row["observations"] = observations[-WINDOW:]


def record(current, rows, summary, candidates, deferred):
    inputs = input_revisions(current["checks"], current["order"])
    keys = identities(current)
    profiles = semantic_risk.profiles(current)
    for key in summary["executed"]:
        signature, revision = keys[key]
        row = rows.setdefault(key, dict(signature=signature, observations=[], pending=None, durations_ms=[]))
        start, end = summary["timings_ms"][key]
        outcome = ("pass" if key not in summary["failed"] else
                   "candidate" if key in candidates else "excluded")
        row["last_inputs"] = inputs[key]
        row["deferred"] = row.get("deferred", 0) + 1 if key in deferred else 0
        update(row, revision, outcome, max(1, round(end-start)))
        semantic_risk.remember(row, profiles[key], revision, outcome)
        validate(row)
    return dict(format=FORMAT, plan=summary["plan"], context=current["context"], checks=rows)
