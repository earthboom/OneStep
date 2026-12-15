"""Run a trusted Python check or build and run a Windows executable from current targets."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

import check_evidence as evidence
import intent_change
import stage_trace
import checkpoint_evidence as checkpoint
import execution_coverage as coverage
import boundary_coverage
import task_evidence
import mutation_evidence as mutation
from work_evidence import WorkMismatch


def stage(root, folder, inputs, replacement=None):
    for name, expected in inputs["targets"].items():
        source = evidence.document(root, name)
        dest = folder / name
        if folder not in dest.resolve().parents or dest.exists():
            raise ValueError(f"Invalid or overlapping staged path: {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if replacement is not None and name == replacement[0]:
            dest.write_bytes(replacement[1])
        else:
            shutil.copyfile(source, dest)
        if evidence.file_digest(dest) != expected:
            raise ValueError(f"Changed while copying: {name}")


def run_check(root, inputs, command, timeout, build=None, replacement=None):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        staged = inputs
        if "intent_change" in inputs:
            excluded = inputs["intent_change"]["excluded"]
            staged = dict(inputs, targets={k: v for k, v in inputs["targets"].items() if k not in excluded})
        stage(root, folder, staged, replacement)
        run_id = uuid.uuid4().hex
        if build:
            from binary_evidence import build_and_run
            boundary_coverage.stage(folder, inputs)
            record = build_and_run(root, folder, inputs, build, timeout, run_id)
        else:
            record = run_python(folder, command, timeout, inputs, run_id)
        record.update(inputs=inputs, id=run_id)
        for name, expected in staged["targets"].items():
            if evidence.file_digest(evidence.document(folder, name)) != boundary_coverage.staged_digest(inputs, name):
                raise ValueError(f"Check modified its input: {name}")
        return record


def run_python(folder, command, timeout, inputs, run_id):
    flags = (["-I"] if "trace" in inputs else ["-E", "-s"]) + ["-B", "-X", "utf8"]
    record = dict(started=datetime.now(timezone.utc).isoformat(),
                  python=sys.version, interpreter_sha256=evidence.file_digest(Path(sys.executable)),
                  flags=flags)
    argv = [str(folder / command[0]), *command[1:]]
    with tempfile.TemporaryDirectory() as tmp:
        if "trace" in inputs:
            config, receipt = Path(tmp) / "config.json", Path(tmp) / "trace.json"
            config.write_text(json.dumps(dict(id=run_id, binding=coverage.binding(inputs, run_id),
                                              files=inputs["trace"]["files"])), encoding="utf8")
            argv = [coverage.PROBE, config, receipt, *argv]
        proc = subprocess.run([sys.executable, *flags, *argv],
                              cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
        if "trace" in inputs and proc.returncode == 0:
            if not receipt.is_file():
                raise ValueError("Missing execution trace")
            record["trace"] = evidence.read(receipt)
    record.update(finished=datetime.now(timezone.utc).isoformat(), exit=proc.returncode,
                  stdout=proc.stdout.decode("utf-8-sig"), stderr=proc.stderr.decode("utf-8", "replace"))
    return record


def evaluate_tasks(root, spec, record, timeout):
    """Run only the explicitly selected oracle in a clean directory on request data."""
    tasks = task_evidence.correlate(spec, record)
    data = task_evidence.requests(tasks)
    binding = task_evidence.binding(spec, record, data)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "oracle.py"
        shutil.copyfile(evidence.document(root, binding["oracle"]), path)
        if evidence.file_digest(path) != binding["sha256"]:
            raise ValueError("Task oracle changed before evaluation")
        result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(path)],
                                input=data, capture_output=True, cwd=tmp, timeout=timeout)
        if evidence.file_digest(path) != binding["sha256"]:
            raise ValueError("Task oracle changed during evaluation")
    receipt = record["task_oracle"] = dict(binding=binding, exit=result.returncode)
    if result.returncode:
        raise ValueError(f"Task oracle exited with {result.returncode}")
    receipt["answers"] = json.loads(result.stdout.decode("utf-8-sig"), object_pairs_hook=evidence.unique)
    task_evidence.verify(spec, record)


def capture(args, command):
    root = args.requirements.resolve().parent
    specs, graph, order = evidence.requirements(args.requirements, [args.id])
    key = args.id
    if key not in specs or specs[key].get("run") != command:
        raise ValueError("Explicit script and arguments must match the selected run")
    spec = specs[key]
    if args.mutate != spec.get("mutations") or (args.mutate and args.reuse_build):
        raise ValueError("Supply --mutate with the exact declared production files and a fresh build")
    if (args.strengthen is not None) != ("strengthen" in spec):
        raise ValueError("Pair --strengthen NEW_TEST with a reviewed strengthen contract")
    if args.strengthen is not None:
        path = args.strengthen
        if (path.exists() or path.is_symlink() or not path.parent.is_dir() or path.resolve() == args.out.resolve()
                or path.suffix != Path(spec["strengthen"]["caller"]).suffix):
            raise ValueError("Use a new separate --strengthen path with the caller extension")
    gap = evidence.policy.control_gap(spec)
    if gap:
        raise ValueError(gap)
    if bool(getattr(args, "stage_replay", False)) != ("stage_trace" in spec):
        raise ValueError("Supply --stage-replay only for a reviewed, repeatable stage_trace check")
    if bool(getattr(args, "semantic_replay", False)) != ("semantics" in spec.get("_stage_trace", {})):
        raise ValueError("Supply --semantic-replay only for reviewed stage_trace semantics")
    if args.intent_oracle != spec.get("intent_change", {}).get("oracle"):
        raise ValueError("Supply --intent-oracle with the reviewed reversal verifier")
    if args.oracle != spec.get("tasks", {}).get("oracle"):
        raise ValueError("Supply --oracle with the declared, reviewed Python file for runtime tasks")
    processing = spec.get("tasks", {}).get("processing")
    if args.handler != (processing or {}).get("handler"):
        raise ValueError("Supply --handler with the declared reviewed processing code")
    if args.receiver != spec.get("tasks", {}).get("receiver"):
        raise ValueError("Supply --receiver with the declared independent queue")
    if args.observer != spec.get("tasks", {}).get("observer"):
        raise ValueError("Supply --observer with the declared, reviewed Python observer")
    requested = args.module or []
    children = args.child or []
    recipes = evidence.module_recipes(spec)
    executables = evidence.child_recipes(spec)
    if args.reuse_build:
        if requested or children:
            raise ValueError("Module recipes come from the trusted build on rerun")
    elif (len(children) != len(executables)
          or {v[0]: v[1:] for v in children} !=
          {name: child["sources"] for name, child in executables.items()}):
        raise ValueError("Supply --child EXE SOURCE... once per declared child")
    elif (len(requested) != len(recipes)
          or {v[0]: v[1:] for v in requested} !=
          {name: m["sources"] for name, m in recipes.items()}):
        raise ValueError("Supply --module DLL SOURCE... once per declared module")
    if any(args.out.resolve() == root / name for name in [*recipes, *executables]):
        raise ValueError("Use separate build and record paths")
    if args.reuse_build:
        if "build" not in spec or not args.results:
            raise ValueError("--reuse-build needs a compiled check and trusted prior results")
    elif args.build is not None or "build" in spec:
        if (not args.build or not Path(args.build[0]).is_absolute()
                or [Path(args.build[0]).resolve(strict=True).name.lower(), *args.build[1:]] != spec.get("build")):
            raise ValueError("Supply --build with an absolute compiler path and matching source list")
        if args.out.resolve() == root / command[0]:
            raise ValueError("Use separate binary and record paths")
    if spec.get("build", [None])[0] == "dotnet.exe":
        for exe in [command[0], *executables]:
            if any(args.out.resolve() == root / name for name in evidence.sdk_files(exe)):
                raise ValueError("Use separate SDK host and record paths")
    if args.out.exists():
        raise ValueError("Use a new output path")
    results = evidence.read(args.results, args.trusted) if args.results else {}

    def inputs():
        gate = evidence.readiness(root, specs, graph, order, results, key, trusted=True)
        if not gate["ready"]:
            raise ValueError(f"Unmet prerequisites: {gate['issues']}")
        versions = {p: evidence.fingerprint(results[p]["execution"]) for p in graph[key]}
        return evidence.run_inputs(root, key, specs[key], versions)

    before = inputs()
    if processing:
        import processing_evidence
        processing_evidence.plan(root, before)
    if isinstance(results.get(key), dict) and "checkpoint" in results[key]:
        raise ValueError("Resume an interrupted run with recover_evidence.py")
    if args.checkpoint_log and not processing:
        raise ValueError("--checkpoint-log requires SQLite processing")
    if args.reuse_build:
        from binary_evidence import rerun
        previous = results.get(key)
        if not isinstance(previous, dict):
            raise ValueError("Missing prior execution")
        record = rerun(root, spec, before, previous.get("execution"), args.timeout)
    else:
        record = run_check(root, before, command, args.timeout, args.build)
    if "stage_trace" in spec and record["exit"] == 0:
        binding, replacement = stage_trace.replay_inputs(root, spec, record, evidence)
        record["stage_replay"] = run_check(root, binding, command, args.timeout, replacement=replacement)
        if "semantics" in spec["_stage_trace"] and record["stage_replay"]["exit"] == 0:
            probes = stage_trace.semantic_cases(root, spec, evidence, spec["_stage_trace"]["inputs"])
            binding, replacement = stage_trace.replay_inputs(root, spec, record, evidence, probes)
            record["semantic_replay"] = run_check(root, binding, command, args.timeout, replacement=replacement)
    if "intent_change" in spec and record["exit"] == 0:
        def execute(binding, current, data):
            replacement = None if data is None else (current, data)
            return run_check(root, binding, binding["argv"], args.timeout, replacement=replacement)
        intent_change.collect(root, spec, record, execute, evidence)
    if evidence.requirements(args.requirements, [key])[0] != specs or inputs() != before:
        raise ValueError("Requirements or targets changed during execution")
    if "build" in spec:
        evidence.check_binary(root, spec, record)
    observed = record["stdout"].strip()
    row = results[key] = dict(execution=record, observed=observed, status="PASS")
    try:
        if record["exit"] != 0:
            raise ValueError(f"Command exited with {record['exit']}")
        intent_change.verify(spec, record, evidence)
        stage_trace.verify(root, spec, record, evidence)
        coverage.verify(record)
        for name, child in record.get("children", {}).items():
            if child["exit"] != 0:
                label = f"{child['exe']} PID {name}" if "exe" in child else name
                raise ValueError(f"Child {label} exited with {child['exit']}")
        if "control" in spec:
            evidence.verify_control(spec, observed, spec["expected"])
            row["observed"] = json.loads(observed)["primary"]
        elif observed != spec["expected"]:
            raise ValueError("Unexpected stdout")
    except ValueError as exc:
        row.update(status="FAIL", reason=str(exc))
    if evidence.needs_modules(spec) and row["status"] == "PASS":
        try:
            evidence.check_module_calls(root, spec, record)
            if "tasks" in spec:
                evaluate_tasks(root, spec, record, args.timeout)
                if processing:
                    if evidence.requirements(args.requirements, [key])[0] != specs or inputs() != before:
                        raise ValueError("Requirements or targets changed before business processing")
                    evidence.check_module_calls(root, spec, record)
                    with checkpoint.exclusive(processing_evidence.database(root, record)):
                        journal = checkpoint.Journal(args.out, results, key, args.checkpoint_log)
                        processing_evidence.process(root, record, args.timeout, journal)
                    evidence.check_module_calls(root, spec, record)
        except WorkMismatch as exc:
            row.update(status="FAIL", reason=str(exc))
        except ValueError as exc:
            row.update(status="BLOCKED", reason=str(exc))
    if "tasks" in spec and (evidence.requirements(args.requirements, [key])[0] != specs or inputs() != before):
        raise ValueError("Requirements or targets changed during task evaluation")
    trials = []
    if args.mutate and row["status"] == "PASS":
        trials = mutation.collect(root, spec, record, args.build, args.timeout, sys.modules[__name__])
        if evidence.requirements(args.requirements, [key])[0] != specs or inputs() != before:
            raise ValueError("Requirements or targets changed during mutation trials")
        evidence.validate_execution(root, key, spec, before["parents"], row)
    raw = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    generated = None
    if any(t.get("witnesses") for t in trials):
        survivors = [t for t in trials if "original" in t]
        _, source = mutation.repair.generate(spec, survivors)
        generated = record["mutation_testing"]["repair"]["sha256"]
        if mutation.digest(source) != generated:
            raise ValueError("Regression source changed before export")
        checkpoint.publish(args.strengthen, source)
    checkpoint.publish(args.out, raw)
    summary = dict(check=key, status=row["status"], exit=record["exit"],
                   run_id=record["id"], sha256=hashlib.sha256(raw).hexdigest())
    if "stage_trace" in spec:
        summary["stage_trace"] = dict(ids=spec["_stage_trace"]["ids"],
                                      replay="stage_replay" in record)
        if row["status"] != "PASS":
            summary["reason"] = row.get("reason")
        elif "semantics" in spec["_stage_trace"]:
            summary["verified_semantics"] = spec["_stage_trace"]["semantics"]
    if "intent_change" in spec:
        summary["intent_change"] = dict(fields=sorted(spec["intent_change"]["changes"]),
                                        additional_runs=len(record.get("intent_runs", [])))
        if row["status"] != "PASS":
            summary["reason"] = row.get("reason")
    if "trace" in record:
        hits = record["trace"]["hits"]
        summary["execution_coverage"] = {
            name: dict(observed=len(hits[name]), required=sum(1 for _ in coverage.locations(points)))
            for name, points in coverage.measured(spec).items()
        }
    if generated:
        summary["regression"] = dict(path=str(args.strengthen), sha256=generated)
    if trials:
        summary["mutation_testing"] = {state: sum(t["status"] == state for t in trials)
                                       for state in ("killed", "survived", "inconclusive")}
    print(json.dumps(summary))
    return int(row["status"] != "PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="Append -- script.py or -- app.exe and arguments")
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--strengthen", type=Path, metavar="NEW_TEST",
                        help="Generate and confirm a separate regression test for surviving mutations")
    parser.add_argument("--mutate", nargs="+", metavar="SOURCE",
                        help="Replay the reviewed local test against declared production source mutations")
    binary = parser.add_mutually_exclusive_group()
    binary.add_argument("--build", nargs="+", metavar="FILE",
                        help="Absolute Windows compiler path and declared source files")
    binary.add_argument("--reuse-build", action="store_true",
                        help="Recheck the prior build record, then launch that binary again")
    parser.add_argument("--child", action="append", nargs="+", metavar="FILE",
                        help="Descendant EXE and sources, once per distinct output")
    parser.add_argument("--module", action="append", nargs="+", metavar="FILE",
                        help="Explicit DLL output followed by source files, once per module")
    parser.add_argument("--checkpoint-log", type=Path, help="Flush checkpoint notices to a new trusted JSONL log")
    parser.add_argument("--handler", help="Execute reviewed business logic on verified deliveries")
    parser.add_argument("--receiver", help="Commit results from OS-identified clients for this queue")
    parser.add_argument("--observer", help="Read independent assignments, commits and target state")
    parser.add_argument("--semantic-replay", action="store_true",
                        help="Approve a third isolated Python run with reviewed semantic probes")
    parser.add_argument("--stage-replay", action="store_true",
                        help="Approve a second isolated Python execution with rotated stage inputs")
    parser.add_argument("--intent-oracle", help="Approve the declared Python verifier and isolated input reversals")
    parser.add_argument("--oracle", help="Run this reviewed task oracle on the captured requests")
    parser.add_argument("--results", type=Path)
    parser.add_argument("--trusted", metavar="SHA256")
    parser.add_argument("--timeout", type=int, default=60)
    argv = sys.argv[1:]
    split = argv.index("--") if "--" in argv else len(argv)
    args = parser.parse_args(argv[:split])
    if bool(args.results) != (args.trusted is not None) or args.timeout < 1:
        parser.error("Supply --results and --trusted together and a positive timeout")
    try:
        return capture(args, argv[split + 1:])
    except (ValueError, OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
