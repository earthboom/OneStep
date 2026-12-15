"""Join executable change points to audited Python and compiled test runs."""
import ast
from collections import defaultdict
import difflib
import dis
import hashlib
import json
from pathlib import Path
import sys

import compiled_coverage
import boundary_coverage as bounds
from code_risk import SUFFIXES
from execution_trace import codes, scope, seal


PROBE = Path(__file__).with_name("execution_trace.py")


def changed_lines(old, new):
    matcher = difflib.SequenceMatcher(None, old.splitlines(), new.splitlines(), autojunk=False)
    return {line for tag, _, _, start, end in matcher.get_opcodes()
            if tag in ("insert", "replace") for line in range(start + 1, end + 1)}


def points(old, new):
    """Use compiler line locations, keeping function entry distinct from definition."""
    tree = ast.parse(new)
    if ast.dump(tree) == ast.dump(ast.parse(old)):
        return None
    changed = changed_lines(old, new)
    conditions = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.IfExp, ast.While)):
            if not isinstance(node.test, ast.Constant) and not any(
                    isinstance(n, ast.Name) and n.id == "__name__" for n in ast.walk(node.test)):
                span = set(range(node.test.lineno, node.test.end_lineno + 1))
                conditions.update(span)
                if changed & span:
                    changed.update(span)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(line in changed for line in range(node.lineno, node.body[0].lineno + 1)):
                changed.add(min([node.lineno] + [d.lineno for d in node.decorator_list]))
        elif isinstance(node, ast.stmt) and not hasattr(node, "body"):
            # Folded multiline expressions often only emit an event on the first line.
            if any(line in changed for line in range(node.lineno, node.end_lineno + 1)):
                changed.add(node.lineno)

    result = {}
    for code in codes(compile(tree, "<comparison>", "exec", dont_inherit=True)):
        lines = sorted({line for _, line in dis.findlinestarts(code)
                        if line in changed and (code.co_name == "<module>" or line != code.co_firstlineno)})
        is_function = bool(code.co_flags & 2)  # CO_NEWLOCALS excludes modules and class bodies.
        entry = is_function and (lines or code.co_firstlineno in changed)
        if not (lines or entry):
            continue
        item = dict(lines=lines)
        if entry:
            item["call"] = code.co_firstlineno
        if conditions & changed:
            line = None
            instructions = list(dis.get_instructions(code))
            for index, op in enumerate(instructions):
                # Python 3.13+ uses starts_line as a flag and exposes the number separately.
                if hasattr(op, "line_number"):
                    line = op.line_number
                elif op.starts_line is not None:
                    line = op.starts_line
                if (line in changed and line in conditions and "JUMP" in op.opname
                        and "IF" in op.opname and isinstance(op.argval, int)):
                    jump = dict(line=line, target=op.argval)
                    item.setdefault("jumps", {})[str(op.offset)] = jump
                    test = bounds.python_test(instructions, index)
                    if test and op.opname.endswith(("IF_FALSE", "IF_TRUE")):
                        site = f"{line}:{op.offset}"
                        jump.update(site=site, taken=op.opname.endswith("IF_TRUE"))
                        item.setdefault("conditions", {})[site] = test
                    elif index and instructions[index-1].opname == "COMPARE_OP":
                        item.setdefault("unsupported", []).append(line)
        result[scope(code)] = item
    return result


def locations(items):
    for owner, item in items.items():
        if "call" in item:
            yield owner, "call"
        for line in item["lines"]:
            yield owner, f"line:{line}"
        for site, test in item.get("conditions", {}).items():
            for event in bounds.required(site, test):
                yield owner, event
        for start, branch in item.get("jumps", {}).items():
            for edge in ("jump", "next"):
                yield owner, f"branch:{branch['line']}:{start}:{edge}"


def measured(spec):
    if "build" in spec:
        return compiled_coverage.owners(spec)
    if "run" not in spec:
        return {}
    return {name: entry["points"] for name, entry in spec.get("_code", {}).items()
            if entry.get("points")}


def expectations(spec):
    """Resolve independent requirements without accepting values claimed by the test."""
    if "boundary_cases" not in spec:
        return []
    cases = spec["boundary_cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("boundary_cases needs a nonempty list")
    files = measured(spec)
    resolved = {}
    for case in cases:
        if (not isinstance(case, dict) or set(case) - {"file", "line", "value", "outcome", "scope", "site"}
                or not isinstance(case.get("file"), str) or type(case.get("line")) is not int
                or type(case.get("value")) is not int or type(case.get("outcome")) is not bool):
            raise ValueError("Expected boundary file, line, integer value and Boolean outcome")
        name, value = case["file"], case["value"]
        matches = [(scope, site) for scope, data in files.get(name, {}).items()
                   for site, test in data.get("conditions", {}).items()
                   if site.split(":")[0] == str(case["line"]) and str(value) in test.get("outcomes", {})
                   and case.get("scope", scope) == scope and case.get("site", site) == site]
        if len(matches) != 1:
            raise ValueError(f"Expected one changed boundary site in {name} at line {case['line']}")
        scope, site = matches[0]
        key = name, scope, site, value
        if key in resolved:
            raise ValueError("Duplicate boundary case")
        resolved[key] = [name, scope, f"boundary:{site}:{value}:{str(case['outcome']).lower()}"]
    return list(resolved.values())


def bind(inputs, spec):
    files = measured(spec)
    if files:
        probe = Path(compiled_coverage.__file__) if "build" in spec else PROBE
        inputs["trace"] = dict(python=sys.version, probe=hashlib.sha256(probe.read_bytes()).hexdigest(),
                               files={name: dict(sha256=inputs["targets"][name], points=data)
                                      for name, data in files.items()})
        if "boundary_cases" in spec:
            inputs["trace"]["expected"] = expectations(spec)
        for name, file in inputs["trace"]["files"].items():
            digest = spec["_code"][name].get("compiled_sha256")
            if digest:
                file["compiled_sha256"] = digest


def binding(inputs, run_id):
    raw = json.dumps([run_id, inputs], sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()


def verify(record):
    inputs = record["inputs"]
    if "trace" not in inputs:
        if "trace" in record:
            raise ValueError("Unexpected execution trace")
        return
    trace, run_id = record.get("trace"), record.get("id")
    files = inputs["trace"]["files"]
    compiled = "build" in record
    if compiled:
        compiled_coverage.verify(inputs, run_id, record, trace)
    if (not isinstance(trace, dict) or not isinstance(run_id, str) or not run_id
            or trace.get("run_id") != run_id
            or (not compiled and trace.get("binding") != seal(binding(inputs, run_id), trace.get("hits")))
            or not isinstance(trace.get("hits"), dict) or trace["hits"].keys() != files.keys()):
        raise ValueError("Missing or mismatched execution trace")
    for name, values in trace["hits"].items():
        valid = set(locations(files[name]["points"]))
        if (not isinstance(values, list) or not all(isinstance(v, list) and len(v) == 2
                and all(isinstance(x, str) for x in v) and tuple(v) in valid for v in values)
                or len(set(map(tuple, values))) != len(values)):
            raise ValueError("Invalid traced execution points")
        observed = set(map(tuple, values))
        for owner, point in observed:
            if not compiled and point.startswith("decision:"):
                _, row, offset, truth = point.split(":")
                jump = files[name]["points"][owner]["jumps"][offset]
                edge = "jump" if jump["taken"] == (truth == "true") else "next"
                if (owner, f"branch:{row}:{offset}:{edge}") not in observed:
                    raise ValueError("Decision has no matching branch")
            if point.startswith("boundary:"):
                _, row, offset, _, truth = point.split(":")
                if (owner, f"decision:{row}:{offset}:{truth}") not in observed:
                    raise ValueError("Boundary has no matching decision")
        if compiled:
            mapped = trace["mapped"][name]
            if (not isinstance(mapped, list) or not all(isinstance(v, list) and len(v) == 2
                    and all(isinstance(x, str) for x in v) and tuple(v) in valid for v in mapped)
                    or not set(map(tuple, values)) <= set(map(tuple, mapped))):
                raise ValueError("Invalid compiled source map")
    for name, scope, point in inputs["trace"].get("expected", []):
        if [scope, point] not in trace["hits"][name]:
            raise ValueError(f"Required boundary outcome missing in {name} ({scope}): {point}")


def report(specs, order, results=None, issues=None, strict=False):
    """Combine only valid passes for the same file, baseline and current version."""
    groups = {}
    unmeasured = []
    for key in order:
        spec = specs[key]
        code = spec.get("_code", {})
        files = measured(spec)
        for name, entry in code.items():
            if not entry["changed"] or entry.get("points", False) is None:
                continue
            unknown = {line for data in files.get(name, {}).values() for line in data.get("unsupported", [])}
            if unknown:
                unmeasured.append(dict(file=name, checks=[key], lines=sorted(unknown),
                                       reason="unsupported Python threshold"))
            if entry.get("condition_gaps"):
                unmeasured.append(dict(file=name, checks=[key], lines=entry["condition_gaps"],
                                       reason="unsupported compiled condition"))
            identity = (name, entry["baseline"], entry["current"],
                        tuple(sorted(files.get(name, {}))) if "compiled_lines" in entry else ())
            group = groups.setdefault(identity, dict(owners=[], checks=[], hits=defaultdict(list)))
            group["owners"].append(key)
            if name not in files:
                continue
            group["checks"].append(key)
            group["required"] = files[name]
            if results is not None and key not in issues and results[key]["status"] == "PASS":
                trace = results[key]["execution"]["trace"]
                if "compiled_lines" in entry:
                    group.setdefault("mapped", set()).update(map(tuple, trace["mapped"][name]))
                for hit in trace["hits"][name]:
                    group["hits"][tuple(hit)].append(key)
        targets = spec.get("targets")
        if isinstance(targets, list):
            for name in targets:
                if (isinstance(name, str) and name not in code and Path(name).suffix.lower() in
                        SUFFIXES | {".c", ".cc", ".cpp", ".h", ".hpp", ".go", ".rs", ".java", ".ps1"}):
                    unmeasured.append(dict(file=name, checks=[key], reason="no supported Git comparison"))

    summaries, blocked = [], {}
    for (name, *_), group in groups.items():
        checks = group["checks"]
        if not checks:
            unmeasured.append(dict(file=name, checks=group["owners"], reason="no supported execution for this source"))
            continue
        required = set(locations(group["required"]))
        item = dict(file=name, checks=checks, required=len(required))
        conditions = [dict(scope=owner, site=site, variable=test["variable"], operator=test["operator"],
                           threshold=test.get("limit"), expected=test.get("outcomes", {}))
                      for owner, data in group["required"].items()
                      for site, test in data.get("conditions", {}).items()]
        if conditions:
            item["conditions"] = conditions
            contracts = {k: [case for case in specs[k].get("boundary_cases", []) if case["file"] == name]
                         for k in checks if "boundary_cases" in specs[k]}
            if contracts:
                item["boundary_cases"] = contracts
        if results is None:
            item["points"] = sorted(required)
        else:
            hits = group["hits"]
            missing = sorted(required - hits.keys())
            item.update(executed=len(hits), missing=missing,
                        observed=[dict(scope=k[0], point=k[1], checks=hits[k]) for k in sorted(hits)])
            if "mapped" in group:
                item["unmapped"] = sorted(required - group["mapped"])
            if missing:
                for key in checks:
                    blocked[key] = f"Changed code not exercised in {name}: {len(missing)} missing points"
        summaries.append(item)
    if strict:
        for item in unmeasured:
            for key in item["checks"]:
                blocked.setdefault(key, "No measured execution coverage for changed code")
    status = "incomplete" if blocked else "planned" if results is None else "covered"
    if not blocked and unmeasured:
        status = "unmeasured"
    elif not summaries and not blocked:
        status = "no-executable-changes"
    return dict(status=status, files=summaries, unmeasured=unmeasured), blocked
