"""Dependency-safe scheduling. Costs affect dispatch only, never permission to skip a check."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import median

import code_risk
import verification_learning as learning
import semantic_risk
import verification_policy as policy
from requirement_readiness import digest


def profile(key, spec, node, inventory):
    """Preserve the normal policy. Record guard identities without storing source text."""
    names = sorted(node["files"])
    guards, signals = [], policy.detect(dict(spec, targets=names))
    for name in names:
        suffix = Path(name).suffix.lower()
        if suffix not in code_risk.SUFFIXES:
            continue
        if name not in inventory:
            raise ValueError(f"{key}: use the regular evidence workflow for code outside the inventory: {name}")
        body = inventory[name]
        analyzer = (code_risk.python_events if suffix in (".py", ".pyw") else
                    code_risk.sql_events if suffix == ".sql" else code_risk.brace_events)
        seen = set()
        try:
            events = list(analyzer(body))
        except SyntaxError as exc:
            raise ValueError(f"{key}: cannot analyze {name} at line {exc.lineno}") from exc
        for event, line in events:
            category, rule, _ = event
            if rule == "guard":
                guards.append(digest([name, event]))
            elif (category, rule) not in seen:
                signals.append(dict(category=category, field="code", rule=rule, path=name, line=line))
                seen.add((category, rule))
    level, reasons = policy.select(spec, signals=signals)
    resources = spec.get("resources", [])
    if not isinstance(resources, list) or not all(isinstance(r, str) and r.strip() == r and r for r in resources):
        raise ValueError(f"{key}: resources must list nonempty shared resource names")
    estimate = spec.get("estimate_ms")
    return dict(level=level, reasons=reasons, signals=signals, guards=sorted(guards),
                high=bool(spec.get("risks") or signals or spec.get("scope") == "cross-system"),
                resources=sorted(set(resources) | ({"compiler"} if "build" in spec else set())),
                control="control" in spec, risk_check=spec.get("risk_check"), estimate_ms=estimate)


def weight_for(high, level):
    return 12 if high else 3 if level == "expanded" else 1


def assess(nodes, order, old):
    """Transfer source risk to its executable consumers and refresh required controls."""
    assessment, mandatory, sources = {}, set(), {}
    for key in order:
        node = nodes[key]
        profile = node["verification"]
        prior = old.get(key, {}).get("verification", {})
        removed = Counter(prior.get("guards", [])) - Counter(profile["guards"])
        causes = list(profile["reasons"])
        high = profile["high"] or bool(removed)
        if removed:
            causes.append("removed access guard")
        inherited = set()
        for parent in node["depends_on"]:
            inherited.update(sources.get(parent, ()))
        if "test" not in node:
            sources[key] = inherited | ({key} if high else set())
            continue
        if inherited:
            high = True
            causes.extend("risk from " + name for name in sorted(inherited))
        if high:
            if not profile["control"] and not profile["risk_check"]:
                raise ValueError(f"{key}: missing risk control. Add control or a controlled risk_check prerequisite")
            mandatory.add(key)
            if profile["risk_check"]:
                mandatory.add(profile["risk_check"])
        weight = weight_for(high, profile["level"])
        assessment[key] = dict(weight=weight, reasons=causes)
    uncovered = set().union(*sources.values()) if sources else set()
    for k in assessment:
        for parent in nodes[k]["depends_on"]:
            uncovered.difference_update(sources.get(parent, ()))
    if uncovered:
        raise ValueError(f"Risk without an executable consumer: {sorted(uncovered)}")
    for key in mandatory:
        if key not in assessment:
            raise ValueError(f"{key}: a mandatory control must be executable")
        if assessment[key]["weight"] < 12:
            assessment[key].update(weight=12, reasons=["required risk control"])
    return assessment, mandatory


def cost(node, history):
    hints = node["verification"]
    if hints["estimate_ms"]:
        return hints["estimate_ms"], "declared"
    if history:
        return round(median(history)), "measured"
    trials = 4 * len(node["edges"])
    if len(node["edges"]) != 1 or node["edges"][0]["sha256"] != node["files"]:
        trials += 1
    return trials * (300 if "compiler" in node else 80), "default"


def serial_optimum(tasks):
    """Subset DP minimizes sum(weight * finish) for a serial run under precedence constraints."""
    names = list(tasks)
    bits = {k: 1 << i for i, k in enumerate(names)}
    parents = {k: sum(bits[p] for p in tasks[k]["after"]) for k in names}

    @lru_cache(None)
    def solve(left):
        if not left:
            return 0, ()
        weight = sum(tasks[k]["weight"] for k in names if left & bits[k])
        options = []
        for k in names:
            if left & bits[k] and not left & parents[k]:
                score, order = solve(left ^ bits[k])
                options.append((score + weight * tasks[k]["ms"], (k, *order)))
        return min(options)

    return solve((1 << len(names))-1)[1]


def available(tasks, priority, pending, running, done, jobs, deferred=None):
    occupied = {resource for k in running for resource in tasks[k]["resources"]}
    chosen = []
    for key in priority:
        if len(running)+len(chosen) >= jobs:
            break
        if key not in pending or not done.issuperset(tasks[key]["after"]):
            continue
        if occupied.isdisjoint(tasks[key]["resources"]):
            chosen.append(key)
            occupied.update(tasks[key]["resources"])
    if deferred is not None and chosen and len(running) + len(chosen) == jobs:
        for key in pending.difference(chosen):
            if done.issuperset(tasks[key]["after"]) and occupied.isdisjoint(tasks[key]["resources"]):
                deferred.add(key)
    return chosen


def simulate(tasks, priority, jobs):
    pending, running, done = set(tasks), {}, set()
    timeline = {}
    now = 0
    while pending or running:
        for k in available(tasks, priority, pending, running, done, jobs):
            pending.remove(k)
            running[k] = now + tasks[k]["ms"]
            timeline[k] = [now, running[k]]
        if not running:
            raise ValueError("No feasible order for the selected checks")
        now = min(running.values())
        for k in list(running):
            if running[k] == now:
                done.add(k)
                del running[k]
    score = sum(tasks[k]["weight"] * (finish + now) for k, (_, finish) in timeline.items())
    return score, now, timeline


def optimize(tasks, jobs, budget, strategy="auto"):
    # tasks arrive in topological order. Use a stable portfolio, including the input order.
    tail, urgency = {}, {}
    for k in reversed(tasks):
        task = tasks[k]
        tail[k] = tail.get(k, 0) + task["ms"]
        urgency[k] = max(urgency.get(k, 0), task["weight"])
        for p in task["after"]:
            tail[p] = max(tail.get(p, 0), tail[k])
            urgency[p] = max(urgency.get(p, 0), urgency[k])
    if strategy == "declared":
        candidates = {"declared": list(tasks)}
    elif jobs == 1 and len(tasks) <= 12:
        candidates = {"exact-serial": list(serial_optimum(tasks))}
    else:
        candidates = {
            "risk-per-ms": sorted(tasks, key=lambda k: (-urgency[k]/tasks[k]["ms"], -tail[k])),
            "critical-path": sorted(tasks, key=lambda k: (-tail[k], -urgency[k])),
            "risk-first": sorted(tasks, key=lambda k: (-urgency[k], tasks[k]["ms"])),
            "shortest": sorted(tasks, key=lambda k: tasks[k]["ms"]),
            "declared": list(tasks),
        }
    choices = []
    for method, priority in candidates.items():
        score, elapsed, timeline = simulate(tasks, priority, jobs)
        excess = max(0, elapsed-budget) if budget is not None else 0
        choices.append((excess, score, elapsed, method, priority, timeline))
    excess, score, elapsed, method, priority, timeline = min(choices)
    return dict(jobs=jobs, strategy=strategy, method=method, estimate_ms=elapsed, work_ms=sum(t["ms"] for t in tasks.values()),
                budget_ms=budget, over_budget_ms=excess, priority=priority, tasks=tasks, timeline=timeline)


def make(nodes, order, selected, risk, histories, jobs, budget, strategy, learned, current, prior):
    tasks, frontier = {}, {}
    for key in order:
        node = nodes[key]
        parents = sorted({p for parent in node["depends_on"] for p in frontier[parent]})
        if key not in selected:
            frontier[key] = parents
            continue
        frontier[key] = [key]
        ms, source = cost(node, histories.get(key))
        tasks[key] = dict(risk[key], after=parents, ms=ms, source=source,
                          resources=node["verification"]["resources"])
        if learned and key in learned:
            learning.adjust(tasks[key], learned[key])
    if strategy in ("auto", "explore") and learned is not None:
        learning.explore(tasks, nodes, order, learned)
    if strategy == "auto" and (learned is not None or prior):
        semantic_risk.prioritize(tasks, current, prior, learned or {})
    return optimize(tasks, jobs, budget, strategy)


def advisory(specs, order, output):
    """Order only actionable steps in the standard read-only audit. Preserve all recovery gates."""
    if output["gaps"] or output["coverage"]["status"] == "incomplete":
        return dict(blocked=True, priority=[])
    tasks, held = {}, []
    reach = semantic_risk.impact(specs, order, set(specs))
    for k in order:
        row, spec = output["plan"][k], specs[k]
        if row["action"] in ("reuse", "not-applicable"):
            continue
        if row["action"] not in ("verify", "recheck") or any(p in held for p in row["depends_on"]):
            held.append(k)
            continue
        high = bool(spec.get("risks") or row.get("signals") or spec.get("scope") == "cross-system")
        ms = spec.get("estimate_ms")
        if ms is None:
            ms = 300 if "build" in spec else 80 if "run" in spec else 5
        parents = [p for p in row["depends_on"] if p in tasks]
        tasks[k] = dict(after=parents, ms=ms, resources=[], weight=weight_for(high, row["level"]))
        semantic_risk.apply(tasks[k], row.get("semantic", {}), reach[k])
        if "semantic" in tasks[k]:
            row["impact"] = {field: value for field, value in tasks[k]["semantic"].items() if field != "changes"}
    result = optimize(tasks, 1, None)
    return dict(blocked=bool(held), held=held, priority=result["priority"], method=result["method"],
                estimate_ms=result["estimate_ms"], costs_ms={k: v["ms"] for k, v in tasks.items()},
                weights={k: v["weight"] for k, v in tasks.items()})
