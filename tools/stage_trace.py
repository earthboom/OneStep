"""Compare plan and design decisions to reviewed clauses and replay their observable cases."""
import argparse
import copy
from decimal import Decimal
import hashlib
import json
import sys
from pathlib import Path

import derive_semantics
import intent_review as intent


class HandoffError(ValueError):
    def __init__(self, phase, step, reason):
        super().__init__(f"stage_trace {phase} (return to {step}): {reason}")
        self.phase = phase
        self.step = step


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def outcomes(spec, evidence):
    values = json.loads(spec["expected"], object_pairs_hook=evidence.unique)
    if not isinstance(values, dict) or encode(values) != spec["expected"]:
        raise ValueError("Use a canonical JSON object for expected (json.dumps with sort_keys=True)")
    return values


def requirements(spec):
    review = spec.get("_intent_review")
    if not review:
        raise ValueError("stage_trace requires intent_review")
    raw = spec["intent_review"]
    items = {k: (item["claim"], item["check"]) for k, item in raw["items"].items()
             if k in review["active"] or item["kind"] == "withdraw"}
    for n, contract in enumerate(raw.get("assumptions", []), 1):
        items[f"contract.{n}"] = contract["quote"], contract["check"]
    return items


def same_keys(actual, required):
    if not isinstance(actual, dict):
        raise ValueError("Expected an object keyed by obligation ID")
    missing = sorted(required.keys() - actual.keys())
    extra = sorted(actual.keys() - required.keys())
    if missing or extra:
        raise ValueError(f"missing {missing}, unsupported {extra}")


def check_cases(key, claim, inputs, wanted):
    if (not isinstance(inputs, list) or len(inputs) < 2 or not isinstance(wanted, list)
            or len(wanted) != len(inputs) or len(set(map(encode, inputs))) != len(inputs)
            or len(set(map(encode, wanted))) < 2):
        raise ValueError(f"{key} needs distinct inputs and distinguishing outcomes")
    bound = intent.bound(claim)
    if not bound:
        return
    _, op, number = bound
    if not all(type(x) in (int, float) for x in inputs):
        raise ValueError(f"{key} needs numeric inputs for the scalar rule")
    observed = {Decimal(str(x)) for x in inputs}
    if number not in observed or min(observed) >= number or max(observed) <= number:
        raise ValueError(f"{key} needs the boundary and observations on both sides")
    if number == int(number):
        n = int(number)
        farther = min(observed) < n - 1 if op.startswith("<") else max(observed) > n + 1
        if not {n - 1, n + 1}.issubset(observed) or not farther:
            raise ValueError(f"{key} needs adjacent boundary probes and a farther input")
    correct = [intent.satisfies(x, op, number) for x in inputs]
    if encode(correct) != encode(wanted):
        raise ValueError(f"{key} outcomes disagree with the source rule")


def substitute(value, path, replacement):
    """Replace exactly one JSON leaf without creating missing fields."""
    if not isinstance(path, list):
        raise ValueError("path must be a list")
    result = copy.deepcopy(value)
    node = result
    for part in path:
        if not ((isinstance(node, list) and type(part) is int and 0 <= part < len(node))
                or (isinstance(node, dict) and isinstance(part, str) and part in node)):
            raise ValueError(f"invalid path {path}")
        parent, node = node, node[part]
    if isinstance(node, (dict, list)) or isinstance(replacement, (dict, list)):
        raise ValueError("substitute a scalar leaf")
    if not path:
        return replacement
    parent[path[-1]] = replacement
    return result


def challenges(spec, inputs, wanted, derived=None):
    """Derive fresh inputs and predictions from reviewed rules, never from the program."""
    rules = spec["stage_trace"]["semantics"]
    if not isinstance(rules, dict) or not rules or rules.keys() - inputs.keys():
        raise ValueError("semantics requires active obligation IDs")
    probes = {}
    obligations = requirements(spec)
    for key, groups in rules.items():
        if isinstance(groups, dict):
            claim = obligations[key][0]
            try:
                _, _, groups = derive_semantics.derive(claim, groups, inputs[key], wanted[key])
            except ValueError as exc:
                raise ValueError(f"{key} automatic derivation: {exc}") from exc
            if derived is not None:
                derived[key] = dict(claim=claim, groups=groups)
        if not isinstance(groups, list) or not groups:
            raise ValueError(f"{key} needs semantic probes")
        seen = set(map(encode, inputs[key]))
        probes[key] = []
        for group in groups:
            if not isinstance(group, dict) or set(group) != {"case", "path", "same", "contrast", "expected"}:
                raise ValueError(f"{key} needs case, path, same, contrast and expected")
            case = group["case"]
            if type(case) is not int or not 1 <= case <= len(inputs[key]):
                raise ValueError(f"{key} invalid anchor case")
            base, expected = inputs[key][case - 1], wanted[key][case - 1]
            if encode(group["expected"]) == encode(expected):
                raise ValueError(f"{key} case {case} contrast must change the result")
            for role, prediction in (("same", expected), ("contrast", group["expected"])):
                example = substitute(base, group["path"], group[role])
                fingerprint = encode(example)
                if fingerprint in seen:
                    raise ValueError(f"{key} case {case} needs a fresh {role} input")
                seen.add(fingerprint)
                probes[key].append(dict(anchor=case, relation=role, path=group["path"],
                                        value=group[role], input=example, expected=prediction))
        check_cases(key, obligations[key][0], inputs[key] + [p["input"] for p in probes[key]],
                    wanted[key] + [p["expected"] for p in probes[key]])
    return probes


def expanded(data, probes, field):
    return {k: rows + [p[field] for p in probes.get(k, [])] for k, rows in data.items()}


def check_stage(stage, data, basis, obligations, expected, targets):
    same_keys(data, {"basis": None, "items": None})
    if data["basis"] != basis:
        raise ValueError(f"stale {stage} basis, review the previous stage again")
    same_keys(data["items"], obligations)
    fields = {"rule", "check", "outcomes", "decision"}
    if stage == "design":
        fields.add("handler")
    for key, (claim, check) in obligations.items():
        item = data["items"][key]
        if (not isinstance(item, dict) or set(item) != fields
                or not intent.text(item["decision"])):
            raise ValueError(f"{key} needs {sorted(fields)}")
        if stage == "design":
            handler = item["handler"]
            if not intent.text(handler) or handler.count(":") != 1:
                raise ValueError(f"{key} needs a file.py:function handler")
            name, function = handler.split(":")
            if name not in targets or not name.endswith(".py") or not all(
                    part.isidentifier() for part in function.split(".")):
                raise ValueError(f"{key} needs a handler in a Python target")
        if item["rule"] != claim or item["check"] != check:
            raise ValueError(f"{key} changed rule or check")
        if encode(item["outcomes"]) != encode(expected[key]):
            raise ValueError(f"{key} changed expected behavior")
        decision = item["decision"]
        if intent.restrictions(decision) - intent.restrictions(claim + " / " + check):
            raise ValueError(f"{key} unsupported restriction in decision")
        limit = intent.bound(decision)
        if limit != intent.bound(claim):
            raise ValueError(f"{key} scalar decision differs from rule")


def inspect(root, spec, evidence, through="design"):
    phase, step = "requirements", 2
    try:
        rule = spec.get("stage_trace")
        if not isinstance(rule, dict) or set(rule) - {"semantics"} != {"plan", "design", "inputs"}:
            raise ValueError("stage_trace needs plan, design and inputs paths")
        paths = [rule[name] for name in ("inputs", "plan", "design")]
        if (not all(intent.text(v) for v in paths) or len(set(map(Path, paths))) != 3
                or "run" not in spec or any(k in spec for k in ("build", "mutations", "intent_change", "tasks"))
                or spec["run"][1:] != [rule["inputs"]] or rule["inputs"] not in spec["targets"]
                or Path(spec["run"][0]) == Path(rule["inputs"])):
            raise ValueError("Use distinct documents and a deterministic Python run with the inputs target")
        obligations = requirements(spec)
        path = evidence.document(root, rule["inputs"])
        inputs_hash = evidence.file_digest(path)
        inputs = evidence.read(path, inputs_hash)
        wanted = outcomes(spec, evidence)
        same_keys(inputs, obligations)
        same_keys(wanted, obligations)
        for key, (claim, _) in obligations.items():
            check_cases(key, claim, inputs[key], wanted[key])
        review = spec["_intent_review"]
        private = set(map(Path, review["sources"])) | {Path(rule["plan"]), Path(rule["design"])}
        if private.intersection(map(Path, spec["targets"])) or len(private) != len(review["sources"]) + 2:
            raise ValueError("Keep request, contract, plan and design separate from runtime targets")
        basis = sha(encode(dict(review=review, source=spec["intent_review"], inputs=inputs_hash,
                                expected=wanted, check=spec["check"], control=spec.get("control"),
                                run=spec["run"], targets=spec["targets"])).encode())
        probes, derived = {}, {}
        if "semantics" in rule:
            probes = challenges(spec, inputs, wanted, derived)
            basis = sha(encode([basis, rule["semantics"], probes]).encode())
        result = dict(requirements=basis, inputs=inputs_hash, ids=sorted(obligations),
                      tool=evidence.file_digest(Path(__file__)))
        if derived:
            result["derived"] = derived
            result["derivation_tool"] = evidence.file_digest(Path(derive_semantics.__file__))
        if probes:
            result["semantics"] = {k: len(v) for k, v in probes.items()}
        for stage, return_to in (("plan", 3), ("design", 5)):
            if phase == through:
                break
            phase, step = stage, return_to
            path = evidence.document(root, rule[stage])
            digest = evidence.file_digest(path)
            data = evidence.read(path, digest)
            check_stage(stage, data, basis, obligations, wanted, spec["targets"])
            if stage == "design":
                result["handlers"] = {k: v["handler"] for k, v in data["items"].items()}
            result[stage] = digest
            basis = digest
        return result
    except (OSError, ValueError) as exc:
        raise HandoffError(phase, step, exc) from exc


def bind(root, spec, evidence):
    if "stage_trace" in spec:
        spec["_stage_trace"] = inspect(root, spec, evidence)


def binding(root, spec, targets, evidence):
    trace = spec["_stage_trace"]
    rule = spec["stage_trace"]
    if targets[rule["inputs"]] != trace["inputs"]:
        raise ValueError("Stage inputs changed during verification")
    for stage in ("plan", "design"):
        if evidence.file_digest(evidence.document(root, rule[stage])) != trace[stage]:
            raise ValueError(f"Stage {stage} changed during verification")
    return trace

def attach(root, spec, inputs, evidence):
    """Extend existing coverage points without changing the Git-derived coverage plan."""
    if "_stage_trace" not in spec:
        return
    coverage = evidence.coverage
    trace = copy.deepcopy(inputs.get("trace")) or dict(
        python=sys.version, probe=evidence.file_digest(coverage.PROBE), files={})
    resolved, cache = {}, {}
    for key, handler in spec["_stage_trace"]["handlers"].items():
        name, function = handler.split(":")
        if name not in cache:
            path = evidence.document(root, name)
            module = compile(path.read_bytes(), str(path), "exec", dont_inherit=True)
            cache[name] = [coverage.scope(code) for code in coverage.codes(module)]
        matches = [owner for owner in cache[name] if owner.rsplit("@", 1)[0] == function]
        if len(matches) != 1:
            raise ValueError(f"stage_trace implementation {key}: missing or ambiguous handler {handler}")
        owner = matches[0]
        file = trace["files"].setdefault(name, dict(sha256=inputs["targets"][name], points={}))
        file["points"].setdefault(owner, dict(lines=[])).setdefault("call", True)
        resolved[key] = [name, owner]
    inputs["trace"] = trace
    inputs["stage_handlers"] = resolved


def rotate(values):
    return {k: v[1:] + v[:1] for k, v in values.items()}


def semantic_cases(root, spec, evidence, digest):
    path = evidence.document(root, spec["stage_trace"]["inputs"])
    data = evidence.read(path, digest)
    return challenges(spec, data, outcomes(spec, evidence))


def replay_inputs(root, spec, record, evidence, probes=None):
    name = spec["stage_trace"]["inputs"]
    files = record["inputs"]["targets"].copy()
    data = evidence.read(evidence.document(root, name), files[name])
    raw = encode(expanded(data, probes, "input") if probes else rotate(data)).encode()
    files[name] = sha(raw)
    return dict(parent=record["id"], targets=files, argv=spec["run"],
                trace=record["inputs"]["trace"]), (name, raw)


def compare(observed, expected, role, evidence, probes=None):
    try:
        values = json.loads(observed, object_pairs_hook=evidence.unique)
        same_keys(values, expected)
        for key, wanted in expected.items():
            actual = values[key]
            if encode(actual) != encode(wanted):
                index = next((n for n, answer in enumerate(wanted)
                              if not isinstance(actual, list) or n >= len(actual)
                              or encode(actual[n]) != encode(answer)), len(wanted))
                extra = (probes or {}).get(key, [])
                offset = index - (len(wanted) - len(extra))
                if 0 <= offset < len(extra):
                    probe = extra[offset]
                    seen = encode(actual[index]) if isinstance(actual, list) and index < len(actual) else "missing"
                    raise ValueError(f"{key} anchor {probe['anchor']} {probe['relation']} "
                                     f"path {probe['path']} = {encode(probe['value'])}, "
                                     f"expected {encode(probe['expected'])}, observed {seen}")
                raise ValueError(f"{key} case {index + 1} differs from reviewed outcomes")
    except (ValueError, TypeError) as exc:
        raise ValueError(f"stage_trace implementation ({role}): {exc}") from exc


def verify(root, spec, record, evidence):
    semantic = "semantics" in spec.get("stage_trace", {})
    if not semantic and "semantic_replay" in record:
        raise ValueError("Unexpected semantic replay")
    if "stage_trace" not in spec:
        if "stage_replay" in record:
            raise ValueError("Unexpected stage replay")
        return
    replay = record.get("stage_replay")
    if not evidence.text(record.get("id")) or not isinstance(replay, dict):
        raise ValueError("Missing stage replay")
    wanted = outcomes(spec, evidence)
    runs = [(record, wanted, "original", None), (replay, rotate(wanted), "rotated", None)]
    if semantic:
        probes = semantic_cases(root, spec, evidence, spec["_stage_trace"]["inputs"])
        runs.append((record.get("semantic_replay"), expanded(wanted, probes, "expected"), "semantic", probes))
    ids = {record["id"]}
    for run, values, role, probes in runs:
        if role != "original":
            binding, _ = replay_inputs(root, spec, record, evidence, probes)
            if (not isinstance(run, dict) or run.get("inputs") != binding or not evidence.text(run.get("id"))
                    or run["id"] in ids or not record.get("interpreter_sha256")
                    or run.get("interpreter_sha256") != record["interpreter_sha256"]
                    or type(run.get("exit")) is not int or run["exit"] != 0):
                raise ValueError(f"Failed, stale or misbound {role} stage replay")
            ids.add(run["id"])
        raw = run.get("stdout")
        if not evidence.text(raw):
            raise ValueError("Missing stage observations")
        if "control" in spec:
            pair = json.loads(raw, object_pairs_hook=evidence.unique)
            if (not isinstance(pair, dict) or set(pair) != {"primary", "control"}
                    or pair["control"] != spec["control"]["expected"]):
                raise ValueError("Unexpected stage control")
            raw = pair["primary"]
        compare(raw, values, role, evidence, probes)
        evidence.coverage.verify(run)
        for key, (name, owner) in record["inputs"]["stage_handlers"].items():
            if [owner, "call"] not in run["trace"]["hits"][name]:
                raise ValueError(f"stage_trace implementation ({role}): {key} did not call {name}:{owner}")


def main():
    import check_evidence as evidence
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--through", choices=("requirements", "plan", "design"), required=True)
    args = parser.parse_args()
    root = args.requirements.resolve().parent
    try:
        specs = evidence.read(args.requirements)
        evidence.dependencies(specs)
        if args.id not in specs:
            raise ValueError("Unknown check ID")
        spec = specs[args.id]
        intent.bind(root, spec, evidence.document)
        trace = inspect(root, spec, evidence, args.through)
        result = dict(reviewed_through=args.through, ids=trace["ids"],
                      basis=trace[args.through], execution="pending")
        if "derived" in trace:
            result["derived"] = trace["derived"]
        if "semantics" in trace:
            result["probes"] = semantic_cases(root, spec, evidence, trace["inputs"])
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError) as exc:
        print(json.dumps(dict(status="blocked", phase=getattr(exc, "phase", "requirements"),
                              return_to=getattr(exc, "step", 2), reason=str(exc)), ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
