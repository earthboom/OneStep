"""Read-only reconciliation of a trusted external work queue, commits and target state."""
import hashlib
import json
import re

from work_evidence import WorkMismatch, string


METHOD = "GetNamedPipeClientProcessId"


def destination(trace):
    if not isinstance(trace, str) or not re.fullmatch("[0-9a-f]{32}", trace):
        raise ValueError("Invalid receiver trace")
    return f"received-{trace}.jsonl"


def encode_commit(row):
    return (json.dumps(row, sort_keys=True) + "\n").encode("ascii")


def verify_storage(root, spec, record):
    """Recheck the independent queue and retained output on every trusted audit."""
    import check_evidence as evidence
    proof = record.get("observation")
    if not isinstance(proof, dict) or not isinstance(proof.get("receiver"), dict):
        raise ValueError("Missing receiver evidence")
    source = spec["tasks"]["receiver"]
    queue = evidence.read(evidence.document(root, source), record["inputs"]["targets"][source])
    before = snapshot(proof.get("before"), "before", record["trace_id"])
    if before["tasks"] != queue:
        raise ValueError("Receiver assignments differ from queue")
    path = destination(record["trace_id"])
    actual = evidence.document(root, path)
    if actual != root / path or evidence.file_digest(actual) != proof["receiver"].get("sha256"):
        raise ValueError("Stored receiver output missing or changed")


def verify_receiver(proof, before, after, trace):
    receipt = proof.get("receiver")
    data = b"".join(map(encode_commit, after["commits"]))
    if (not isinstance(receipt, dict) or receipt.get("method") != METHOD
            or type(receipt.get("pid")) is not int or receipt["pid"] <= 0
            or receipt.get("path") != destination(trace)
            or receipt.get("sha256") != hashlib.sha256(data).hexdigest()
            or before["state"] or before["tasks"] != after["tasks"]
            or any(job["effects"] != {"out:" + key: {"result": True}}
                   for key, job in after["tasks"].items())):
        raise ValueError("Invalid receiver identity, assignment or output binding")
    if receipt.get("rejected") != []:
        raise ValueError("Receiver rejected an unassigned, duplicate or misattributed write")


def name(value):
    return string(value) and bool(value) and value.strip() == value


def validate(spec):
    if "receiver" in spec["tasks"]:
        source = spec["tasks"]["receiver"]
        if ("observer" in spec["tasks"] or not name(source)
                or not source.endswith(".json") or source not in spec["targets"]):
            raise ValueError("Use a receiver queue JSON target without a separate observer")
        return
    source = spec["tasks"]["observer"]
    if (not name(source) or not source.endswith(".py") or source not in spec["targets"]
            or source.casefold() == spec["tasks"]["oracle"].casefold()):
        raise ValueError("Declare a separate reviewed Python observer in targets")


def snapshot(data, phase, trace):
    if (not isinstance(data, dict) or set(data) != {"phase", "trace_id", "tasks", "commits", "state"}
            or data["phase"] != phase or data["trace_id"] != trace
            or not isinstance(data["tasks"], dict) or not isinstance(data["commits"], list)
            or not isinstance(data["state"], dict)
            or any(not name(k) or not string(v) for k, v in data["state"].items())):
        raise ValueError(f"Invalid {phase} observation")
    if phase == "before" and data["commits"]:
        raise ValueError("Current-run commits already present before launch")
    owned = set()
    for key, job in data["tasks"].items():
        if (not name(key) or not isinstance(job, dict)
                or set(job) != {"exe", "type", "input", "effects"}
                or not name(job["exe"]) or not name(job["type"]) or not string(job["input"])
                or not isinstance(job["effects"], dict)):
            raise ValueError(f"Invalid independent task definition: {key}")
        for target, value in job["effects"].items():
            if (not name(target) or target in owned
                    or not (value is None or string(value) or
                            (isinstance(value, dict) and set(value) == {"result"} and value["result"] is True))):
                raise ValueError(f"Invalid or shared effect target: {target}")
            owned.add(target)
    return data


def commits(after, trace):
    by_task = {}
    for item in after["commits"]:
        if (not isinstance(item, dict) or set(item) != {
                "id", "pid", "trace_id", "type", "input", "result", "targets"}
                or item["trace_id"] != trace or type(item["pid"]) is not int
                or not name(item["id"]) or item["id"] in by_task or not name(item["type"])
                or not string(item["input"]) or not string(item["result"])
                or not isinstance(item["targets"], list) or not all(map(name, item["targets"]))
                or len(set(item["targets"])) != len(item["targets"])):
            raise ValueError("Invalid, stale or duplicate external commit")
        by_task[item["id"]] = item
    return by_task


def reconcile(spec, record, processes, arguments, tasks):
    config = spec["tasks"]
    source = config.get("receiver", config.get("observer"))
    proof = record.get("observation")
    trace = record["trace_id"]
    if (not isinstance(proof, dict) or proof.get("source") != source
            or proof.get("sha256") != record["inputs"]["targets"][source]):
        raise ValueError("Missing or stale external observer evidence")
    before = snapshot(proof.get("before"), "before", trace)
    after = snapshot(proof.get("after"), "after", trace)
    if "receiver" in config:
        verify_receiver(proof, before, after, trace)
    elif "receiver" in proof:
        raise ValueError("Unexpected receiver attribution")
    plan = after["tasks"]
    if any(plan.get(key) != task for key, task in before["tasks"].items()):
        raise ValueError("Independent work queue removed or redefined tasks")
    committed = commits(after, trace)
    extra = (tasks.keys() | committed.keys()) - plan.keys()
    if extra:
        raise ValueError(f"Tasks outside the independent queue: {sorted(extra)}")
    missing = plan.keys() - committed.keys()
    if missing:
        raise ValueError(f"Missing external commits for {sorted(missing)}")

    old, new = before["state"], after["state"]
    changed = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
    for key, job in plan.items():
        receipt = committed[key]
        pid = receipt["pid"]
        if pid not in processes or processes[pid][0] != job["exe"]:
            raise ValueError(f"Task {key}: commit is not from the expected process")
        if any(receipt[k] != job[k] for k in ("type", "input")):
            raise WorkMismatch(f"Task {key}: commit differs from independent input")
        if set(receipt["targets"]) != job["effects"].keys():
            raise WorkMismatch(f"Task {key}: committed targets differ from assignment")
        if key in tasks:
            task = tasks[key]
            if any(task.get(k) != receipt[k] for k in ("pid", "type", "input", "result")):
                raise WorkMismatch(f"Task {key}: reported work differs from external commit")
            task["origin"] = "probe+observer"
        else:
            # Never invent a queue producer, argv or a checkpoint for an unreported task.
            task = tasks[key] = dict(task=key, type=job["type"], input=job["input"],
                                     result=receipt["result"], exe=job["exe"], pid=pid,
                                     parent_pid=processes[pid][1], producer_pid=None,
                                     argv=arguments.get(pid), origin="observer-only")
        if "receiver" in config:
            sink = proof["receiver"]
            task["writer"] = dict(method=METHOD, client_pid=pid, receiver_pid=sink["pid"],
                                  path=sink["path"], sha256=sink["sha256"])
        task["effects"] = []
        for target, expected in job["effects"].items():
            if target not in changed:
                raise ValueError(f"Task {key}: no observable change to {target}")
            if isinstance(expected, dict):
                expected = task["result"]  # Independently checked by the task oracle.
            if new.get(target) != expected:
                raise WorkMismatch(f"Task {key}: unexpected final state for {target}")
            changed.remove(target)
            operation = "create" if target not in old else "delete" if target not in new else "update"
            task["effects"].append(dict(target=target, operation=operation,
                                        before=old.get(target), after=new.get(target)))
    if changed:
        raise WorkMismatch(f"Unassigned external changes: {sorted(changed)}")
