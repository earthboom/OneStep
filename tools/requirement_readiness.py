"""Check requirements before implementation, without importing or running project code."""
import argparse
from graphlib import TopologicalSorter
import hashlib
import itertools
import json
import math
from pathlib import Path

import requirement_cases as cases


LIMIT = 65536
QUESTIONS = {
    "contradiction": ("Which result or constraint governs this input?", "이 입력에는 어떤 결과나 제약을 적용해야 합니까?"),
    "incomplete": ("What domain or outcome is required here?", "이 경우에 필요한 입력 범위나 결과는 무엇입니까?"),
    "ambiguous": ("Which precise condition and result replace this wording?", "이 표현을 어떤 명확한 조건과 결과로 바꿔야 합니까?"),
    "unreachable": ("Which allowed input should reach this clause?", "이 문장을 적용할 수 있는 입력은 무엇입니까?"),
    "unsupported": ("How can this be stated in the supported form?", "지원하는 형식으로 어떻게 명시할 수 있습니까?"),
    "limit": ("How can this requirement be split safely?", "이 요구사항을 어떻게 분리할 수 있습니까?"),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def partitions(types, domains, groups):
    """Represent all possible weak orderings for the supported binary comparisons."""
    cases.validate_domains(types, domains)
    components = [{i} for i in range(len(types))]
    constants = [set() for _ in types]
    for i, domain in enumerate(domains):
        if types[i] in cases.NUMERIC:
            constants[i].update(domain.values() if isinstance(domain, dict) else domain)
    for group in groups:
        for i, _, rhs in group:
            if types[i] not in cases.NUMERIC:
                continue
            if isinstance(rhs, dict):
                merged = components[i] | components[rhs["arg"]]
                for j in merged:
                    components[j] = merged
            else:
                constants[i].add(rhs)
    axes = []
    for i, domain in enumerate(domains):
        if isinstance(domain, list):
            axes.append(domain)
            continue
        # Inside an open interval k varying parameters can take at most k distinct
        # ordered values. Keeping that many also represents equality and ties.
        peers = components[i]
        count = sum(isinstance(domains[j], dict) for j in peers)
        fixed = set().union(*(constants[j] for j in peers))
        bounds = sorted(x for x in fixed if domain["min"] <= x <= domain["max"])
        values = set(bounds)
        for x, stop in zip(bounds, bounds[1:]):
            for _ in range(count):
                x = x + 1 if types[i] == "int" else math.nextafter(x, math.inf)
                if x >= stop:
                    break
                values.add(x)
        axes.append(sorted(values))
    size = math.prod(map(len, axes))
    if size > LIMIT:
        raise OverflowError(f"Split the requirements: {size} combinations exceed {LIMIT}")
    return axes


def analyze(table, types, links):
    rules = table["rules"]
    exceptions = table.get("exceptions", [])
    excluded = table.get("exclude", [])
    if not rules:
        return 0, [dict(kind="incomplete", problem="Missing ordinary rule")]
    if max(len(rules), len(exceptions), len(excluded)) > 32:
        return 0, [dict(kind="limit", problem="Split sections above 32 clauses")]
    groups = [r["when"] for r in rules + exceptions] + excluded
    try:
        axes = partitions(types, table["domains"], groups)
    except OverflowError as exc:
        return 0, [dict(kind="limit", problem=str(exc))]
    except ValueError as exc:
        return 0, [dict(kind="contradiction", problem=str(exc))]
    found, reached = {}, set()
    allowed = 0
    for values in itertools.product(*axes):
        removed = [i for i, group in enumerate(excluded) if cases.matches(group, values)]
        if removed:
            reached.update(f"exclude/{i}" for i in removed)
            continue
        allowed += 1
        for section, rows in (("exceptions", exceptions), ("rules", rules)):
            hits = [i for i, row in enumerate(rows) if cases.matches(row["when"], values)]
            if not hits:
                continue
            paths = tuple(f"{section}/{i}" for i in hits)
            reached.update(paths)
            answers = [rows[i]["expected"] for i in hits]
            if any(v != answers[0] for v in answers[1:]) and paths not in found:
                found[paths] = dict(kind="contradiction", problem="Conflicting outcomes at the same priority",
                                    locations=[links[p] for p in paths], arguments=list(values), outcomes=answers)
            break
        else:
            if "otherwise" not in table and "gap" not in found:
                found["gap"] = dict(kind="incomplete", problem="No outcome for an allowed input",
                                    arguments=list(values))
        if len(found) >= 64:
            return 0, [dict(kind="limit", problem="At least 64 conflicting regions. Split the requirements")]
    if not allowed:
        found["empty"] = dict(kind="contradiction", problem="All inputs excluded",
                              locations=[links[f"exclude/{i}"] for i in range(len(excluded))])
    else:
        for path, ref in links.items():
            if path.startswith(("rules/", "exceptions/", "exclude/")) and path not in reached:
                found[path] = dict(kind="unreachable", problem=f"No applicable input for {path}", **ref)
    return math.prod(map(len, axes)), list(found.values())


def diagnose(text, names, types, result, extract):
    table, links, issues = extract(text, names, types, result)
    count = 0
    if None not in table["domains"]:
        count, findings = analyze(table, types, links)
        if issues:
            # An unreadable sentence could still supply a missing outcome or exception.
            for finding in findings:
                finding["provisional"] = True
        issues.extend(findings)
    language = int(any("가" <= c <= "힣" for c in text))
    for item in issues:
        item["id"] = digest(item)[:16]
        item["question"] = QUESTIONS[item["kind"]][language]
        if "arguments" in item:
            item["inputs"] = dict(zip(names, item["arguments"]))
        if "locations" in item and "line" not in item:
            item.update(item["locations"][0])
    return dict(decision=table, sources=links, issues=issues, combinations=count)


def revise(text, original, resolution, review_id):
    """Apply scoped decisions in memory. No review status can waive a finding."""
    if (not isinstance(resolution, dict) or set(resolution) != {"review_id", "changes"}
            or resolution["review_id"] != review_id):
        raise ValueError("Stale or malformed resolution. Review the original source again")
    edits = resolution["changes"]
    if not isinstance(edits, list) or not 1 <= len(edits) <= 64:
        raise ValueError("Supply 1 to 64 explicit decisions")
    issues = {item["id"]: item for item in original["issues"]}
    lines = text.splitlines()
    replacements, additions = {}, []
    for change in edits:
        required = {"issue", "basis", "text"}
        if (not isinstance(change, dict) or set(change) not in (required, required | {"replace"})
                or not all(isinstance(change[k], str) and change[k].strip() for k in required)
                or change["issue"] not in issues or len(change["text"].splitlines()) != 1
                or len(change["text"]) > 1024):
            raise ValueError("A decision needs a current issue ID, its basis and one line of explicit text")
        issue = issues[change["issue"]]
        if "replace" not in change:
            if issue["kind"] != "incomplete":
                raise ValueError("Replace the affected sentence for this issue")
            additions.append(change["text"])
            continue
        location = change["replace"]
        if not isinstance(location, list) or len(location) != 2 or not all(type(n) is int for n in location):
            raise ValueError("Use [line, column] for a replacement")
        ref = next((r for r in issue.get("locations", [issue])
                    if location == [r.get("line"), r.get("column")]), None)
        if not ref or tuple(location) in replacements:
            raise ValueError("Unrelated or repeated sentence replacement")
        replacements[tuple(location)] = (ref["text"], change["text"])
    for (line, column), (before, after) in sorted(replacements.items(), reverse=True):
        prefix = lines[line-1][:column-1]
        rest = lines[line-1][column-1:]
        if not rest.startswith(before):
            raise ValueError("Original sentence changed")
        lines[line-1] = prefix + after + rest[len(before):]
    updated = "\n".join(lines + additions)
    if len(updated.encode("utf8")) > 65536:
        raise ValueError("Split the resolved requirements above 64 KiB")
    return updated


def evaluate(raw, binding, types, result, extract):
    text = raw.decode("utf-8-sig")
    names = binding["arguments"]
    source_hash = hashlib.sha256(raw).hexdigest()
    review_id = digest([binding["path"], source_hash, names, types, result])
    original = diagnose(text, names, types, result, extract)
    report = dict(original, path=binding["path"], sha256=source_hash, review_id=review_id)
    if "resolution" in binding:
        updated = revise(text, original, binding["resolution"], review_id)
        report.update(diagnose(updated, names, types, result, extract))
        report.update(original_issues=original["issues"], changes=binding["resolution"]["changes"],
                      resolved_sha256=hashlib.sha256(updated.encode("utf8")).hexdigest())
    report["status"] = "blocked" if report["issues"] else "ready"
    return report


def main():
    from check_evidence import document, read
    from requirement_text import preflight
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("ids", nargs="*", metavar="ID")
    parser.add_argument("--original", action="store_true", help="Diagnose the original again without stored resolutions")
    args = parser.parse_args()
    try:
        specs = read(args.requirements)
        if not specs or not all(isinstance(s, dict) for s in specs.values()):
            raise ValueError("Provide named requirement definitions")
        graph = {k: s.get("depends_on", []) for k, s in specs.items()}
        if any(not isinstance(v, list) or not all(isinstance(i, str) and i in specs for i in v)
               for v in graph.values()) or set(args.ids) - specs.keys():
            raise ValueError("Unknown check ID or invalid dependencies")
        order = list(TopologicalSorter(graph).static_order())
        selected = set(args.ids or order)
        for k in reversed(order):
            if k in selected:
                selected.update(graph[k])
        checks = {}
        for k in order:
            if k not in selected:
                continue
            spec = specs[k]
            if args.original and isinstance(spec.get("requirement_text"), dict):
                binding = dict(spec["requirement_text"])
                binding.pop("resolution", None)
                if isinstance(binding.get("references"), list):
                    binding["references"] = [
                        {k: v for k, v in ref.items() if k != "resolution"} if isinstance(ref, dict) else ref
                        for ref in binding["references"]]
                spec = dict(spec, requirement_text=binding)
            report = checks[k] = preflight(args.requirements.resolve().parent, spec, document)
            waiting = [p for p in graph[k] if checks[p]["status"] != "ready"]
            if waiting:
                report.update(status="blocked", waiting_for=waiting)
        ready = all(r["status"] == "ready" for r in checks.values())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(ready=ready, checks=checks), indent=2, ensure_ascii=False, allow_nan=False))
    return int(not ready)


if __name__ == "__main__":
    raise SystemExit(main())
