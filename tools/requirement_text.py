"""Extract a bounded Korean/English decision table and check its trace to the source."""
import argparse
import itertools
import json
from pathlib import Path
import re

import requirement_cases as cases
import requirement_readiness as readiness


KOREAN = {"미만": "<", "이하": "<=", "초과": ">", "이상": ">=", "같": "==", "아니": "!=", "아닌": "!="}
ENGLISH = {"is less than": "<", "is at most": "<=", "is greater than": ">", "is at least": ">=",
           "is not": "!=", "is": "==", "equals": "=="}
BOOLEAN = {"참": True, "거짓": False, "true": True, "false": False}


def literal(token, kind, strings):
    token = token.strip()
    if token in strings:
        value = strings[token]
    elif token.lower() in BOOLEAN:
        value = BOOLEAN[token.lower()]
    elif re.fullmatch(r"-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?", token, re.ASCII):
        value = json.loads(token)
    else:
        raise ValueError(f"Unrecognized literal {token!r}")
    if not cases.valid_value(kind, value):
        raise ValueError(f"Expected {kind} for {token!r}")
    return value


def subject(text, names):
    for i in sorted(range(len(names)), key=lambda k: -len(names[k])):
        if text.startswith(names[i]):
            tail = text[len(names[i]):]
            match = re.fullmatch(r"(?:은|는|이|가)?\s+(.+)", tail)
            if match:
                return i, match[1]
    raise ValueError("Unknown or missing argument name")


def comparison(text, names, types, strings):
    i, tail = subject(text.strip(), names)
    for phrase, op in ENGLISH.items():
        if tail.lower().startswith(phrase + " "):
            token = tail[len(phrase):].strip()
            break
    else:
        match = re.fullmatch(r"(<=|>=|==|!=|<|>)\s*(.+)", tail)
        if match:
            op, token = match.groups()
        else:
            match = re.fullmatch(r"(.+?)\s*(미만|이하|초과|이상|아니|아닌|같)?", tail)
            token, suffix = match.groups()
            op = KOREAN.get(suffix, "==")
            if suffix in ("아니", "아닌"):
                token = re.sub(r"[이가]$", "", token)
            elif suffix == "같":
                token = re.sub(r"[와과]$", "", token)
    rhs = {"arg": names.index(token)} if token in names else literal(token, types[i], strings)
    return [i, op, rhs]


def predicates(text, names, types, strings):
    alternatives = re.split(r"\s+(?:or|또는)\s+|이거나\s+", text.strip(), flags=re.I)
    if len(alternatives) > 1 and re.search(r"\s+(?:and|그리고|및)\s+|(?:이고|이며|하고)\s+", text, re.I):
        raise ValueError("Split mixed AND and OR into separate sentences")
    return [predicate(part, names, types, strings) for part in alternatives]


def predicate(text, names, types, strings):
    # Strings have already been masked, so conjunctions in quoted data are harmless.
    terms = re.split(r"\s+(?:and|그리고|및)\s+|(?:이고|이며|하고)\s+", text.strip(), flags=re.I)
    group = [comparison(term, names, types, strings) for term in terms]
    cases.conditions(group, types)
    if len({key(t) for t in group}) != len(group):
        raise ValueError("Repeated condition")
    return group


def outcome(text, kind, strings):
    text = text.strip()
    if text in ("허용한다", "거부한다") and kind == "bool":
        return text == "허용한다"
    match = re.fullmatch(r"return\s+(.+)|(.+?)(?:을|를)?\s+반환한다", text, re.I)
    if not match:
        raise ValueError("Expected an explicit return value or exclusion")
    return literal(match[1] or match[2], kind, strings)


def clause(text, names, types, result):
    strings = {}

    def mask(match):
        token = "@" + str(len(strings))
        strings[token] = json.loads(match[0])
        return token

    if "@" in re.sub(r'"(?:[^"\\]|\\.)*"', "", text):
        raise ValueError("Unexpected placeholder")
    text = re.sub(r'"(?:[^"\\]|\\.)*"', mask, text)
    text = " ".join(text.split()).removesuffix(".")
    default = re.fullmatch(r"(?:그 외에는|그 외에|그 밖에는|나머지는|otherwise),?\s+(.+)", text, re.I)
    if default:
        return "otherwise", outcome(default[1], result, strings)
    excluded = re.fullmatch(r"exclude when (.+)", text, re.I)
    if excluded:
        return "exclude", predicates(excluded[1], names, types, strings)
    english = re.fullmatch(r"(if|when|except when) (.+?), (.+)", text, re.I)
    korean = re.fullmatch(r"(?:(단|예외로),? )?(.+?)(?:이면|라면|인 경우(?:에는|에)?|일 때(?:에는|는)?|면),? (.+)", text)
    if english or korean:
        prefix, condition, answer = (english or korean).groups()
        groups = predicates(condition, names, types, strings)
        if answer in ("제외한다", "입력에서 제외한다"):
            return "exclude", groups
        section = "exceptions" if (prefix or "").lower() in ("단", "예외로", "except when") else "rules"
        expected = outcome(answer, result, strings)
        return section, [dict(when=group, expected=expected) for group in groups]
    i, tail = subject(text, names)
    span = re.fullmatch(r"ranges from (\S+) to (\S+)|(\S+)부터 (\S+)까지(?:이다|다)|"
                        r"(\S+) 이상 (\S+) 이하(?:이다|다)", tail, re.I)
    if span:
        low, high = [literal(t, types[i], strings) for t in span.groups() if t is not None]
        if types[i] not in cases.NUMERIC or low > high:
            raise ValueError("Invalid numeric interval")
        return i, dict(min=low, max=high)
    choices = re.fullmatch(r"is (.+)|(.+?)(?:이다|다)", tail, re.I)
    if not choices:
        raise ValueError("Unrecognized sentence")
    tokens = re.split(r" 또는 | or |,\s*", choices[1] or choices[2], flags=re.I)
    return i, [literal(token, types[i], strings) for token in tokens]


def key(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def sentences(text):
    """Split only after a full stop outside a quoted value, preserving exact evidence."""
    for line, raw in enumerate(text.splitlines(), 1):
        start, quoted, escaped = 0, False, False
        for i, ch in enumerate(raw):
            if escaped:
                escaped = False
            elif quoted and ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = not quoted
            elif ch == "." and not quoted and (i+1 == len(raw) or raw[i+1].isspace()):
                yield line, start, raw[start:i+1]
                start = i+1
        if raw[start:].strip():
            yield line, start, raw[start:]


def extract(text, names, types, result):
    cases.validate_types(types, result)
    if (not isinstance(names, list) or len(names) != len(types)
            or not all(isinstance(n, str) and re.fullmatch(r"[A-Za-z가-힣_][A-Za-z가-힣_0-9]*(?: [A-Za-z가-힣_0-9]+)*", n)
                       and n.lower() not in BOOLEAN for n in names) or len(set(names)) != len(names)):
        raise ValueError("Use a distinct source name per parameter, in call order")
    table = dict(domains=[None]*len(names), rules=[])
    links, issues = {}, []
    for line, start, raw in sentences(text):
        ref = dict(line=line, column=start+len(raw)-len(raw.lstrip())+1, text=raw.strip())
        try:
            if len(raw) > 1024:
                raise ValueError("Split long requirements into shorter sentences")
            section, item = clause(raw.strip(), names, types, result)
            if type(section) is int:
                path = f"domains/{section}"
                if path in links:
                    prior = signature("domains", table["domains"][section])
                    kind = "contradiction" if prior != signature("domains", item) else "ambiguous"
                    issues.append(dict(ref, problem="Repeated argument domain", kind=kind, locations=[links[path], ref]))
                    continue
                table["domains"][section] = item
            elif section == "otherwise":
                path = section
                if path in links:
                    kind = "contradiction" if item != table[path] else "ambiguous"
                    issues.append(dict(ref, problem="Repeated default result", kind=kind, locations=[links[path], ref]))
                    continue
                table[path] = item
            else:
                rows = table.setdefault(section, [])
                for clause_item in item:
                    links[f"{section}/{len(rows)}"] = ref
                    rows.append(clause_item)
                continue
            links[path] = ref
        except ValueError as exc:
            if re.search(r"\b(?:usually|generally|about|roughly|approximately|sometimes|may|TBD|soon)\b"
                         r"|대체로|필요시|필요한 경우|보통|원칙적으로|가급적|적절|약\s*\d|미정|정도|이내외", raw, re.I) or "mixed AND" in str(exc):
                kind = "ambiguous"
            elif str(exc) == "Invalid numeric interval":
                kind = "contradiction"
            elif "explicit return" in str(exc):
                kind = "incomplete"
            else:
                kind = "unsupported"
            issues.append(dict(ref, kind=kind, problem=str(exc)))
    for i, domain in enumerate(table["domains"]):
        if domain is None:
            issues.append(dict(kind="incomplete", problem=f"Missing domain for {names[i]}"))
    return table, links, issues


def signature(section, item):
    if section == "domains" and isinstance(item, list):
        return sorted(map(key, item))
    if section in ("rules", "exceptions"):
        return [sorted(map(key, item["when"])), key(item["expected"])]
    if section == "exclude":
        return sorted(map(key, item))
    return key(item)


def compare(expected, actual, links):
    """Compare complete clauses, including redundant predicates that samples cannot distinguish."""
    differences, mapping = [], {}
    for section in ("domains", "rules", "exceptions", "exclude", "otherwise"):
        if section == "otherwise":
            source = [expected[section]] if section in expected else []
            target = [actual[section]] if section in actual else []
        else:
            source, target = expected.get(section, []), actual.get(section, [])
        unused = set(range(len(target)))
        for i, item in enumerate(source):
            path = section if section == "otherwise" else f"{section}/{i}"
            found = next((j for j in sorted(unused) if (section != "domains" or i == j)
                          and signature(section, item) == signature(section, target[j])), None)
            if found is None:
                differences.append(dict(links[path], problem="missing or changed", clause=path, required=item))
            else:
                unused.remove(found)
                mapping[section if section == "otherwise" else f"{section}/{found}"] = links[path]["line"]
        for j in sorted(unused):
            path = section if section == "otherwise" else f"{section}/{j}"
            differences.append(dict(problem="unsupported by source", clause=path, actual=target[j]))
    return mapping, differences


def winning_clause(table, args):
    for i, (domain, x) in enumerate(zip(table["domains"], args)):
        if isinstance(domain, list):
            if x not in domain:
                return f"domains/{i}", {"status": "outside"}
        elif not domain["min"] <= x <= domain["max"]:
            return f"domains/{i}", {"status": "outside"}
    for i, group in enumerate(table.get("exclude", [])):
        if cases.matches(group, args):
            return f"exclude/{i}", {"status": "excluded"}
    for section in ("exceptions", "rules"):
        hits = [(i, r["expected"]) for i, r in enumerate(table.get(section, [])) if cases.matches(r["when"], args)]
        if hits:
            outcome = {"result": hits[0][1]} if all(v == hits[0][1] for _, v in hits) else {"status": "conflict"}
            return f"{section}/{hits[0][0]}", outcome
    return "otherwise", {"result": table["otherwise"]} if "otherwise" in table else {"status": "unmapped"}


def observe(table, args):
    return winning_clause(table, args)[1]


def differences(left, right, types):
    """Partition both input spaces using boundaries and argument relations from both policies."""
    groups = []
    for table in (left, right):
        groups.extend(table.get("exclude", []))
        for section in ("rules", "exceptions"):
            groups.extend(r["when"] for r in table.get(section, []))
        for i, domain in enumerate(table["domains"]):
            if types[i] in cases.NUMERIC:
                for value in (domain.values() if isinstance(domain, dict) else domain):
                    groups.append([[i, "==", value]])
    seen, conflicts = set(), {}
    for table in (left, right):
        axes = readiness.partitions(types, table["domains"], groups)
        for args in itertools.product(*axes):
            if args in seen:
                continue
            if len(seen) >= readiness.LIMIT:
                raise OverflowError("Split the joint review above 65,536 inputs")
            seen.add(args)
            a, before = winning_clause(left, args)
            b, after = winning_clause(right, args)
            if before != after and (a, b) not in conflicts:
                conflicts[a, b] = dict(arguments=list(args), outcomes=[before, after], clauses=[a, b])
                if len(conflicts) >= 64:
                    raise OverflowError("Split the joint review at 64 conflicting clause pairs")
    return len(seen), list(conflicts.values())


def preflight(root, spec, document):
    binding, rule = spec.get("requirement_text"), spec.get("strengthen")
    if not isinstance(binding, dict):
        raise ValueError("Specify requirement_text.path and arguments")
    if "references" not in binding:
        return single(root, binding, rule, document)
    primary = dict(binding)
    refs = primary.pop("references")
    if not isinstance(refs, list) or not 1 <= len(refs) <= 7:
        raise ValueError("Provide 1 to 7 additional requirement documents")
    reports, files = [], []
    for entry in [primary, *refs]:
        report = single(root, entry, rule, document)
        path = root / report["path"]
        if any(path.samefile(f) for f in files):
            raise ValueError("Use distinct requirement documents")
        files.append(path)
        reports.append(report)

    main = reports[0]
    issues = [dict(issue, path=r["path"]) for r in reports for issue in r["issues"]]
    comparisons = []
    valid = [r for r in reports if not r["issues"]]
    # Equality of complete contracts is transitive. Compare each to one valid anchor.
    for other in valid[1:]:
        anchor = valid[0]
        paths = [anchor["path"], other["path"]]
        try:
            count, conflicts = differences(anchor["decision"], other["decision"], rule["parameters"])
        except OverflowError as exc:
            issues.append(dict(kind="limit", problem=str(exc), documents=paths))
            continue
        comparisons.append(dict(documents=paths, combinations=count, conflicts=len(conflicts)))
        for diff in conflicts:
            locations = [dict(r["sources"][clause], path=r["path"])
                         for r, clause in zip((anchor, other), diff["clauses"])]
            inputs = dict(zip(binding["arguments"], diff["arguments"]))
            question = readiness.QUESTIONS["contradiction"][int(any(re.search("[가-힣]", r["text"]) for r in locations))]
            issue = dict(kind="contradiction", problem="Documents disagree on the same input",
                         locations=locations, inputs=inputs, question=question, **diff)
            issue["id"] = readiness.digest(issue)[:16]
            issues.append(issue)
    return dict(main, issues=issues, references=reports[1:], comparisons=comparisons,
                status="blocked" if issues else "ready")


def single(root, binding, rule, document):
    if (not isinstance(binding, dict) or set(binding) not in ({"path", "arguments"}, {"path", "arguments", "resolution"})
            or not isinstance(rule, dict) or not {"parameters", "returns"} <= rule.keys()):
        raise ValueError("Specify requirement_text.path, arguments and typed strengthen parameters and returns")
    path = document(root, binding["path"])
    if path != root / binding["path"] or path.suffix.lower() not in (".txt", ".md"):
        raise ValueError("Use a direct UTF-8 .txt or .md requirements file")
    if path.stat().st_size > 65536:
        raise ValueError("Split the requirements file above 64 KiB")
    raw = path.read_bytes()
    return readiness.evaluate(raw, binding, rule["parameters"], rule["returns"], extract)


def review(root, spec, document, extract_only=False):
    output = preflight(root, spec, document)
    rule = spec["strengthen"]
    table, links, issues = output["decision"], output["sources"], output["issues"]
    output["status"] = "blocked"
    if issues:
        return output
    # Neither the candidate table nor its examples may supply missing source information.
    contract = dict(parameters=rule["parameters"], returns=rule["returns"])
    try:
        source_grid = cases.plan(dict(contract, decision=table))
    except ValueError as exc:
        issues.append(dict(problem=f"Source rules: {exc}"))
        return output
    if extract_only:
        output["status"] = "draft"
        return output
    candidate = rule.get("decision")
    if not isinstance(candidate, dict):
        issues.append(dict(problem="Missing or invalid decision table"))
        return output
    try:
        actual_grid = cases.plan(dict(contract, decision=candidate))
    except ValueError as exc:
        # Even an invalid table may have dropped an entire source section.
        for path, ref in links.items():
            section, _, index = path.partition("/")
            rows = candidate.get(section)
            if section not in candidate or index and (not isinstance(rows, list) or int(index) >= len(rows)):
                issues.append(dict(ref, problem="Missing decision clause", clause=path))
        issues.append(dict(problem=f"Decision table: {exc}"))
        return output
    mapping, differences = compare(table, candidate, links)
    issues.extend(differences)
    output["lines"] = mapping
    if differences:
        for grid in (source_grid, actual_grid):
            for args, _ in grid["missing"]:
                required, actual = observe(table, args), observe(candidate, args)
                if key(required) != key(actual):
                    output["counterexample"] = dict(arguments=args, required=required, actual=actual)
                    return output
    else:
        output["status"] = "matched"
    return output


def bind(root, spec, document):
    if "_source_review" in spec:
        raise ValueError("Source review is derived by the verifier")
    if "requirement_text" not in spec:
        return
    review_result = review(root, spec, document)
    if review_result["status"] != "matched":
        issue = review_result["issues"][0]
        location = issue.get("path", review_result["path"]) + (f":{issue['line']}" if "line" in issue else "")
        if issue.get("locations") and "path" in issue["locations"][0]:
            location = ", ".join(f"{r['path']}:{r['line']}" for r in issue["locations"])
        raise ValueError(f"Source review blocked at {location}: {issue['problem']}. Run requirement_text.py for details")
    spec["_source_review"] = {k: review_result[k] for k in (
        "path", "sha256", "status", "lines", "review_id", "combinations", "resolved_sha256") if k in review_result}
    if "references" in review_result:
        spec["_source_review"]["references"] = [
            {k: r[k] for k in ("path", "sha256", "review_id", "resolved_sha256") if k in r}
            for r in review_result["references"]]


def main():
    from check_evidence import document, read
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--extract", action="store_true", help="Draft a table without consulting the supplied decision")
    args = parser.parse_args()
    try:
        spec = read(args.requirements).get(args.id)
        if not isinstance(spec, dict):
            raise ValueError("Missing check ID")
        report = review(args.requirements.resolve().parent, spec, document, args.extract)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return int(report["status"] == "blocked")


if __name__ == "__main__":
    raise SystemExit(main())
