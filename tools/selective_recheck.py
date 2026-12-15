"""Plan and run selective replay of reviewed, deterministic local checks."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import check_evidence as evidence
from checkpoint_evidence import publish
import dependency_confirmation as confirmation
import mutation_evidence as mutation
import requirement_discovery as discovery
import requirement_impact as impact
from requirement_readiness import digest
import run_evidence as runner
import verification_schedule as scheduling
import semantic_risk
import code_risk
import verification_learning as learning
import verification_policy as policy


FORMAT = "onestep-recheck-1"


def context(root, label):
    # Bind the runner as well as its helpers. Never write environment values to the report.
    tools = {p.name: evidence.file_digest(p) for p in Path(__file__).resolve().parent.glob("*.py")
             if not p.name.startswith("test_")}
    environment = {k: v for k, v in os.environ.items() if k != "CODEX_TOOL_CALL_ID"}
    return digest([str(root), sys.version, sys.platform, sys.executable, evidence.file_digest(Path(sys.executable)),
                   sys.prefix, tools, environment, label])


def recipe(spec, files, compilers):
    if not evidence.text(spec.get("expected")) or spec.get("mode", "exact") != "exact":
        raise ValueError("Expected a standalone test with exact nonempty stdout")
    run = spec["run"]
    if not run or not all(evidence.text(v) for v in run):
        raise ValueError("Expected a nonempty reviewed run")
    if "build" not in spec:
        if not run[0].endswith(".py") or run[0] not in files:
            raise ValueError("Expected a staged Python script")
        return None
    evidence.validate_build(dict(spec, targets=list(files)))
    name, *sources = spec["build"]
    if name not in compilers:
        raise ValueError("Supply an absolute --compiler path for " + name)
    return [str(compilers[name]), *sources]


def inputs(root, args):
    specs = evidence.read(args.requirements)
    nodes, issues, blocked = impact.inspect(root, specs)
    if not nodes or not any("policy" in n for n in nodes.values()) or blocked:
        raise ValueError(f"Resolve the requirement checks before replay: {issues}")
    decisions = evidence.read(args.dismissals) if args.dismissals else {}
    gaps = []
    inventory = discovery.inventory(root, gaps)
    scan = discovery.scan(root, specs, nodes, decisions, inventory_data=inventory)
    if gaps or scan["gaps"] or scan["stale_dismissals"]:
        raise ValueError("Incomplete scope or stale dismissals. Review --discover before replay")
    candidates = scan["candidates"]
    edges = [h for h in candidates if h["kind"] == "dependency"]
    unresolved = [h["id"] for h in candidates if h["kind"] != "dependency"
                  and not any(confirmation.covered(h, edge) for edge in edges)]
    if unresolved:
        raise ValueError(f"Review unresolved discovery candidates before replay: {unresolved}")
    compilers = {}
    for path in args.compiler:
        if not path.is_absolute() or not path.is_file() or path.resolve().name.lower() not in ("cl.exe", "csc.exe"):
            raise ValueError("Expected absolute MSVC or Framework C# compiler path")
        compilers[path.resolve().name.lower()] = path.resolve()

    owned = set()
    for key, node in nodes.items():
        spec = specs[key]
        unsupported = set(spec) - {"source", "check", "expected", "mode", "requirement_text", "strengthen",
                                   "depends_on", "targets", "run", "build", "review_targets", "scope", "request",
                                   "risks", "risk_check", "control", "estimate_ms", "resources"}
        if unsupported or ("build" in spec and "run" not in spec):
            raise ValueError(f"{key}: use the regular evidence workflow for additional obligations {sorted(unsupported)}")
        if "strengthen" in spec and (not isinstance(spec["strengthen"], dict)
                                     or set(spec["strengthen"]) != {"parameters", "returns"}):
            raise ValueError(f"{key}: use the regular source and mutation audit for a decision table or repair")
        policy.validate(key, spec, specs)
        if "control" in spec:
            control = spec["control"]
            if ("run" not in spec or not isinstance(control, dict) or set(control) != {"case", "expected"}
                    or not all(evidence.text(v) for v in control.values()) or not evidence.text(spec.get("expected"))
                    or control["expected"].strip() == spec["expected"].strip()):
                raise ValueError(f"{key}: use a distinct exact control or the regular evidence workflow")
        links = node["artifacts"]
        if links.get("tests") and "run" not in spec:
            raise ValueError(f"{key}: link review-only tests to an executable check before selective replay")
        names = links.get("targets", []) + links.get("designs", []) + links.get("tests", [])
        if "build" not in spec:
            names += links.get("run", [])[:1]
        files = node["files"] = {}
        for name in names:
            path = evidence.document(root, name)
            if path != root/name or path.suffix.lower() == ".pyc" or Path(name).as_posix() != name:
                raise ValueError("Use direct relative paths with forward slashes: " + name)
            files[name] = evidence.file_digest(path)
        owned.update(files)
        owned.update(Path(name).as_posix() for name in node["documents"])
        node["edges"] = []

    for edge in edges:
        key = edge["check"]
        compiler = compilers.get("cl.exe" if edge["evidence"][0]["reason"] == "include" else "csc.exe")
        confirmation.prepare(edge, specs, compiler)
        node = nodes[key]
        node["depends_on"] = sorted(set(node["depends_on"]) | {edge["depends_on"]})
        node["edges"].append(edge)
        node["files"].update(edge["sha256"])
        owned.update(edge["sha256"])
    order = impact.order(nodes)
    for key in order:
        spec, node = specs[key], nodes[key]
        node["verification"] = scheduling.profile(key, dict(spec, depends_on=node["depends_on"]), node, inventory[0])
        if "run" not in spec:
            continue
        if "build" in spec and not evidence.text(args.context):
            raise ValueError("Supply --context identifying the compiler toolchain, libraries and SDK")
        node["test"] = {k: spec[k] for k in ("run", "expected", "build", "control") if k in spec}
        build = recipe(spec, node["files"], compilers)
        if build:
            node["compiler"] = [build[0], evidence.file_digest(Path(build[0]))]
    if not any("run" in spec for spec in specs.values()):
        raise ValueError("No executable checks")
    semantic = {name: semantic_risk.snapshot(name, inventory[0][name]) for name in sorted(owned)
                if name in inventory[0] and Path(name).suffix.lower() in code_risk.SUFFIXES}
    return dict(context=context(root, args.context), checks=nodes, semantic=semantic, inventory=scan["inventory_sha256"],
                unowned=digest({p: h for p, h in inventory[1].items() if p not in owned}),
                decisions=digest(decisions), order=order)


def previous(args):
    if not args.baseline:
        return None, "cold"
    if not args.trusted:
        return None, "unpinned"
    data = evidence.read(args.baseline, args.trusted)
    if data.get("format") != FORMAT or data.get("passed") is not True:
        return None, "no_verified_runs"
    return data, None


def reusable(row, node):
    if not isinstance(row, dict) or row.get("status") != "passed" or row.get("inputs") != digest(node):
        return False
    if row.get("seal") != digest({k: v for k, v in row.items() if k != "seal"}):
        return False
    proofs = row.get("confirmations", [])
    if len(proofs) != len(node["edges"]):
        return False
    for proof, edge in zip(proofs, node["edges"]):
        trials = proof["trials"]
        if (proof["candidate"] != edge["id"] or proof["status"] != "confirmed"
                or proof["receipt"] != digest([proof["binding"], trials]) or len(trials) < 4
                or trials[0]["result"] != "match" or trials[-1]["result"] != "match"
                or trials[-2]["result"] != trials[-3]["result"] or trials[-2]["result"] not in ("mismatch", "assertion")):
            return False
    return (row.get("original", {}).get("result") == "match"
            or len(proofs) == 1 and proofs[0]["files"] == node["files"])


def plan(current, prior, fallback, args, learned):
    nodes = current["checks"]
    old = prior["inputs"] if prior else None
    assessment, mandatory = scheduling.assess(nodes, current["order"], old["checks"] if old else {})
    if args.full:
        fallback = "forced"
    elif old:
        fallback = next((k for k in ("context", "unowned", "decisions") if old[k] != current[k]), None)
    reasons = {}
    delta = impact.impact(old["checks"], nodes) if old else None
    for key in current["order"]:
        node = nodes[key]
        if fallback:
            reasons[key] = fallback
        elif key in mandatory:
            reasons[key] = "mandatory_control"
        elif key in delta["direct"]:
            reasons[key] = "changed"
        elif key in delta["affected"] or any(p in reasons for p in node["depends_on"]):
            reasons[key] = "upstream"
        elif "run" in node["artifacts"] and not reusable(prior["results"].get(key), node):
            reasons[key] = "missing_evidence"
    runs = [key for key in current["order"] if "run" in nodes[key]["artifacts"]]
    execute = [k for k in runs if k in reasons]
    reuse = [k for k in runs if k not in reasons]
    retired = {k: sorted(set(n["depends_on"]) - set(nodes.get(k, {}).get("depends_on", [])))
               for k, n in (old["checks"] if old else {}).items()}
    histories = {k: history(prior, k, nodes[k]) for k in execute} if old and old["context"] == current["context"] else {}
    schedule = scheduling.make(nodes, current["order"], set(execute), assessment, histories,
                               args.jobs, args.budget_ms, args.strategy, learned if args.learning else None,
                               current, old)
    return dict(plan=digest([current, args.trusted, args.learning_sha256, fallback, reasons, schedule]), schedule=schedule,
                execute=list(schedule["timeline"]), reuse=reuse,
                retired_links={k: v for k, v in retired.items() if v},
                fallback=fallback, reasons=reasons, removed=sorted(old["checks"].keys()-nodes.keys()) if old else [],
                confirmations={k: [edge["id"] for edge in nodes[k]["edges"]] for k in runs if nodes[k]["edges"]})

def execute_one(root, key, node):
    compiler = Path(node["compiler"][0]) if "compiler" in node else None
    proofs = []
    samples = []
    row = dict(status="failed", inputs=digest(node), confirmations=proofs)
    for edge in node["edges"]:
        spec, chain, build = confirmation.prepare(edge, {key: node["test"]}, compiler)
        report = confirmation.confirm(root, edge, spec, chain, build)
        proofs.append(report)
        samples.extend(report["trials"])
        if report["status"] != "confirmed":
            return row, samples, report["reason"]
    # A restored control is already an original run only for the identical staged inputs.
    if len(proofs) != 1 or proofs[0]["files"] != node["files"]:
        test = node["test"]
        build = [str(compiler), *test["build"][1:]] if compiler else None
        data = dict(targets=node["files"], argv=test["run"], check=key, definition=digest(node))
        sample = mutation.trial(root, test, data, None, build, 10, runner)
        samples.append(sample)
        row["original"] = sample
        if sample["result"] != "match":
            return row, samples, sample["result"]
    row["status"] = "passed"
    return row, samples, None


def history(prior, key, node):
    if not prior:
        return []
    row = prior["results"].get(key, {})
    previous = prior["inputs"]["checks"].get(key)
    if (not previous or previous.get("test") != node["test"] or not reusable(row, previous)
            or len(previous.get("edges", [])) != len(node["edges"])):
        return []
    values = row.get("durations_ms", [])
    if not isinstance(values, list) or not all(type(v) is int and v > 0 for v in values):
        return []
    return values[-5:]


def execute(root, current, prior, summary):
    results, failed, waiting, samples = {}, {}, {}, []
    invoked, reused = [], []
    schedule = summary.pop("schedule")
    tasks, priority = schedule["tasks"], schedule["priority"]
    pending, running, done = set(tasks), {}, set()
    timings, candidates, deferred = {}, set(), set()
    start = time.perf_counter()

    def timed(key):
        before = time.perf_counter()
        row, trials, error = execute_one(root, key, current["checks"][key])
        end = time.perf_counter()
        return row, trials, error, [round((before-start)*1000, 2), round((end-start)*1000, 2)]

    with ThreadPoolExecutor(max_workers=schedule["jobs"]) as pool:
        while pending or running:
            for key in summary["execute"]:
                if key not in pending:
                    continue
                parents = [p for p in tasks[key]["after"] if p in failed or p in waiting]
                if parents:
                    waiting[key] = parents
                    pending.remove(key)
            for key in scheduling.available(tasks, priority, pending, running, done, schedule["jobs"], deferred):
                invoked.append(key)
                pending.remove(key)
                running[key] = pool.submit(timed, key)
            if not running:
                if pending:
                    raise ValueError("Unresolved prerequisites, no check can start")
                break
            finished, _ = wait(running.values(), return_when=FIRST_COMPLETED)
            for key in list(running):
                if running[key] not in finished:
                    continue
                row, trials, error, span = running.pop(key).result()
                timings[key] = span
                samples.extend(trials)
                if error:
                    if learning.behavioral_failure(row, error):
                        candidates.add(key)
                    failed[key] = error
                    continue
                done.add(key)
                duration = max(1, round(span[1]-span[0]))
                previous = history(prior, key, current["checks"][key]) if prior and prior["inputs"]["context"] == current["context"] else []
                row["durations_ms"] = previous[-4:] + [duration]
                row["seal"] = digest(row)
                results[key] = row
    for key in current["order"]:
        parents = [p for p in current["checks"][key]["depends_on"] if p in failed or p in waiting]
        if parents:
            waiting[key] = parents
        elif key in summary["reuse"]:
            results[key] = prior["results"][key]
            reused.append(key)
    summary.update(timings_ms=timings, execution_ms=round((time.perf_counter()-start)*1000, 2),
                   first_failure_ms=min((timings[k][1] for k in failed), default=None))
    # The approved plan already contains the detailed reasons and candidate IDs.
    for name in ("execute", "reuse", "confirmations", "reasons", "retired_links", "removed"):
        del summary[name]
    summary.update(passed=not failed and not waiting, failed=failed, waiting=waiting,
                   executed=invoked, reused=reused, trials=len(samples),
                   mutations=sum(s.get("mutant") is not None for s in samples),
                   builds=sum("image" in s for s in samples))
    return results, candidates, deferred


def save(path, data):
    raw = (json.dumps(data, sort_keys=True, separators=(",", ":"))+"\n").encode()
    publish(path, raw)
    return mutation.digest(raw), len(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--trusted", help="SHA-256 retained independently from a successful earlier run")
    parser.add_argument("--full", action="store_true", help="Force all current tests to run")
    parser.add_argument("--compiler", action="append", type=Path, default=[])
    parser.add_argument("--context", help="Revision of external inputs and toolchain")
    parser.add_argument("--dismissals", type=Path)
    parser.add_argument("--execute", metavar="PLAN", help="Run the reviewed plan, including provider mutations")
    parser.add_argument("--out", type=Path, help="New evidence JSON file for a successful execution")
    parser.add_argument("--strategy", choices=("auto", "explore", "history", "declared"), default="auto", help="Priority policy")
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=2, help="Maximum concurrent isolated checks")
    parser.add_argument("--budget-ms", type=int, help="Target execution time, never a test cutoff")
    parser.add_argument("--learning", type=Path, help="Optional previous local observation history")
    parser.add_argument("--learning-sha256", help="Independently retained learning digest")
    parser.add_argument("--learning-out", type=Path, help="New history JSON after a stable pass or failure")
    args = parser.parse_args()
    if (args.learning is None) != (args.learning_sha256 is None):
        parser.error("Pair --learning with --learning-sha256")
    if args.learning_out and (not args.execute or not args.out or args.learning_out.exists()
                              or args.learning_out.suffix.lower() != ".json"
                              or args.learning_out.resolve() == args.out.resolve()):
        parser.error("Use --learning-out with --execute and a distinct new history JSON path")
    if args.budget_ms is not None and args.budget_ms < 1:
        parser.error("Use a positive --budget-ms")
    if bool(args.out) != bool(args.execute) or args.trusted and not args.baseline:
        parser.error("Pair --execute with --out, and --trusted with --baseline")
    if args.out and (args.out.suffix.lower() != ".json" or args.out.exists()):
        parser.error("Use a new output JSON path")
    start = time.perf_counter()
    try:
        root = args.requirements.resolve().parent
        prior, fallback = previous(args)
        current = inputs(root, args)
        data = evidence.read(args.learning, args.learning_sha256) if args.learning else None
        learned = learning.load(data, current)
        summary = plan(current, prior, fallback, args, learned)
        if args.execute:
            if summary["plan"] != args.execute:
                raise ValueError("Stale plan. Inspect the current selection before running it")
            costs = summary["schedule"]["tasks"]
            results, candidates, deferred = execute(root, current, prior, summary)
            if inputs(root, args) != current:
                raise ValueError("Inputs changed during verification. Discard the run and review again")
            if args.learning_out:
                observations = learning.record(current, learned, summary, candidates, deferred)
                summary["learning_sha256"], _ = save(args.learning_out, observations)
                summary["learning_candidates"] = sorted(candidates)
                errors = [abs(end - start - costs[k]["ms"]) for k, (start, end) in summary["timings_ms"].items()
                          if k not in summary["failed"]]
                summary["cost_mae_ms"] = round(sum(errors)/len(errors), 2) if errors else None
            if summary["passed"]:
                data = dict(format=FORMAT, passed=True, inputs=current, results=results)
                summary["sha256"], summary["evidence_bytes"] = save(args.out, data)
        else:
            summary["commands"] = {k: dict(current["checks"][k]["test"],
                                           files=sorted(current["checks"][k]["files"]))
                                   for k in summary["execute"]}
        summary["elapsed_ms"] = round((time.perf_counter()-start)*1000, 2)
    except (ValueError, OSError, KeyError, IndexError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
    return int(summary.get("passed") is False)


if __name__ == "__main__":
    raise SystemExit(main())
