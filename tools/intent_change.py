"""Bind reviewed changes to a current run and per-field reversal checks."""
import hashlib
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")


def validate(spec):
    rule = spec["intent_change"]
    required = {"latest", "previous", "current", "oracle", "changes"}
    if not isinstance(rule, dict) or set(rule) != required:
        raise ValueError("intent_change needs latest, previous, current, oracle and changes")
    if ("run" not in spec or "build" in spec or "mutations" in spec or "tasks" in spec
            or not isinstance(spec.get("request"), str) or not spec["request"].strip()):
        raise ValueError("Use a deterministic Python run and the latest request for intent_change")
    names = [rule[k] for k in required - {"changes"}]
    if (not all(isinstance(n, str) and n in spec["targets"] for n in names)
            or len(set(map(Path, names + [spec["run"][0]]))) != 5
            or len(set(map(Path, spec["targets"]))) != len(spec["targets"])
            or not rule["oracle"].endswith(".py") or spec["run"][1:] != [rule["current"]]):
        raise ValueError("Declare distinct targets and run the Python entry with the current JSON path")
    if not isinstance(rule["changes"], dict) or not rule["changes"]:
        raise ValueError("Declare each changed input")


def reverse(current, field, change):
    result = current.copy()
    if "before" in change:
        result[field] = change["before"]
    else:
        del result[field]
    return encode(result)


def bind(root, spec, targets, evidence):
    rule = spec["intent_change"]

    def load(name):
        path = rule[name]
        return evidence.read(evidence.document(root, path), targets[path])

    latest = evidence.document(root, rule["latest"]).read_bytes()
    if sha(latest) != targets[rule["latest"]] or latest.decode("utf-8-sig").strip() != spec["request"].strip():
        raise ValueError("Latest request differs from the reviewed request")
    if targets[rule["oracle"]] == targets[spec["run"][0]]:
        raise ValueError("Use a separate implementation for independent verification")
    old, new = load("previous"), load("current")
    fields = {k for k in old.keys() | new.keys()
              if k not in old or k not in new or encode(old[k]) != encode(new[k])}
    if fields != rule["changes"].keys():
        raise ValueError("Changed inputs do not match the review: " +
                         ", ".join(sorted(fields ^ rule["changes"].keys())))
    probes = []
    for field in sorted(fields):
        change = rule["changes"][field]
        values = {key: obj[field] for key, obj in (("before", old), ("after", new)) if field in obj}
        if (not isinstance(change, dict) or set(change) != values.keys() | {"quote", "reverted"}
                or any(encode(change[k]) != encode(v) for k, v in values.items())):
            raise ValueError("Incorrect before/after for " + field)
        if not evidence.text(change["quote"]) or change["quote"] not in spec["request"]:
            raise ValueError("Missing current request excerpt for " + field)
        expected = change["reverted"]
        if not evidence.text(expected) or expected.strip() == spec["expected"].strip():
            raise ValueError("Provide a distinguishing case for " + field)
        probes.append(dict(field=field, sha256=sha(reverse(new, field, change)), expected=expected))
    return dict(tool=evidence.file_digest(Path(__file__)), probes=probes,
                excluded=[rule["oracle"], rule["previous"], rule["latest"]])


def scenarios(spec, record):
    inputs = record["inputs"]
    rule = spec["intent_change"]
    current = rule["current"]
    base = inputs["targets"]
    for probe in [None, *inputs["intent_change"]["probes"]]:
        for role in (("oracle",) if probe is None else ("work", "oracle")):
            argv = spec["run"] if role == "work" else [rule["oracle"], current]
            selected = (set(base) - set(inputs["intent_change"]["excluded"]) if role == "work" else set(argv))
            files = {name: base[name] for name in selected}
            if probe:
                files[current] = probe["sha256"]
            yield dict(parent=record["id"], role=role, field=probe["field"] if probe else None,
                       targets=files, argv=argv), probe["expected"] if probe else spec["expected"]


def collect(root, spec, record, execute, evidence):
    rule = spec["intent_change"]
    current = rule["current"]
    targets = record["inputs"]["targets"]
    data = evidence.read(evidence.document(root, current), targets[current])
    runs = record["intent_runs"] = []
    for binding, _ in scenarios(spec, record):
        field = binding["field"]
        replacement = reverse(data, field, rule["changes"][field]) if field is not None else None
        runs.append(execute(binding, current, replacement))


def verify(spec, record, evidence):
    if "intent_change" not in spec:
        if "intent_runs" in record:
            raise ValueError("Unexpected revision evidence")
        return
    trials = record.get("intent_runs")
    if not evidence.text(record.get("id")):
        raise ValueError("Missing revision run ID")
    expected = list(scenarios(spec, record))
    if not isinstance(trials, list) or len(trials) != len(expected):
        raise ValueError("Missing current or reversal evidence")
    seen = {record["id"]}
    issues = []

    def check(run, role, field, wanted):
        where = role + (" current" if field is None else " reverting " + field)
        value = run.get("stdout")
        if type(run.get("exit")) is not int or run["exit"] or not evidence.text(value):
            issues.append(where + " did not complete")
            return
        observed = value.strip()
        if role == "work" and "control" in spec:
            try:
                pair = json.loads(observed, object_pairs_hook=evidence.unique)
                observed = pair.get("primary") if isinstance(pair, dict) else None
            except ValueError:
                observed = None
        if observed != wanted:
            issues.append(where + " disagrees with the reviewed result")

    check(record, "work", None, spec["expected"])
    for run, (binding, wanted) in zip(trials, expected):
        if (not isinstance(run, dict) or not evidence.text(run.get("id")) or run["id"] in seen
                or run.get("inputs") != binding or not record.get("interpreter_sha256")
                or run.get("interpreter_sha256") != record["interpreter_sha256"]):
            raise ValueError("Stale, duplicated or misbound revision evidence")
        seen.add(run["id"])
        check(run, binding["role"], binding["field"], wanted)
    if issues:
        raise ValueError("Intent mismatch: " + " / ".join(issues))
