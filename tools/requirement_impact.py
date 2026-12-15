"""Compare requirement documents and trace changed obligations through old and new dependencies."""
import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path

from check_evidence import document, read, text
from requirement_readiness import digest
from requirement_text import differences, preflight


def order(specs):
    if not specs or not all(isinstance(s, dict) for s in specs.values()):
        raise ValueError("Expected a nonempty set of checks")
    graph = {k: s.get("depends_on", []) for k, s in specs.items()}
    for key, parents in graph.items():
        if (not isinstance(parents, list) or not all(text(p) and p in specs for p in parents)
                or len(parents) != len(set(parents))):
            raise ValueError(f"{key}: missing or duplicate dependency")
    return list(TopologicalSorter(graph).static_order())


def artifacts(spec):
    links = spec.get("review_targets", {})
    if not isinstance(links, dict) or set(links) - {"designs", "tests"}:
        raise ValueError("review_targets accepts designs and tests")
    result = dict(links)
    for key in ("targets", "run", "proof"):
        if key in spec:
            result[key] = [spec[key]] if key == "proof" else spec[key]
    if not all(isinstance(items, list) and all(text(s) for s in items) for items in result.values()):
        raise ValueError("Expected lists of nonempty artifact names")
    return result


def inspect(root, specs):
    nodes, findings, blocked = {}, {}, {}
    for key in order(specs) if specs else ():
        spec = specs[key]
        parents = spec.get("depends_on", [])
        node = nodes[key] = dict(depends_on=parents, definition=digest(spec), documents={}, artifacts=artifacts(spec))
        if "requirement_text" in spec:
            try:
                review = preflight(root, spec, document)
            except (ValueError, OSError) as exc:
                findings[key] = [dict(kind="unavailable", problem=str(exc))]
                # A failed review is not proof that the previous files were removed.
                node["unavailable"] = True
            else:
                for r in [review, *review.get("references", [])]:
                    node["documents"][r["path"]] = {k: r[k] for k in ("sha256", "review_id", "resolved_sha256") if k in r}
                if review["issues"]:
                    findings[key] = review["issues"]
                else:
                    rule = spec["strengthen"]
                    node["policy"] = dict(types=rule["parameters"], returns=rule["returns"],
                                          names=spec["requirement_text"]["arguments"], table=review["decision"])
        waiting = [p for p in parents if p in blocked]
        if waiting or key in findings:
            blocked[key] = dict(waiting_for=waiting)
    return nodes, findings, blocked


def compare_policy(old, new):
    if not old or not new:
        return dict(status="unavailable")
    if any(old[k] != new[k] for k in ("types", "returns")):
        return dict(status="signature_changed")
    if old["table"] == new["table"]:
        return dict(status="unchanged")
    try:
        count, changes = differences(old["table"], new["table"], new["types"])
    except OverflowError as exc:
        return dict(status="unknown", problem=str(exc))
    return dict(status="changed" if changes else "equivalent", combinations=count, examples=changes)


def impact(old, new):
    direct = {}
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key, {}), new.get(key, {})
        if a == b:
            continue
        x, y = a.get("documents", {}), b.get("documents", {})
        changes = {p: "added" if p not in x else "removed" if p not in y else "modified"
                   for p in sorted(x.keys() | y.keys()) if x.get(p) != y.get(p)}
        if b.get("unavailable"):
            changes = {p: "unverified" for p in x}
        direct[key] = dict(change="added" if not a else "removed" if not b else "modified",
                           documents=changes, definition_changed=a.get("definition") != b.get("definition"))
        if x or y:
            direct[key]["policy"] = compare_policy(a.get("policy"), b.get("policy"))

    # Follow the two revisions separately. A path made of edges from different revisions may never have existed.
    affected = {}
    for label, nodes in (("before", old), ("after", new)):
        paths = {}
        for key in order(nodes) if nodes else ():
            causes = paths[key] = {key: [key]} if key in direct else {}
            for parent in nodes[key]["depends_on"]:
                for origin, chain in paths[parent].items():
                    causes.setdefault(origin, chain + [key])
            if causes:
                affected.setdefault(key, {})[label] = dict(chains=list(causes.values()), artifacts=nodes[key]["artifacts"])
    return dict(direct=direct, affected=affected, recheck=[k for k in (order(new) if new else ()) if k in affected],
                unaffected=[k for k in new if k not in affected])


def baseline(path):
    data = read(path)
    nodes = data.get("checks")
    payload = [nodes, data["confirmations"]] if "confirmations" in data else nodes
    if (data.get("format") != "onestep-requirements-1" or not isinstance(nodes, dict)
            or data.get("sha256") != digest(payload)):
        raise ValueError("Invalid requirement baseline or checksum")
    order(nodes)
    for node in nodes.values():
        if not {"artifacts", "documents", "depends_on", "definition"} <= node.keys():
            raise ValueError("Incomplete requirement baseline")
    return nodes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--save", type=Path, help="Save a new baseline from a passing source review")
    mode.add_argument("--baseline", type=Path, help="Compare against a trusted earlier baseline")
    parser.add_argument("--discover", action="store_true", help="Review undeclared documents and static dependencies")
    parser.add_argument("--dismissals", type=Path, help="Reviewed false positives keyed by current candidate ID")
    parser.add_argument("--confirm", action="append", metavar="ID",
                        help="Replay this reviewed dependency using its consumer run and provider mutations")
    parser.add_argument("--compiler", type=Path, help="Absolute compiler for a reviewed compiled dependency")
    args = parser.parse_args()
    if (args.confirm and not args.discover) or (args.compiler and not args.confirm):
        parser.error("--confirm requires --discover and --compiler requires --confirm")
    if args.dismissals and not args.discover:
        parser.error("--dismissals requires --discover")
    try:
        specs = read(args.requirements)
        nodes, findings, blocked = inspect(args.requirements.resolve().parent, specs)
        if not any("requirement_text" in s for s in specs.values()):
            if not args.baseline and not args.discover:
                raise ValueError("At least one requirement_text is required")
            findings["$scope"] = [dict(kind="incomplete", problem="No requirement documents remain")]
            blocked["$scope"] = dict(waiting_for=[])
        result = dict(ready=not blocked, issues=findings, blocked=blocked, checks=list(nodes),
                      documents={k: list(n["documents"]) for k, n in nodes.items() if n["documents"]})
        previous = baseline(args.baseline) if args.baseline else None
        if args.discover:
            from requirement_discovery import scan
            decisions = read(args.dismissals) if args.dismissals else {}
            root = args.requirements.resolve().parent
            discovery = scan(root, specs, nodes, decisions)
            if args.confirm:
                from dependency_confirmation import promote
                original = digest(discovery)
                promote(root, specs, nodes, discovery, args.confirm, args.compiler, blocked)
                current = read(args.requirements)
                fresh, _, _ = inspect(root, current)
                if current != specs or digest(scan(root, current, fresh, decisions)) != original:
                    raise ValueError("Discovery inputs changed during confirmation. Discover again")
                nodes = {k: nodes[k] for k in order(nodes)}
                waiting = {hint.get("check") for hint in discovery["candidates"]}
                for key, node in nodes.items():
                    if waiting.intersection(node["depends_on"]):
                        waiting.add(key)
                discovery["review_checks"] = [k for k in nodes if k in waiting]
                result.update(checks=list(nodes), dependencies={k: v["depends_on"] for k, v in nodes.items()})
            result.update(discovery=discovery, ready=not blocked and discovery["clear"])
        if previous is not None:
            result["impact"] = impact(previous, nodes)
        if args.save and result["ready"]:
            if args.save.suffix.lower() != ".json":
                raise ValueError("Use a new JSON file for the baseline")
            snapshot = dict(format="onestep-requirements-1", checks=nodes, sha256=digest(nodes))
            if args.confirm:
                snapshot.update(confirmations=discovery["confirmations"],
                                sha256=digest([nodes, discovery["confirmations"]]))
            with args.save.open("x", encoding="utf8", newline="\n") as stream:
                json.dump(snapshot, stream, indent=2, ensure_ascii=False, allow_nan=False)
                stream.write("\n")
            result["saved"] = str(args.save)
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return int(not result["ready"])


if __name__ == "__main__":
    raise SystemExit(main())
