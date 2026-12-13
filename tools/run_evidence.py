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
import checkpoint_evidence as checkpoint
import task_evidence
from work_evidence import WorkMismatch


def stage(root, folder, inputs):
    for name, expected in inputs["targets"].items():
        source = evidence.document(root, name)
        dest = folder / name
        if folder not in dest.resolve().parents or dest.exists():
            raise ValueError(f"Invalid or overlapping staged path: {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        if evidence.file_digest(dest) != expected:
            raise ValueError(f"Changed while copying: {name}")


def run_check(root, inputs, command, timeout, build=None):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        stage(root, folder, inputs)
        if build:
            from binary_evidence import build_and_run
            record = build_and_run(root, folder, inputs, build, timeout)
        else:
            record = run_python(folder, command, timeout)
        record.update(inputs=inputs, id=uuid.uuid4().hex)
        for name, expected in inputs["targets"].items():
            if evidence.file_digest(evidence.document(folder, name)) != expected:
                raise ValueError(f"Check modified its input: {name}")
        return record


def run_python(folder, command, timeout):
    flags = ["-E", "-s", "-B", "-X", "utf8"]
    record = dict(started=datetime.now(timezone.utc).isoformat(),
                  python=sys.version, interpreter_sha256=evidence.file_digest(Path(sys.executable)),
                  flags=flags)
    proc = subprocess.run([sys.executable, *flags, str(folder / command[0]), *command[1:]],
                          cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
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
    gap = evidence.policy.control_gap(spec)
    if gap:
        raise ValueError(gap)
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
    if evidence.requirements(args.requirements, [key])[0] != specs or inputs() != before:
        raise ValueError("Requirements or targets changed during execution")
    if "build" in spec:
        evidence.check_binary(root, spec, record)
    observed = record["stdout"].strip()
    row = results[key] = dict(execution=record, observed=observed, status="PASS")
    try:
        if record["exit"] != 0:
            raise ValueError(f"Command exited with {record['exit']}")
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
    if ("modules" in spec or "children" in spec or "tasks" in spec) and row["status"] == "PASS":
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
    raw = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    checkpoint.publish(args.out, raw)
    print(json.dumps(dict(check=key, status=row["status"], exit=record["exit"],
                          run_id=record["id"], sha256=hashlib.sha256(raw).hexdigest())))
    return int(row["status"] != "PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="Append -- script.py or -- app.exe and arguments")
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--out", type=Path, required=True)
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
