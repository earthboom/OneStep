"""Structural change signals for planning. No execution, raw source storage or proof of equivalence."""
import ast
from collections import Counter, defaultdict
from pathlib import Path
import re

import code_risk
from requirement_readiness import digest


# Relative to the existing verification tier. Never reduce its mandatory floor.
CREDIT = dict(layout=0, logic=.4, call=.5, result=.55, calculation=.6, condition=.7,
              boundary=.95, added_boundary=.7, removed_boundary=.85, exception=.8, interface=.8, added=.75, removed=.9, unknown=.75)


def python_features(source):
    tree = ast.parse(source)
    features, bounds = defaultdict(list), defaultdict(list)
    owners = {tree: ()}
    for node in ast.walk(tree):
        owner = owners[node]
        kind, value = None, node
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owner += (node.name,)
            kind = "interface"
            value = [type(node).__name__, [(k, ast.dump(v) if isinstance(v, ast.AST) else
                                           [ast.dump(i) for i in v] if isinstance(v, list) else v)
                                          for k, v in ast.iter_fields(node) if k != "body"]]
        elif isinstance(node, ast.Compare):
            # Preserve multiplicity and the operand, so adding a guard is distinct from moving a limit.
            left = node.left
            for op, right in zip(node.ops, node.comparators):
                anchor = digest([owner, ast.dump(left)])
                bounds[anchor].append(digest([type(op).__name__, ast.dump(right)]))
                left = right
        elif isinstance(node, (ast.If, ast.IfExp, ast.While, ast.Assert)):
            kind, value = "condition", node.test
        elif isinstance(node, (ast.BoolOp, ast.comprehension)) or type(node).__name__ == "Match":
            kind = "condition"
        elif isinstance(node, (ast.Raise, ast.ExceptHandler, ast.Try)) or type(node).__name__ == "TryStar":
            kind = "exception"
            if isinstance(node, ast.Try) or type(node).__name__ == "TryStar":
                value = [len(node.handlers), bool(node.orelse), bool(node.finalbody)]
        elif isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)):
            kind = "result"
        elif isinstance(node, (ast.BinOp, ast.AugAssign)):
            kind = "calculation"
        elif isinstance(node, (ast.Call, ast.Import, ast.ImportFrom)):
            kind = "call"
        if kind:
            features[kind + ":" + digest(owner)].append(ast.dump(value) if isinstance(value, ast.AST) else value)
        for child in ast.iter_child_nodes(node):
            owners[child] = owner
    return digest(ast.dump(tree)), features, dict(bounds)


PATTERNS = {
    "boundary": r"<=|>=|==|!=|(?<![<>])[<>](?![<>])",
    "condition": r"\b(if|switch|case|while|for|where|when)\b|&&|\|\||\?",
    "exception": r"\b(throw|catch|try|finally|except|raise)\b",
    "result": r"\b(return|yield)\b",
    "calculation": r"[+*/%]|-(?!>)",
    "call": r"\w+\s*\(",
}


def lexical_features(source, suffix):
    # File-level heuristics only. Keep literal changes visible without treating text as executable tokens.
    tokenizer = code_risk.SQL_TOKEN if suffix == ".sql" else code_risk.TOKEN
    masked = tokenizer.sub(lambda m: " " if m.lastgroup == "comment" else " L"+digest(m.group())+" ", source)
    features = defaultdict(list)
    for line in re.split("[;{}\\n]", masked):
        for kind, pattern in PATTERNS.items():
            if re.search(pattern, line, re.I):
                features[kind + ":" + digest(())].append(" ".join(line.split()))
    return digest(masked), features, {}


def snapshot(name, source):
    suffix = Path(name).suffix.lower()
    python = suffix in (".py", ".pyw")
    try:
        shape, features, bounds = python_features(source) if python else lexical_features(source, suffix)
    except (SyntaxError, RecursionError, OverflowError):
        return dict(content=digest(source), mode="unknown", shape=digest(source), features={}, bounds={})
    return dict(content=digest(source), mode="ast" if python else "tokens", shape=shape,
                features={k: digest(v) for k, v in features.items()}, bounds=bounds)


def compare(before, after):
    """Only Python structural sites participate in recovery matching."""
    if before == after:
        return None
    mode = (after or before)["mode"]
    sites, kinds = [], set()
    if not before or not after:
        kinds.add("added" if after else "removed")
    elif mode == "unknown" or before["mode"] != mode:
        kinds.add("unknown")
    elif mode == "ast" and before["shape"] == after["shape"]:
        kinds.add("layout")
    else:
        a, b = before["features"], after["features"]
        for key in sorted(a.keys() | b.keys()):
            if a.get(key) != b.get(key):
                kinds.add(key.split(":")[0])
                if mode == "ast":
                    sites.append(key)
        old, new = before["bounds"], after["bounds"]
        bounds = []
        for anchor in sorted(old.keys() | new.keys()):
            prior, current = Counter(old.get(anchor, [])), Counter(new.get(anchor, []))
            if current == prior:
                continue
            category = ("boundary" if current - prior and prior - current else
                        "added_boundary" if current - prior else "removed_boundary")
            kinds.add(category)
            bounds.append(category + ":" + anchor)
        if bounds:
            # A common enclosing return or branch alone is not a repeat of the same boundary change.
            sites = bounds + [k for k in sites if k.startswith(("interface:", "exception:"))]
        if not kinds:
            kinds.add("logic" if mode == "ast" else "unknown")
    return dict(mode=mode, kinds=sorted(kinds), sites=sites)


def differences(before, after):
    changed, sites = {}, set()
    for path in sorted(before.keys() | after.keys()):
        info = compare(before.get(path), after.get(path))
        if info:
            sites.update(digest([path, key]) for key in info.pop("sites"))
            changed[path] = info
    return changed, sites


def profiles(current):
    values = current.get("semantic", {})
    profiles = {}
    for key in current["order"]:
        node = current["checks"][key]
        scope = {name: values[name] for name in node["files"] if name in values}
        for parent in node["depends_on"]:
            scope.update(profiles[parent])
        profiles[key] = scope
    return profiles


def impact(nodes, order, executable):
    """Count each transitive consumer once even in diamonds."""
    children = {key: set() for key in order}
    linked = set()
    for key in order:
        if ("policy" in nodes[key] or "_source_review" in nodes[key]
                or any(p in linked for p in nodes[key].get("depends_on", []))):
            linked.add(key)
    for key in reversed(order):
        for p in nodes[key].get("depends_on", []):
            if key in executable:
                children[p].add(key)
            children[p].update(children[key])
    return {k: (len(children[k]), k in linked) for k in order}


def apply(task, changes, reach, similar=False, source="git"):
    if not changes:
        return
    downstream, policy = reach
    kinds = {kind for item in changes.values() for kind in item["kinds"]}
    score = max(CREDIT[kind] for kind in kinds)
    exploration = task.get("exploration", {})
    base = exploration.get("base_weight", task["weight"])
    # New code already has novelty credit. Replace that term and cap competing wait credit.
    credits = dict(change=score * base,
                   downstream=min(downstream, 3) * .1 * base if score else 0,
                   policy=.15 * base if policy and score else 0,
                   similarity=.4 * base if similar else 0,
                   recovery=exploration.get("history_bonus", 0),
                   delay=min(.25 * base, exploration.get("delay_bonus", 0)))
    weight = round(base + sum(credits.values()), 4)
    task["semantic"] = dict(source=source, changes=changes, downstream=downstream, policy_linked=policy,
                            similar_recovery=similar, prior_weight=task["weight"], base_weight=base,
                            credits={k: round(v, 4) for k, v in credits.items() if v}, capped=weight > 2.75 * base)
    task["weight"] = min(2.75 * base, weight)


def prioritize(tasks, current, prior, rows):
    now = profiles(current)
    previous = profiles(prior) if prior and "semantic" in prior else {}
    reach = impact(current["checks"], current["order"], {k for k, n in current["checks"].items() if "test" in n})
    for key, task in tasks.items():
        row = rows.get(key, {})
        before = previous.get(key, row.get("profile"))
        if before is None:
            continue
        changes, sites = differences(before, now[key])
        similar = any(sites.intersection(keys) for rev, keys in row.get("sites", {}).items()
                      if rev != row.get("pending"))
        apply(task, changes, reach[key], similar, "baseline" if key in previous else "learning")

def validate(row, valid_hash):
    profile, sites = row.get("profile", {}), row.get("sites", {})
    if not isinstance(profile, dict) or not isinstance(sites, dict):
        raise ValueError("Invalid semantic history")
    for info in profile.values():
        if (not isinstance(info, dict) or set(info) != {"content", "mode", "shape", "features", "bounds"}
                or info["mode"] not in ("ast", "tokens", "unknown")
                or not all(valid_hash(info[k]) for k in ("content", "shape"))
                or not isinstance(info["bounds"], dict)
                or any(not valid_hash(a) or not isinstance(v, list) or not all(map(valid_hash, v))
                       for a, v in info["bounds"].items())
                or not isinstance(info["features"], dict)
                or any(k.partition(":")[0] not in CREDIT or not valid_hash(k.partition(":")[2])
                       or not valid_hash(v) for k, v in info["features"].items())):
            raise ValueError("Invalid semantic profile")
    valid = {i["revision"] for i in row["observations"] if i["fixed_by"]} | {row["pending"]}
    for rev, ids in sites.items():
        if rev not in valid or not isinstance(ids, list) or len(ids) > 128 or not all(map(valid_hash, ids)):
            raise ValueError("Invalid semantic recovery")


def remember(row, profile, revision, outcome):
    if outcome == "excluded":
        return
    retained = {item["revision"] for item in row["observations"] if item["fixed_by"]} | {row["pending"]}
    sites = row["sites"] = {rev: ids for rev, ids in row.get("sites", {}).items() if rev in retained}
    if outcome == "candidate" and row["pending"] == revision and revision not in sites and "profile" in row:
        _, ids = differences(row["profile"], profile)
        sites[revision] = sorted(ids)[:128]
    row["profile"] = profile
