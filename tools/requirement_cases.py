"""Expand a reviewed decision table into bounded, typed regression examples."""
import argparse
import itertools
import json
import math
import operator
from pathlib import Path
import re


SCALARS = {"bool": bool, "int": int, "double": float, "string": str}
TYPES = set(SCALARS) | {name + "[]" for name in SCALARS}


def valid_value(kind, value):
    if kind.endswith("[]"):
        return (type(value) is list and len(value) <= 64
                and all(valid_value(kind[:-2], item) for item in value))
    if type(value) is not SCALARS[kind]:
        return False
    if kind == "int":
        return -(2**31) <= value < 2**31
    if kind == "double":
        return math.isfinite(value)
    if kind == "string":
        return len(value) <= 1024 and not re.search(r"[\ud800-\udfff]", value)
    return True


def validate_types(parameters, result):
    if (not isinstance(parameters, list) or not 1 <= len(parameters) <= 8
            or any(not isinstance(t, str) or t not in TYPES for t in [*parameters, result])):
        raise ValueError("Use 1 to 8 parameters and a return type from int, bool, double, string or their [] forms")


def validate_cases(rule):
    parameters, result, cases = rule["parameters"], rule["returns"], rule["cases"]
    validate_types(parameters, result)
    if not isinstance(cases, list) or not 1 <= len(cases) <= 64:
        raise ValueError("Provide 1 to 64 reviewed [arguments, expected] cases")
    seen = []
    for i, row in enumerate(cases, 1):
        if (not isinstance(row, list) or len(row) != 2 or not isinstance(row[0], list)
                or len(row[0]) != len(parameters)):
            raise ValueError(f"Wrong argument count or structure in strengthen case {i}")
        args, expected = row
        if not all(valid_value(t, x) for t, x in zip(parameters, args)) or not valid_value(result, expected):
            raise ValueError(f"Wrong type or out-of-range value in strengthen case {i}")
        if args in seen:
            raise ValueError(f"Repeated inputs in strengthen case {i}")
        seen.append(args)
    if len(json.dumps(cases)) > 65536:
        raise ValueError("Split strengthen cases above 64 KiB of ASCII JSON")


OPS = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le,
       ">": operator.gt, ">=": operator.ge}
NUMERIC = ("int", "double")


def conditions(group, types):
    if not isinstance(group, list) or not 1 <= len(group) <= 16:
        raise ValueError("Use 1 to 16 comparisons in each when or exclude group")
    for test in group:
        if not isinstance(test, list) or len(test) != 3:
            raise ValueError("Expected [argument index, comparison, value or argument reference]")
        i, op, rhs = test
        if (type(i) is not int or not 0 <= i < len(types) or not isinstance(op, str) or op not in OPS
                or types[i] not in NUMERIC and op not in ("==", "!=")):
            raise ValueError(f"Invalid argument or comparison in {test!r}")
        if isinstance(rhs, dict):
            j = rhs.get("arg")
            if (set(rhs) != {"arg"} or type(j) is not int or not 0 <= j < len(types)
                    or i == j or types[i] != types[j]):
                raise ValueError("Reference another argument of the same type with {arg: index}")
        elif not valid_value(types[i], rhs):
            raise ValueError(f"Wrong comparison type for argument {i}")


def matches(group, args):
    return all(OPS[op](args[i], args[rhs["arg"]] if isinstance(rhs, dict) else rhs)
               for i, op, rhs in group)


def validate_domains(types, domains):
    if not isinstance(domains, list) or len(domains) != len(types):
        raise ValueError("Declare one domain for each parameter")
    axes = []
    for i, (kind, domain) in enumerate(zip(types, domains)):
        if isinstance(domain, list):
            if (not 1 <= len(domain) <= 64 or not all(valid_value(kind, v) for v in domain)
                    or any(v in domain[:k] for k, v in enumerate(domain))):
                raise ValueError(f"Use 1 to 64 distinct typed choices for argument {i}")
            axes.append(domain)
        elif (kind in NUMERIC and isinstance(domain, dict) and set(domain) == {"min", "max"}
              and all(valid_value(kind, v) for v in domain.values()) and domain["min"] <= domain["max"]):
            axes.append([domain["min"], domain["max"]])
        else:
            raise ValueError(f"Invalid domain for argument {i}")
    return axes


def grid(types, domains, groups, given):
    axes = validate_domains(types, domains)
    anchors = [set(axis) if kind in NUMERIC else set() for kind, axis in zip(types, axes)]
    links = []
    for args, _ in given:
        for i, (domain, value) in enumerate(zip(domains, args)):
            if isinstance(domain, list):
                if value not in domain:
                    raise ValueError(f"Existing case outside domain of argument {i}")
            elif not domain["min"] <= value <= domain["max"]:
                raise ValueError(f"Existing case outside interval of argument {i}")
    for group in groups:
        for i, _, rhs in group:
            if types[i] in NUMERIC:
                if isinstance(rhs, dict):
                    links.append((i, rhs["arg"]))
                else:
                    anchors[i].add(rhs)
    # Share fixed anchors across related axes before adding neighbors, never recursively expand neighbors.
    original = [a.copy() for a in anchors]
    for i, j in links:
        anchors[i].update(original[j])
        anchors[j].update(original[i])
    for i, domain in enumerate(domains):
        if isinstance(domain, dict):
            values = {args[i] for args, _ in given}
            for x in anchors[i]:
                near = (x-1, x, x+1) if types[i] == "int" else (
                    math.nextafter(x, -math.inf), x, math.nextafter(x, math.inf))
                values.update(v for v in near if domain["min"] <= v <= domain["max"])
            axes[i] = sorted(values)
    if math.prod(map(len, axes)) > 4096:
        raise ValueError("Split the decision table above 4096 candidate combinations")
    return axes


def plan(rule):
    """Return the missing rows. Existing cases are checked against the same table."""
    if (not isinstance(rule, dict) or not {"parameters", "returns", "decision"} <= rule.keys()
            or rule.keys() - {"parameters", "returns", "decision", "cases", "source", "caller", "function"}):
        raise ValueError("Expected a typed strengthen contract with a decision table")
    types, result = rule["parameters"], rule["returns"]
    validate_types(types, result)
    given = rule.get("cases", [])
    if not isinstance(given, list) or given:
        validate_cases(rule)
    table = rule["decision"]
    if (not isinstance(table, dict) or not {"domains", "rules"} <= table.keys()
            or table.keys() - {"domains", "rules", "exceptions", "exclude", "otherwise"}):
        raise ValueError("Decision needs domains, rules and optional exceptions, exclude or otherwise")
    rules, exclude = table["rules"], table.get("exclude", [])
    exceptions = table.get("exceptions", [])
    if (not isinstance(rules, list) or not 1 <= len(rules) <= 32
            or not isinstance(exceptions, list) or len(exceptions) > 32
            or not isinstance(exclude, list) or len(exclude) > 32):
        raise ValueError("Use 1 to 32 decision rules, up to 32 exceptions and up to 32 exclusion groups")
    if "otherwise" in table and not valid_value(result, table["otherwise"]):
        raise ValueError("Wrong otherwise type")
    for row in rules + exceptions:
        if (not isinstance(row, dict) or set(row) != {"when", "expected"}
                or not valid_value(result, row["expected"])):
            raise ValueError("Each rule needs when and a typed expected value")
    groups = [r["when"] for r in rules + exceptions] + exclude
    for group in groups:
        conditions(group, types)
    axes = grid(types, table["domains"], groups, given)
    added, hits, skipped = [], [0]*len(rules), 0
    exception_hits = [0]*len(exceptions)
    existing = [args for args, _ in given]
    for values in itertools.product(*axes):
        args = list(values)
        if any(matches(group, args) for group in exclude):
            if args in existing:
                raise ValueError(f"Existing case is excluded: {args!r}")
            skipped += 1
            continue
        active, counts = exceptions, exception_hits
        found = [k for k, r in enumerate(exceptions) if matches(r["when"], args)]
        if not found:
            active, counts = rules, hits
            found = [k for k, r in enumerate(rules) if matches(r["when"], args)]
        if not found and "otherwise" not in table:
            raise ValueError(f"Missing expected result for {args!r}")
        expected = active[found[0]]["expected"] if found else table["otherwise"]
        for k in found:
            if active[k]["expected"] != expected:
                raise ValueError(f"Conflicting decision rules {found} for {args!r}")
            counts[k] += 1
        if args in existing:
            if given[existing.index(args)][1] != expected:
                raise ValueError(f"Existing expectation contradicts decision for {args!r}")
        else:
            added.append([args, expected])
            if len(given) + len(added) > 64:
                raise ValueError("Split the decision table above 64 allowed cases")
    if 0 in exception_hits:
        raise ValueError(f"No allowed sample reaches exception {exception_hits.index(0)}")
    if 0 in hits:
        raise ValueError(f"No allowed sample reaches rule {hits.index(0)}")
    validate_cases(dict(rule, cases=given + added))
    return dict(total=len(given)+len(added), existing=len(given), added=len(added),
                excluded=skipped, rule_hits=hits, axes=axes, missing=added,
                **({"exception_hits": exception_hits} if exceptions else {}))


def main():
    from check_evidence import document, read
    from requirement_text import bind
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    args = parser.parse_args()
    try:
        spec = read(args.requirements).get(args.id)
        if not isinstance(spec, dict):
            raise ValueError("Missing check ID")
        bind(args.requirements.resolve().parent, spec, document)
        output = plan(spec.get("strengthen"))
        if "_source_review" in spec:
            output["source_review"] = spec["_source_review"]
        print(json.dumps(output, indent=2, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
