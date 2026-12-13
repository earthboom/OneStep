"""Read-only correlation of runtime task creation, consumption and completion."""
import hashlib
import json

import effect_evidence
from work_evidence import WorkMismatch, string


def identifier(value):
    return string(value) and bool(value) and value.strip() == value


def validate(spec):
    config = spec["tasks"]
    if (not isinstance(config, dict) or set(config) - {
            "oracle", "min", "max", "required", "observer", "receiver", "processing"}
            or spec.get("build", [None])[0] not in ("cl.exe", "csc.exe", "dotnet.exe")):
        raise ValueError("Runtime tasks need an MSVC or C# build and a task contract")
    source = config.get("oracle")
    if not identifier(source) or not source.endswith(".py") or source not in spec["targets"]:
        raise ValueError("Declare a reviewed Python task oracle in targets")
    if "observer" in config or "receiver" in config:
        effect_evidence.validate(spec)
    if "processing" in config:
        import processing_evidence
        processing_evidence.validate(spec)
    low, high = config.get("min", 1), config.get("max")
    required = config.get("required", [])
    if (type(low) is not int or low < 0 or ("max" in config and (type(high) is not int or high < low))
            or not isinstance(required, list) or not all(map(identifier, required))
            or len(set(required)) != len(required) or (high is not None and len(required) > high)):
        raise ValueError("Invalid runtime task bounds or required IDs")


def correlate(spec, record):
    """One run-wide ID per task. An active task belongs to exactly one consumer."""
    if not identifier(record.get("id")):
        raise ValueError("Missing task run ID")
    root = record["image"]["pid"]
    arguments = {root: spec["run"][1:]}
    for event in record.get("work_events", []):
        if event["kind"] == "begin":
            arguments[event["pid"]] = event["argv"]
    processes = {root: (spec["run"][0], None)}
    for child in record["children"].values():
        processes[child["image"]["pid"]] = child["exe"], child["parent_pid"]
    events = record.get("task_events", [])
    if not isinstance(events, list):
        raise ValueError("Invalid runtime task events")
    tasks = {}
    for event in events:
        if not isinstance(event, dict) or event.get("trace_id") != record["trace_id"]:
            raise ValueError("Unbound runtime task event")
        pid, key, kind = event.get("pid"), event.get("id"), event.get("kind")
        if type(pid) is not int or pid not in processes or not identifier(key):
            raise ValueError("Invalid runtime task ID or process")
        exe, parent = processes[pid]
        if kind in ("queue", "start"):
            if not identifier(event.get("type")) or not string(event.get("input")):
                raise ValueError(f"Task {key}: missing type or input")
        if kind == "queue":
            if key in tasks or not identifier(event.get("exe")):
                raise ValueError(f"Task {key}: duplicate or invalid assignment")
            tasks[key] = dict(task=key, type=event["type"], input=event["input"],
                              producer_pid=pid, exe=event["exe"])
            continue
        if key not in tasks:
            raise ValueError(f"Task {key}: missing prior assignment")
        task = tasks[key]
        if kind == "start":
            argv = event.get("argv")
            if ("pid" in task or exe != task["exe"] or task["producer_pid"] not in (pid, parent)
                    or not isinstance(argv, list) or not all(map(string, argv))):
                raise ValueError(f"Task {key}: invalid or repeated consumer")
            if (event["type"], event["input"]) != (task["type"], task["input"]):
                raise WorkMismatch(f"Task {key}: received type or input differs from assignment")
            if arguments.setdefault(pid, argv) != argv:
                raise WorkMismatch(f"Task {key}: inconsistent process arguments")
            task.update(pid=pid, parent_pid=parent, argv=argv)
        elif kind == "finish":
            if task.get("pid") != pid or "result" in task or not string(event.get("value")):
                raise ValueError(f"Task {key}: invalid, premature or duplicate completion")
            task["result"] = event["value"]
        else:
            raise ValueError("Unknown runtime task event")
    config = spec["tasks"]
    for key, task in tasks.items():
        if "result" not in task:
            raise ValueError(f"Task {key}: missing start or completion")
    if "observer" in config or "receiver" in config:
        effect_evidence.reconcile(spec, record, processes, arguments, tasks)
    elif "observation" in record:
        raise ValueError("Unexpected external observation")
    if (len(tasks) < config.get("min", 1) or len(tasks) > config.get("max", len(tasks))
            or not set(config.get("required", [])) <= tasks.keys()):
        raise ValueError("Runtime task coverage outside contract")
    return tasks


def requests(tasks):
    """The oracle receives no actual answers, PIDs, queue order or file paths."""
    data = {k: {"type": v["type"], "input": v["input"]} for k, v in tasks.items()}
    return json.dumps(data, sort_keys=True).encode("utf-8")


def binding(spec, record, data):
    name = spec["tasks"]["oracle"]
    result = dict(oracle=name, sha256=record["inputs"]["targets"][name],
                  request_sha256=hashlib.sha256(data).hexdigest(),
                  trace_id=record["trace_id"], run_id=record["id"])
    if "observer" in spec["tasks"] or "receiver" in spec["tasks"]:
        proof = json.dumps(record["observation"], sort_keys=True).encode("utf-8")
        result["observation_sha256"] = hashlib.sha256(proof).hexdigest()
    return result


def verify(spec, record):
    tasks = correlate(spec, record)
    receipt = record.get("task_oracle")
    expected = binding(spec, record, requests(tasks))
    if (not isinstance(receipt, dict) or receipt.get("binding") != expected
            or type(receipt.get("exit")) is not int or receipt["exit"] != 0):
        raise ValueError("Missing, stale or unsuccessful task oracle")
    answers = receipt.get("answers")
    if not isinstance(answers, dict) or answers.keys() != tasks.keys():
        raise ValueError("Oracle did not cover exactly the assigned tasks")
    for key, task in tasks.items():
        if not string(answers[key]):
            raise ValueError(f"Task {key}: no independent expectation for type {task['type']}")
        if task["result"] != answers[key]:
            raise WorkMismatch(f"Task {key}: result differs from independent expectation")
        task["expected"] = answers[key]
    return list(tasks.values())
