"""Select verification from declared facts and audited outcomes, without running checks."""

from risk_detection import detect

SCOPES = ("spelling", "formatting", "local", "integration", "cross-system")
GUIDANCE = {
    "direct": "Compare the requested edit and preserved material.",
    "focused": "Check the outcome, a plausible failure and preserved behavior.",
    "expanded": "Also test affected dependencies, a distinguishing case and the integrated outcome.",
}
LEVELS = tuple(GUIDANCE)


def validate(key, spec, specs):
    estimate = spec.get("estimate_ms")
    if "estimate_ms" in spec and (type(estimate) is not int or not 1 <= estimate <= 86400000):
        raise ValueError(f"{key}: estimate_ms must be an integer from 1 to 86400000")
    if spec.get("scope", "local") not in SCOPES:
        raise ValueError(f"{key}: unknown scope, choose from {SCOPES}")
    if "request" in spec and (not isinstance(spec["request"], str) or not spec["request"].strip()):
        raise ValueError(f"{key}: request must be nonempty text")
    risks = spec.get("risks", [])
    if ("risk" in spec or not isinstance(risks, list)
            or not all(isinstance(r, str) and r and r == r.strip() for r in risks)
            or len(set(risks)) != len(risks)):
        raise ValueError(f"{key}: risks must list distinct nonempty reasons")
    if "risk_check" in spec:
        parent = spec["risk_check"]
        if (parent not in spec.get("depends_on", []) or not isinstance(specs[parent], dict)
                or "control" not in specs[parent]):
            raise ValueError(f"{key}: risk_check must name a direct prerequisite with a control")


def control_gap(spec, strict=False, signals=None):
    if "control" in spec:
        return None
    if strict:
        return "Missing required control case"
    if "risk_check" in spec:
        return None
    if signals is None:
        signals = detect(spec)
    if spec.get("risks") or spec.get("scope") == "cross-system" or signals:
        cause = ", ".join(f"{s['category']} in {s['field']}" for s in signals)
        message = "Missing risk control: declare control or link a controlled prerequisite via risk_check"
        return f"{message} ({cause})" if cause else message
    return None


def select(spec, escalated=False, strict=False, signals=None):
    """A mechanical label cannot suppress stronger evidence or a reported problem."""
    scope = spec.get("scope", "local")
    reasons = list(spec.get("risks", []))
    decisions = {"condition", "boundary", "added_boundary", "removed_boundary", "exception"}
    if any(decisions.intersection(entry.get("semantic", {}).get("kinds", []))
           for entry in spec.get("_code", {}).values()):
        reasons.append("decision or exception change")
    if signals is None:
        signals = detect(spec)
    reasons.extend("detected " + signal["category"] for signal in signals)
    if scope in ("integration", "cross-system"):
        reasons.append(scope)
    if spec.get("depends_on"):
        reasons.append("prerequisites")
    if spec.get("removed_targets"):
        reasons.append("removed targets")
    reasons.extend(field for field in ("build", "modules", "children", "tasks", "mutations") if field in spec)
    if escalated:
        reasons.append("unresolved evidence")
    if reasons:
        return "expanded", reasons
    if (scope in ("spelling", "formatting") and not strict
            and spec.get("mode", "exact") == "exact" and "proof" in spec
            and not any(k in spec for k in ("run", "control", "when"))
            and isinstance(spec.get("targets"), list) and len(spec["targets"]) == 1):
        return "direct", [scope]
    return "focused", ["local verification"]


def checks(spec, gap):
    result = ["trusted execution" if "run" in spec else "current snapshot",
              spec.get("mode", "exact")]
    if "run" in spec and "build" not in spec and any(e.get("points") for e in spec.get("_code", {}).values()):
        result.append("changed Python execution points")
    if "build" in spec and any(e.get("compiled_lines") for e in spec.get("_code", {}).values()):
        result.append("changed compiled source lines")
    if any(e.get("conditions") or any(p.get("conditions") for p in (e.get("points") or {}).values())
           for e in spec.get("_code", {}).values()):
        result.append("both decisions and adjacent integer boundaries")
    if "_stage_trace" in spec:
        result.append("trace all reviewed obligations through plan, design and rotated execution")
        if "semantics" in spec["_stage_trace"]:
            result.append("verify equivalent and contrasting inputs with --semantic-replay")
        if "derived" in spec["_stage_trace"]:
            result.append("review source-derived probes for " + ", ".join(sorted(spec["_stage_trace"]["derived"])))
    if "_intent_review" in spec:
        result.append("review intent clauses, preserved obligations and check links")
    if "intent_change" in spec:
        result.append("latest request, independent result and per-field reversal runs")
    if "mutations" in spec:
        result.append("isolated mutation trials and stable controls")
    if "strengthen" in spec:
        result.append("replay survivors with independent generated regression cases")
        if isinstance(spec["strengthen"], dict) and "decision" in spec["strengthen"]:
            result.append("check allowed argument combinations and requirement boundaries on the original")
    if "_source_review" in spec:
        result.append("resolve requirement conflicts, missing outcomes and ambiguous wording before implementation")
        result.append("compare decision clauses with the original requirement text")
        if spec["_source_review"].get("references"):
            result.append("compare outcomes across all linked requirement documents")
    if "boundary_cases" in spec:
        result.append("independent boundary expectations for this check")
    if "when" in spec:
        result.append("applicability")
    if spec.get("depends_on"):
        result.append("current prerequisites")
    if gap or "control" in spec:
        result.append("control")
    if "risk_check" in spec:
        result.append("control via " + spec["risk_check"])
    for field, label in (("build", "build and process image"), ("modules", "module calls"),
                         ("children", "process tree"), ("tasks", "task oracle")):
        if field in spec:
            result.append(label)
    for field, label in (("observer", "external effects"), ("receiver", "writer and delivery"),
                         ("processing", "committed state")):
        if field in spec.get("tasks", {}):
            result.append(label)
    return result


def plan(specs, order, strict=False, results=None, audit=None):
    """Use only audited outcomes for reuse. An unattempted check alone is not a failure."""
    rows, gaps = {}, {}
    actions = audit.get("recovery", {}) if audit else {}
    for key in order:
        spec = specs[key]
        action = actions.get(key, {})
        waiting = action.get("waiting_for", [])
        escalated = bool(action and (key in results or action.get("reported_by")))
        signals = detect(spec)
        level, reasons = select(spec, escalated, strict, signals)
        gap = control_gap(spec, strict, signals)
        if results is not None and not action:
            step = "reuse" if results[key]["status"] == "PASS" else "not-applicable"
        elif gap:
            gaps[key] = gap
            step = "define-control"
        elif waiting:
            step = "wait"
        else:
            step = action.get("action", "verify")
        rows[key] = dict(level=level, reasons=reasons, checks=checks(spec, gap),
                         depends_on=spec.get("depends_on", []), action=step)
        code = spec.get("_code", {})
        rows[key]["code"] = dict(compared=len(code), changed=sum(entry["changed"] for entry in code.values()))
        changes = {name: entry["semantic"] for name, entry in code.items() if "semantic" in entry}
        if changes:
            rows[key]["semantic"] = changes
        if signals:
            rows[key]["signals"] = signals
    highest = max((item["level"] for item in rows.values()), key=LEVELS.index)
    guidance = {level: GUIDANCE[level] for level in LEVELS[:LEVELS.index(highest) + 1]}
    return dict(level=highest, plan=rows, gaps=gaps, guidance=guidance)
