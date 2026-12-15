"""Review literal user obligations before planning or reusing evidence."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

import requirement_text as language


# Split only a few unambiguous connectors outside quoted sentences.
JOIN = re.compile(r"(?<=하면서)\s+|(?<=하되)\s+|[;；]\s*|,\s+(?=단,|but\b|without\b)|"
                  r"\s+(?=without\b|and (?:keep|preserve|skip|do not|never)\b)", re.I)
SIGNALS = (
    ("withdraw", r"철회|취소해|제약을 삭제|\b(?:withdraw|revoke|drop the requirement)\b"),
    ("prohibit", r"금지|하지\s*마|안\s*(?:돼|되|됩)|말아|\b(?:never|without|do not|must not|cannot)\b"),
    ("preserve", r"유지|보존|그대로|\b(?:keep|preserve|retain|unchanged)\b"),
    ("constraint", r"이하|이상|미만|초과|최대|최소|이내|==|[<>]=?|\b(?:at most|at least|greater than|"
                   r"less than|must|limit|within|about)\b"),
    ("goal", r"개선|줄여|늘려|추가|구현|\b(?:improve|reduce|increase|add|implement)\b"),
)
AMBIGUOUS = re.compile(r"(?:약|대략|정도|around\b|about\b|approximately\b)\s*\d|\d+\s*(?:정도|쯤)", re.I)
NUMBER = r"(-?\d+(?:\.\d+)?)"


def text(value):
    return isinstance(value, str) and bool(value.strip())


# A marker applies to a whole sentence. Data supplied as an example or a
# configurable default must never be the authority for a pass condition.
CONTEXT = re.compile(r"^(?:(?P<example>(?:테스트 |검증 )?예시|(?:test )?example)|"
                     r"(?P<default>구현 기본값|implementation default))\s*[:：]", re.I)
DIRECTION = re.compile(r"오름차순|내림차순|\b(?:ascending|descending)\b", re.I)
SCHEDULE = re.compile(r"(?:(?:run|execute|schedule)\b[^.;/\n]{0,30}?\bat\s+|"
                      r"(?=[^.;/\n]{0,24}(?:실행|발송|계산|시작)))"
                      r"(?P<hour>\d{1,2})(?:시(?:\s*(?P<minute>\d{1,2})분)?에|:(?P<mm>\d{2})에?)", re.I)


def restrictions(value):
    """Recognize specific additional acceptance conditions, not arbitrary meaning."""
    result = set()
    for part in re.split(r" / |[;\n]", value):
        if re.search(r"직전[^.;/]{0,16}만(?:\s|$)|\bonly immediately before\b", part, re.I):
            result.add("immediately before only")
        for word in DIRECTION.findall(part.casefold()):
            result.add("ascending" if word in ("ascending", "오름차순") else "descending")
        for percent in re.findall(r"(?<![\d.])[-+]?\d+(?:\.\d+)?\s*%", part):
            result.add(percent.replace(" ", ""))
        for match in SCHEDULE.finditer(part):
            minute = match["minute"] or match["mm"] or "0"
            result.add(f"execution at {int(match['hour']):02}:{int(minute):02}")
    return result


def check_restrictions(check, active, items, contracts, issues):
    """Check whole text as well as linked excerpts, including previously unlinked suffixes."""
    authorized = set()
    for excerpt, details in contracts:
        authorized.update(details)
        for detail in sorted(restrictions(excerpt) - details):
            issues.append(f"contract: unsupported restriction {detail}")
    for key, row in active.items():
        details = restrictions(row["claim"])
        authorized.update(details)
        excerpt = items[key].get("check")
        if not text(excerpt):
            continue
        for contract_check, supported in contracts:
            if contract_check == excerpt:
                details.update(supported)
        for detail in sorted(restrictions(excerpt) - details):
            issues.append(f"{key}: unsupported restriction {detail}")
    for detail in sorted(restrictions(check) - authorized):
        issues.append(f"check: unsupported restriction {detail}")


def clauses(source):
    for line, _, sentence in language.sentences(source):
        marker = CONTEXT.match(sentence.strip())
        if marker:
            yield dict(line=line, claim=sentence.strip().removesuffix(".").strip(), kind=marker.lastgroup)
            continue
        parts = [sentence] if '"' in sentence else JOIN.split(sentence)
        for part in parts:
            claim = part.strip().removesuffix(".").strip()
            if not claim:
                continue
            kind = next((k for k, pattern in SIGNALS if re.search(pattern, claim, re.I)), "review")
            yield dict(line=line, claim=claim, kind=kind)


def bound(claim):
    """Only compare bare scalar limits for the same literal metric."""
    en = re.fullmatch(r"(.+?)\s+(is at most|is at least|is less than|is greater than|is)\s+" + NUMBER,
                      claim, re.I)
    if en:
        return en[1].casefold(), language.ENGLISH[en[2].lower()], Decimal(en[3])
    ko = re.fullmatch(r"(.+?)(?:은|는|이|가)?\s+" + NUMBER + r"\s*(이상|이하|미만|초과)", claim)
    if ko:
        return ko[1], language.KOREAN[ko[3]], Decimal(ko[2])
    symbolic = re.fullmatch(r"(.+?)\s*(<=|>=|==|<|>)\s*" + NUMBER, claim)
    if symbolic:
        return symbolic[1].casefold(), symbolic[2], Decimal(symbolic[3])


def satisfies(value, op, expected):
    if type(value) not in (int, float):
        return False
    value = Decimal(str(value))
    return {"==": value == expected, "<": value < expected, ">": value > expected,
            "<=": value <= expected, ">=": value >= expected}[op]


def limits(active, issues, advisories):
    ranges = {}
    for key, row in active.items():
        claim = row["claim"]
        if AMBIGUOUS.search(claim):
            issues.append(f"{key}: ambiguous threshold, specify the permitted range")
        if re.search(r"속도|성능|메모리|latency|performance|memory|speed", claim, re.I):
            advisories[key] = "Check workload, baseline and measurement method"
        limit = bound(claim)
        if limit:
            metric, op, value = limit
            low, high = ranges.setdefault(metric, ([], []))
            if op in (">", ">=", "=="):
                low.append((value, op == ">", key))
            if op in ("<", "<=", "=="):
                high.append((-value, op == "<", key))
    for metric, (low, high) in ranges.items():
        if low and high:
            a, strict_a, left = max(low)
            b, strict_b, right = max(high)
            if a > -b or (a == -b and (strict_a or strict_b)):
                issues.append(f"{left}, {right}: conflicting limits on {metric}")


def topics(claim):
    words = re.findall(r"[a-zA-Z][\w-]*|[가-힣]+", claim.casefold())
    return {re.sub(r"(?<=[가-힣])[은는이가을를]$", "", w) for w in words} - {
        "the", "a", "an", "is", "at", "of", "to", "and", "must", "limit", "requirement",
        "keep", "preserve", "withdraw", "revoke", "기존", "유지", "개선해", "줘", "철회해", "제한"}


def check_fields(change, turns, rows, items, issues):
    if change and change.get("latest") != turns[-1]:
        issues.append("Use the same latest file for intent_change")
    changes = change.get("changes", {})
    mapped = set()
    for key, row in rows.items():
        item = items.get(key)
        if not isinstance(item, dict) or "fields" not in item:
            continue
        fields = item["fields"]
        if not isinstance(fields, list) or not fields or row["turn"] != len(turns):
            issues.append(f"{key}: list fields only on the latest turn")
            continue
        for field in fields:
            if (not text(field) or field in mapped or not isinstance(changes.get(field), dict)
                    or changes[field].get("quote") != row["claim"]):
                issues.append(f"{key}: missing, duplicate or unrelated changed field")
            else:
                mapped.add(field)
                limit = bound(row["claim"])
                if limit and (field.casefold() != limit[0] or not satisfies(changes[field].get("after"), *limit[1:])):
                    issues.append(f"{key}: changed field violates scalar requirement")
    for field in sorted(changes.keys() - mapped):
        issues.append(f"{field}: unmapped change")

def linked(item, check):
    return text(item.get('check')) and item['check'].strip() in check


def history(rows, items, check, issues):
    active, advisories = {}, {}
    for key, row in rows.items():
        item = items.get(key)
        if not isinstance(item, dict):
            issues.append(f"{key}: missing clause")
            continue
        kind = item.get("kind")
        if (set(item) - {"claim", "kind", "check", "replaces", "withdraws", "fields"}
                or item.get("claim") != row["claim"]):
            issues.append(f"{key}: unsupported or altered claim")
        allowed = ("goal", "preserve", "prohibit", "constraint") if row["kind"] == "review" else (row["kind"],)
        if kind not in allowed:
            issues.append(f"{key}: incorrect intent category")
        if row["kind"] in ("default", "example"):
            if set(item) != {"claim", "kind"}:
                issues.append(f"{key}: nonbinding context cannot define a check or a change")
            continue
        withdrawal = kind == "withdraw"
        link = "withdraws" if withdrawal else "replaces"
        if ("replaces" if withdrawal else "withdraws") in item:
            issues.append(f"{key}: invalid change operation")
        if (not withdrawal and row["turn"] > 1 and "replaces" not in item
                and re.search(r"으로 변경|로 바꿔|대신|\binstead\b|\breplace\b", row["claim"], re.I)):
            issues.append(f"{key}: specify which earlier clause this replaces")
        if withdrawal or link in item:
            old = item.get(link)
            if (not text(old) or old not in active or active[old]["turn"] >= row["turn"]
                    or not topics(row["claim"]) & topics(active[old]["claim"])):
                issues.append(f"{key}: point {link} to a related, active earlier clause")
            else:
                del active[old]
        if not withdrawal:
            active[key] = row
        if (withdrawal or "check" in item) and not linked(item, check):
            issues.append(f"{key}: invalid check excerpt")
        elif "check" in item:
            source_limit, check_limit = bound(row["claim"]), bound(item["check"])
            if source_limit and check_limit and source_limit != check_limit:
                issues.append(f"{key}: scalar check differs from request")
    for key in active:
        if "check" not in items[key]:
            issues.append(f"{key}: missing check")
    if all(row["kind"] in ("default", "example") for row in rows.values()):
        issues.append("nonbinding context alone cannot define acceptance")
    limits(active, issues, advisories)

    return active, advisories


def review(root, spec, document, extract=False):
    rule = spec.get("intent_review")
    if not isinstance(rule, dict) or set(rule) - {"turns", "items", "assumptions"}:
        raise ValueError("Expected intent_review with turns, items and optional assumptions")
    turns = rule.get("turns")
    if not isinstance(turns, list) or not turns:
        raise ValueError("List user turn files in chronological order")
    sources, rows, seen = {}, {}, set()

    def load(name):
        path = document(root, name)
        data = path.read_bytes()
        sources[name] = hashlib.sha256(data).hexdigest()
        return path, data.decode("utf-8-sig")

    for turn, name in enumerate(turns, 1):
        path, source = load(name)
        parts = list(clauses(source))
        if not parts or path in seen:
            raise ValueError("Use separate nonempty turn files")
        seen.add(path)
        for i, row in enumerate(parts, 1):
            rows[f"{turn}.{i}"] = dict(row, turn=turn, path=name)
    if extract:
        return dict(status="draft", clauses=rows)
    if not text(spec.get("request")) or source.strip() != spec["request"].strip():
        raise ValueError("Latest intent turn differs from request")
    items = rule.get("items")
    assumptions = rule.get("assumptions", [])
    if not isinstance(items, dict) or not isinstance(assumptions, list) or not text(spec.get("check")):
        raise ValueError("Supply items by clause ID, a check and optional list of assumptions")
    issues = [f"{key}: unsupported claim" for key in items if key not in rows]
    active, advisories = history(rows, items, spec["check"], issues)
    contracts = []
    for i, assumption in enumerate(assumptions, 1):
        if not isinstance(assumption, dict) or set(assumption) != {"path", "quote", "check"}:
            raise ValueError("Each inferred preservation needs a path, quote and check")
        path, basis = load(assumption["path"])
        quote = assumption["quote"]
        # Keep exact multi-line quotes valid, but exclude labelled context before matching.
        evidence = basis
        for _, _, sentence in language.sentences(basis):
            if CONTEXT.match(sentence.strip()):
                evidence = evidence.replace(sentence, "")
        if (path in seen or not text(quote) or quote not in basis or quote not in evidence
                or not linked(assumption, spec["check"])):
            issues.append(f"assumption {i}: missing separate preservation evidence or check")
        else:
            contracts.append((assumption["check"], restrictions(quote)))

    check_restrictions(spec["check"], active, items, contracts, issues)
    check_fields(spec.get('intent_change', {}), turns, rows, items, issues)
    return dict(status="blocked" if issues else "matched", clauses=rows, active=list(active),
                assumptions=assumptions, issues=issues, advisories=advisories, sources=sources)


def bind(root, spec, document):
    if "intent_review" not in spec:
        return
    result = review(root, spec, document)
    if result["issues"]:
        raise ValueError("Intent review blocked: " + result["issues"][0] + ". Run intent_review.py for details")
    spec["_intent_review"] = dict(sources=result["sources"], active=result["active"],
                                  reader=hashlib.sha256(Path(language.__file__).read_bytes()).hexdigest(),
                                  tool=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def main():
    from check_evidence import document, read
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--extract", action="store_true", help="Read turns without the proposed mapping")
    args = parser.parse_args()
    try:
        spec = read(args.requirements).get(args.id)
        if not isinstance(spec, dict):
            raise ValueError("Missing check ID")
        if "intent_change" in spec and not args.extract:
            import intent_change
            if not all(isinstance(spec.get(k), list) and spec[k] and all(text(v) for v in spec[k])
                       for k in ("targets", "run")):
                raise ValueError("Declare intent_change run and targets")
            intent_change.validate(spec)
        result = review(args.requirements.resolve().parent, spec, document, args.extract)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result["status"] == "blocked")


if __name__ == "__main__":
    raise SystemExit(main())
