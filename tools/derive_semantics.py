"""Derive paired one-field probes from supported, source-bound clauses only."""
import argparse
import json
import re

import intent_review as intent
import requirement_cases as cases
import requirement_text as language


NAME = r"[A-Za-z가-힣_][A-Za-z가-힣_0-9]*"
RANK = re.compile(
    rf"(?P<group>{NAME})별로 (?P<flag>{NAME}) 우선, (?P<score>{NAME}) (?P<direction>높은|낮은) 순, "
    rf"id (?P<tie>작은|큰) 순이며 (?P=flag) 미기록은 일반과 같고 같은 (?P<owner>{NAME})는 "
    r"첫 건만 남긴 뒤 (?P<limit>한|두|세|네|[1-9][0-9]?)\s*건까지 선정(?:한다)?")
DECISION = re.compile(
    r"(.+?)(?:일 때만 허용(?:한다)?|이면 허용하고 그 외에는 거부한다)"
    r"|if (.+?), return true, otherwise return false", re.I)


# Quoted labels are data, including spaces, commas and words such as "or".
LABEL = r'("(?:[^"\\]|\\.)*")'
CHOICES = re.compile(
    rf"{NAME}?(?:이|가) {LABEL} 또는 {LABEL}이면 허용하고 그 외에는 거부한다"
    rf"|if {NAME} is {LABEL} or {LABEL}, return true, otherwise return false", re.I)


def categorical(match, inputs, wanted, columns):
    if columns is not None:
        raise ValueError("quoted labels require scalar string inputs")
    labels = [json.loads(value) for value in match.groups() if value is not None]
    if labels[0] == labels[1] or not all(cases.valid_value("string", x) for x in labels):
        raise ValueError("need two distinct string labels")
    # The explicit 'otherwise' branch covers other strings. Use fresh synthetic negatives.
    others = (f"other-{i}" for i in range(132))
    if inputs is None:
        inputs = [labels[0], next(v for v in others if v not in labels)]
    if not all(cases.valid_value("string", x) for x in inputs):
        raise ValueError("expected string inputs")
    wanted = checked(inputs, wanted, lambda x: x in labels)
    if all(label in inputs for label in labels):
        raise ValueError("keep one equivalent label available for a fresh input")
    same = next(label for label in labels if label not in inputs)
    contrast = next(v for v in others if v not in labels and v not in inputs)
    return inputs, wanted, [dict(case=wanted.index(True)+1, path=[], same=same, contrast=contrast, expected=False)]


def columns_for(rows, columns):
    if columns is None:
        if not isinstance(rows[0], dict):
            raise ValueError("provide source names mapped to array columns")
        columns = {name: name for name in sorted(rows[0])}
    if (not isinstance(columns, dict) or not columns or len(columns) > 8
            or not all(re.fullmatch(NAME, name) for name in columns)
            or not all(type(c) is int and c >= 0 or isinstance(c, str) and c for c in columns.values())
            or len(set(columns.values())) != len(columns)):
        raise ValueError("expected distinct named columns")
    for row in rows:
        for key in columns.values():
            if not (isinstance(row, list) and type(key) is int and key < len(row)
                    or isinstance(row, dict) and isinstance(key, str) and key in row):
                raise ValueError(f"missing column {key!r}")
    return columns


def checked(rows, wanted, predict):
    predictions = list(map(predict, rows))
    if len(set(map(language.key, predictions))) < 2:
        raise ValueError("need anchors with distinguishing predictions")
    for i, prediction in enumerate(predictions):
        if wanted is not None and language.key(prediction) != language.key(wanted[i]):
            raise ValueError(f"anchor {i+1} disagrees with the source prediction")
    return predictions


def numeric(claim, inputs, wanted, columns):
    """Use the nearest unused integer witnesses on either side of each decision."""
    decision = DECISION.fullmatch(claim)
    if decision:
        condition = decision[1] or decision[2]
        if inputs is None:
            # Discover only literal subject names. The shared parser owns the comparisons.
            names = re.findall(r"([A-Za-z가-힣_][A-Za-z가-힣_0-9]*?)(?:은|는|이|가)?\s+"
                               r"(?=is\s|[<>]|-?\d+\s*(?:이상|이하|미만|초과))", condition, re.I)
            mapping = columns_for([dict.fromkeys(names)], None)
        else:
            mapping = columns_for(inputs, columns)
        names = sorted(mapping)
        groups = language.predicates(condition, names, ["int"] * len(names), {})

        def values(row):
            return [row[mapping[n]] for n in names]
    else:
        bound = intent.bound(claim)
        if (columns is not None or not bound or not re.fullmatch(NAME, bound[0])
                or intent.AMBIGUOUS.search(claim) or bound[0] in ("약", "대략", "about", "around", "approximately")
                or bound[2] != int(bound[2])):
            raise ValueError("unsupported or ambiguous clause, supply reviewed probes")
        name, op, limit = bound
        names, mapping = [name], {name: None}
        limit = int(limit)
        groups = [[[0, op, limit]]]

        def values(row):
            return [row]

    # Each predicate needs an independently observable contrast. Do not silently
    # skip a masked term or pretend a partial interpretation covers the clause.
    terms = [term for group in groups for term in group]
    if (len(terms) != len(names) or {t[0] for t in terms} != set(range(len(names)))
            or any(op not in ("<", "<=", ">", ">=") or not cases.valid_value("int", n)
                   for _, op, n in terms)):
        raise ValueError("use one literal integer inequality per input field")
    if inputs is None:
        if decision:
            # For AND start with all predicates true, for OR start with all false.
            # Flip one field at a time to make its contribution observable.
            base, opposite = {}, {}
            for i, op, n in terms:
                delta = 1 if op.startswith(">") else -1
                yes, no = (n, n-delta) if "=" in op else (n+delta, n)
                base[names[i]], opposite[names[i]] = (yes, no) if len(groups) == 1 else (no, yes)
            inputs = [base] + [{**base, name: opposite[name]} for name in names]
        else:
            inputs = list(range(limit-2, limit+3))
    if not all(cases.valid_value("int", v) for row in inputs for v in values(row)):
        raise ValueError("integer inputs required")

    def predict(args):
        return any(cases.matches(group, args) for group in groups)

    wanted = checked(inputs, wanted, lambda row: predict(values(row)))
    used = {language.key(values(row)) for row in inputs}
    result = []
    for i, _, limit in terms:
        field = mapping[names[i]]
        path = [] if field is None else [field]
        for case, row in enumerate(inputs, 1):
            args = values(row)
            # Skip rows whose other fields mask this condition.
            if predict(args[:i] + [limit-1] + args[i+1:]) == predict(args[:i] + [limit+1] + args[i+1:]):
                continue
            found = {}
            for distance in range(len(used) + 3):
                for value in (limit - distance, limit + distance):
                    if not cases.valid_value("int", value):
                        continue
                    changed = args[:i] + [value] + args[i+1:]
                    fingerprint = language.key(changed)
                    if fingerprint not in used:
                        found.setdefault(predict(changed), (value, fingerprint))
                if len(found) == 2:
                    break
            if len(found) == 2:
                original = wanted[case-1]
                result.append(dict(case=case, path=path, same=found[original][0],
                                   contrast=found[not original][0], expected=not original))
                used.update(v[1] for v in found.values())
                break
        else:
            raise ValueError(f"cannot distinguish {names[i]} with fresh integer inputs")
    return inputs, wanted, result


def ranked(match, inputs, wanted, columns):
    """Rank eligible rows independently. An absent flag belongs to the ordinary tier."""
    fields = [match[n] for n in ("group", "flag", "score", "owner")] + ["id"]
    direction = -1 if match["direction"] == "높은" else 1
    if inputs is None:
        # One synthetic route per anchor. The second has competing jobs for one owner.
        inputs = [[dict(zip(fields, (route, int(j == 2), 10 + direction*j, owner, offset+j+1)))
                    for j, owner in enumerate(owners)] for route, offset, owners in
                   [("A", 0, [1, 2, 3]), ("B", 3, [1, 1, 2])]]
    if any(not isinstance(rows, list) or not 1 <= len(rows) <= 128 for rows in inputs):
        raise ValueError("each ranking anchor needs 1 to 128 eligible rows")
    mapping = columns_for([row for rows in inputs for row in rows], columns)
    if len(set(fields)) != 5 or set(mapping) != set(fields):
        raise ValueError(f"map exactly these distinct fields: {fields}")
    route, flag, score, owner, ident = (mapping[n] for n in fields)
    words = {"한": 1, "두": 2, "세": 3, "네": 4}
    count = int(words.get(match["limit"], match["limit"]))
    tie = 1 if match["tie"] == "작은" else -1
    for rows in inputs:
        if (any(type(row[ident]) is not int or type(row[score]) is not int
                or type(row[owner]) not in (str, int) or type(row[route]) not in (str, int)
                or row[flag] is not None and (type(row[flag]) is not int or row[flag] not in (0, 1))
                for row in rows)
                or len({r[route] for r in rows}) != 1 or len({r[ident] for r in rows}) != len(rows)):
            raise ValueError("use one route, distinct integer IDs, integer scores, known owners and 0/1/null flags")

    def predict(rows):
        winners = {}
        for row in sorted(rows, key=lambda r: (r[flag] != 1, direction*r[score], tie*r[ident])):
            winners.setdefault(row[owner], row[ident])
        return list(winners.values())[:count]

    wanted = checked(inputs, wanted, predict)
    used = set(map(language.key, inputs))
    result = []
    for case, rows in enumerate(inputs, 1):
        for index, row in enumerate(rows):
            if row[flag] == 1:
                continue
            same = None if row[flag] == 0 else 0
            variants = []
            for value in (same, 1):
                changed = rows.copy()
                changed[index] = row.copy()
                changed[index][flag] = value
                variants.append(changed)
            keys = set(map(language.key, variants))
            expected = predict(variants[1])
            if keys.isdisjoint(used) and expected != wanted[case-1]:
                result.append(dict(case=case, path=[index, flag], same=same, contrast=1, expected=expected))
                used.update(keys)
                break
        else:
            raise ValueError(f"anchor {case} needs a fresh priority change that affects the selected IDs")
    return inputs, wanted, result


def derive(claim, config, inputs, wanted):
    if config.get("derive") is not True or set(config) - {"derive", "columns"}:
        raise ValueError("expected derive=true and optional columns")
    if (inputs is not None and not 1 <= len(inputs) <= 128) or len(claim) > 512:
        raise ValueError("split automatic derivation into smaller obligations")
    text = " ".join(claim.split()).removesuffix(".")
    labels = CHOICES.fullmatch(text)
    if labels:
        return categorical(labels, inputs, wanted, config.get("columns"))
    match = RANK.fullmatch(text)
    if match:
        return ranked(match, inputs, wanted, config.get("columns"))
    return numeric(text, inputs, wanted, config.get("columns"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("claim", help="One complete requirement. Test data is synthetic.")
    args = parser.parse_args()
    try:
        rows = list(intent.clauses(args.claim))
        if len(rows) != 1 or rows[0]["kind"] in ("default", "example", "withdraw"):
            raise ValueError("supply one binding clause")
        claim = rows[0]["claim"]
        inputs, wanted, groups = derive(claim, {"derive": True}, None, None)
        print(json.dumps(dict(status="draft", claim=claim, inputs=inputs, expected=wanted,
                              groups=groups, execution="pending"), ensure_ascii=False, indent=2))
    except ValueError as exc:
        print(json.dumps(dict(status="blocked", reason=str(exc)), ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
