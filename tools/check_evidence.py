"""Audit local evidence and Git baselines without running project checks or changing files."""
import argparse
import hashlib
import json
import re
import sys
from graphlib import TopologicalSorter
from pathlib import Path

import task_evidence
import change_evidence
import change_coverage
import execution_coverage as coverage
import work_evidence
import intent_change
import intent_review
import stage_trace
import mutation_evidence as mutation
import requirement_cases
import requirement_text
import requirement_readiness
import verification_policy as policy


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result or not key.strip() or key.strip() != key:
            raise ValueError(f"Duplicate, blank or padded key: {key!r}")
        result[key] = value
    return result


def read(path, trusted=None):
    if path.name.lower().endswith(".kr.md") or path.resolve().name.lower().endswith(".kr.md"):
        raise ValueError("Human translations are excluded")
    raw = path.read_bytes()
    if trusted is not None and hashlib.sha256(raw).hexdigest() != trusted:
        raise ValueError("Result file does not match trusted runner digest")
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object keyed by check ID")
    return data


def requirements(path, selected=None, ancestors_only=False):
    specs = read(path)
    if not specs:
        raise ValueError("No requirements")
    graph = dependencies(specs)
    order = list(TopologicalSorter(graph).static_order())
    needed = required_ids(graph, order, selected) if selected else set(specs)
    if ancestors_only:
        needed.difference_update(selected)
    for key in order:
        if key in needed or (ancestors_only and key in (selected or [])):
            intent_review.bind(path.resolve().parent, specs[key], document)
            stage_trace.bind(path.resolve().parent, specs[key], sys.modules[__name__])
            requirement_text.bind(path.resolve().parent, specs[key], document)
    change_evidence.bind(path.resolve().parent, {key: specs[key] for key in order if key in needed})
    for key in needed:
        coverage.expectations(specs[key])
        mutation.plan(specs[key])
        mutation.repair.validate(specs[key])
    return specs, graph, order


def text(value):
    return isinstance(value, str) and bool(value.strip())


def document(root, name):
    if not text(name) or ":" in name or Path(name).anchor or ".." in Path(name).parts:
        raise ValueError("Expected a relative file path")
    path = (root / name).resolve(strict=True)
    if (root not in path.parents or not path.is_file()
            or name.lower().endswith(".kr.md") or path.name.lower().endswith(".kr.md")):
        raise ValueError(f"Unavailable or excluded file: {name}")
    return path


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


COMPILERS = {
    "csc.exe": {".cs"},
    "dotnet.exe": {".cs"},
    "cl.exe": {".c", ".cc", ".cpp", ".cxx"},
    "gcc.exe": {".c"},
    "g++.exe": {".cc", ".cpp", ".cxx"},
    "clang.exe": {".c"},
    "clang++.exe": {".cc", ".cpp", ".cxx"},
}
MANAGED = ("csc.exe", "dotnet.exe")


def sdk_files(exe):
    return [str(Path(exe).with_suffix(s)).replace("\\", "/")
            for s in (".dll", ".deps.json", ".runtimeconfig.json")]


def validate_build(spec):
    build = spec["build"]
    output = spec["run"][0]
    if (not isinstance(build, list) or len(build) < 2 or not all(text(v) for v in build)
            or build[0] not in COMPILERS or len(set(build[1:])) != len(build) - 1
            or any(src not in spec["targets"] or Path(src).suffix not in COMPILERS[build[0]]
                   for src in build[1:])):
        raise ValueError("Build needs a supported compiler and declared source files")
    if (Path(output).suffix.lower() != ".exe" or output.startswith(("-", "/"))
            or ":" in output or Path(output).anchor or ".." in Path(output).parts
            or Path(output) in map(Path, spec["targets"])):
        raise ValueError("Expected a separate relative .exe output")
    if build[0] == "dotnet.exe":
        if (not isinstance(spec.get("framework"), str)
                or not re.fullmatch(r"net(?:[89]|[1-9][0-9]+)\.0", spec["framework"])):
            raise ValueError("SDK checks need an installed framework")
        if set(map(Path, sdk_files(output))) & set(map(Path, spec["targets"])):
            raise ValueError("SDK host files must be distinct from targets")
    elif "framework" in spec:
        raise ValueError("Use dotnet.exe to select a target framework")


def needs_modules(spec):
    return ("modules" in spec or "children" in spec or "tasks" in spec
            or spec.get("build", [None])[0] == "dotnet.exe")


def probe_path(compiler):
    return Path(__file__).with_name("OneStepEvidence.cs" if compiler in MANAGED else "onestep_module.h")


def per_instance(spec):
    """Simple one-shot declarations retain their original EXE-keyed receipts."""
    return "tasks" in spec or any({"count", "children", "work"} & child.keys()
                                  for child in spec.get("children", {}).values())


def descendants(spec):
    pending = [spec]
    while pending:
        owner = pending.pop()
        if "children" not in owner:
            continue
        children = owner["children"]
        if not isinstance(children, dict) or not children:
            raise ValueError("Expected a nonempty children mapping")
        for name, child in children.items():
            if (not isinstance(child, dict) or set(child) - {"entry", "sources", "modules", "children", "count", "work"}
                    or not isinstance(child.get("sources"), list) or not text(child.get("entry"))):
                raise ValueError(f"{name} needs sources and an entry checkpoint")
            count = child.get("count", 1)
            if type(count) is not int or count < 1:
                raise ValueError(f"{name} needs a positive integer count per parent")
            yield name, child
            pending.append(child)


def child_recipes(spec):
    """Compile each distinct image once, with the references used by all its roles."""
    recipes = {}
    for name, child in descendants(spec):
        item = recipes.setdefault(name, dict(sources=child["sources"], modules={}))
        if item["sources"] != child["sources"]:
            raise ValueError(f"Conflicting build sources for {name}")
        item["modules"].update(child.get("modules", {}))
    return recipes


def module_recipes(spec):
    """One build per DLL, with separate function obligations for each consumer."""
    recipes = {}
    for owner in [spec, *(child for _, child in descendants(spec))]:
        for name, mod in owner.get("modules", {}).items():
            if recipes.setdefault(name, mod)["sources"] != mod["sources"]:
                raise ValueError(f"Conflicting build sources for {name}")
    return recipes


def validate_children(spec):
    compiler = spec.get("build", [None])[0]
    if compiler not in ("cl.exe", *MANAGED):
        raise ValueError("Children require an MSVC or C# build")
    for name, child in descendants(spec):
        validate_sources(spec, name, child["sources"], [child["entry"]])
        if "work" in child:
            if "count" in child:
                raise ValueError(f"{name}: choose work or a fixed count")
            work_evidence.validate(child["work"], name)
        if "modules" in child:
            validate_modules(dict(spec, modules=child["modules"]))
    paths = set(map(Path, spec["targets"]))
    for name in [spec["run"][0], *child_recipes(spec)]:
        path = Path(name)
        if (path in paths or path.suffix.lower() != ".exe" or path.anchor or ".." in path.parts
                or ":" in name or name.startswith("-")):
            raise ValueError(f"Invalid child or host path: {name}")
        paths.add(path)
        if compiler == "dotnet.exe":
            for file in map(Path, sdk_files(name)):
                if file in paths:
                    raise ValueError(f"Overlapping SDK output: {file}")
                paths.add(file)
    for name in module_recipes(spec):
        if Path(name) in paths:
            raise ValueError(f"Overlapping child module output: {name}")
        paths.add(Path(name))


def validate_modules(spec):
    modules = spec["modules"]
    compiler = spec.get("build", [None])[0]
    if not isinstance(modules, dict) or not modules or compiler not in ("cl.exe", *MANAGED):
        raise ValueError("Modules require a nonempty mapping and an MSVC or C# build")
    outputs = set(map(Path, spec["targets"]))
    if compiler == "dotnet.exe":
        outputs.update(map(Path, sdk_files(spec["run"][0])))
    for name, module in modules.items():
        path = Path(name)
        if (not isinstance(module, dict) or set(module) != {"sources", "functions"}
                or path in outputs or path.suffix.lower() != ".dll" or path.anchor
                or ":" in name or ".." in path.parts or name.startswith("-")):
            raise ValueError(f"Invalid module declaration: {name}")
        outputs.add(path)
        validate_sources(spec, name, module["sources"], module["functions"])


def validate_sources(spec, name, sources, functions):
    compiler = spec["build"][0]
    for field, values in (("sources", sources), ("functions", functions)):
        if (not isinstance(values, list) or not values or not all(text(v) for v in values)
                or len(set(values)) != len(values)):
            raise ValueError(f"{name} needs distinct {field}")
    if any(s not in spec["targets"] or Path(s).suffix not in COMPILERS[compiler] for s in sources):
        raise ValueError(f"{name} needs declared sources for {compiler}")
    if compiler in MANAGED:
        if any(not re.fullmatch(r"[\w+]+(?:\.[\w+]+)+\([^()\s]*\)", f) for f in functions):
            raise ValueError(f"{name} needs qualified method signatures such as Math.Double(System.Int32)")
    elif any(not f.isascii() or not f.isidentifier() or len(f) >= 128 for f in functions):
        raise ValueError(f"{name} needs simple function names")


def check_identity(name, build):
    if (not text(build.get("assembly")) or not text(build.get("mvid"))
            or not re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", build["mvid"])):
        raise ValueError(f"Missing managed assembly identity: {name}")


def check_module_builds(root, spec, record):
    builds = record.get("modules")
    recipes = module_recipes(spec)
    if not isinstance(builds, dict) or builds.keys() != recipes.keys():
        raise ValueError("Missing or unexpected DLL build")
    for name, module in recipes.items():
        path = document(root, name)
        build = builds[name]
        if (not isinstance(build, dict) or path != root / name or build.get("exit") != 0
                or build.get("recipe") != [spec["build"][0], *module["sources"]]
                or build.get("output") != name or build.get("inputs") != fingerprint(record["inputs"])
                or build.get("sha256") != file_digest(path)):
            raise ValueError(f"Missing or stale DLL: {name}")
        if spec["build"][0] in MANAGED:
            check_identity(name, build)
    if "children" in spec:
        children = record.get("child_builds")
        expected = child_recipes(spec)
        if not isinstance(children, dict) or children.keys() != expected.keys():
            raise ValueError("Missing or unexpected child builds")
        compiler = spec["build"][0]
        for name, child in expected.items():
            item = children[name]
            path = document(root, name)
            if (not isinstance(item, dict) or item.get("recipe") != [compiler, *child["sources"]]
                    or path != root / name or item.get("output") != name or item.get("exit") != 0
                    or item.get("inputs") != fingerprint(record["inputs"])
                    or item.get("sha256") != file_digest(path)):
                raise ValueError(f"Missing or stale child: {name}")
            if compiler == "csc.exe":
                check_identity(name, item)
            if compiler == "dotnet.exe":
                check_runtime_files(root, name, item)
    if spec["build"][0] == "dotnet.exe":
        check_runtime_files(root, spec["run"][0], record["build"])


def check_runtime_files(root, exe, build):
    files = build.get("runtime_files")
    names = sdk_files(exe)
    if not isinstance(files, dict) or set(files) != set(names):
        raise ValueError("Missing SDK host files")
    for name, item in files.items():
        path = document(root, name)
        if not isinstance(item, dict) or path != root / name or item.get("sha256") != file_digest(path):
            raise ValueError(f"Stale SDK host file: {name}")
    check_identity(names[0], files[names[0]])


def check_module_calls(root, spec, record):
    trace_id = record.get("trace_id")
    if not text(trace_id):
        raise ValueError("Missing module observations")
    compiler = spec["build"][0]
    parent = record["image"]["pid"]
    check_observations(root, compiler, spec["run"][0], spec, record["build"], record["modules"],
                       parent, trace_id, record.get("loaded"))
    if "tasks" not in spec and any(k in record for k in ("task_events", "task_oracle", "observation")):
        raise ValueError("Unexpected runtime task evidence")
    if "children" not in spec and "tasks" not in spec:
        return
    children = record.get("children")
    if not isinstance(children, dict) or not isinstance(record.get("child_builds"), dict):
        raise ValueError("Missing child process observations")
    if record.get("process_count") != 1 + len(children):
        raise ValueError("Unexpected process count in verification job")

    # Arrival order is not ancestry. A grandchild can report before its parent.
    by_parent = {}
    seen = {parent}
    by_pid = per_instance(spec)
    for key, item in children.items():
        image = item.get("image") if isinstance(item, dict) else None
        if not isinstance(image, dict):
            raise ValueError("Invalid process observation")
        pid, ppid = image.get("pid"), item.get("parent_pid")
        name = item.get("exe") if by_pid else key
        if (not text(name) or name not in record["child_builds"]
                or type(pid) is not int or pid <= 0 or pid in seen
                or type(ppid) is not int or ppid <= 0 or ppid == pid
                or (by_pid and key != str(pid))
                or image.get("path") != str(root / name)
                or image.get("sha256") != record["child_builds"][name]["sha256"]
                or image.get("method") != "QueryFullProcessImageNameW"
                or item.get("trace_id") != trace_id
                or type(item.get("exit")) is not int or item["exit"] != 0):
            raise ValueError(f"Invalid child process evidence or unsuccessful exit: {key}")
        seen.add(pid)
        by_parent.setdefault(ppid, {}).setdefault(name, []).append(item)

    work = work_evidence.WorkAudit(record)
    pending = [(parent, spec)]
    while pending:
        ppid, owner = pending.pop()
        groups = by_parent.pop(ppid, {})
        for name, child in owner.get("children", {}).items():
            items = groups.pop(name, [])
            expected = child.get("count", 1)
            if "work" in child:
                work.check(ppid, name, child["work"], items)
            elif len(items) != expected:
                raise ValueError(f"Parent PID {ppid}: expected {expected} x {name}, observed {len(items)}")
            for item in items:
                pid = item["image"]["pid"]
                try:
                    check_observations(root, compiler, name, child, record["child_builds"][name],
                                       record["modules"], pid, trace_id, item.get("loaded"))
                except ValueError as exc:
                    raise ValueError(f"PID {pid}: {exc}") from exc
                pending.append((pid, child))
        if groups:
            raise ValueError(f"Unexpected child of PID {ppid}: {', '.join(groups)}")
    if by_parent:
        raise ValueError("Disconnected or cyclic process observations")
    work.finish()
    if "receiver" in spec.get("tasks", {}):
        import effect_evidence
        effect_evidence.verify_storage(root, spec, record)


def check_observations(root, compiler, exe, owner, build, modules, pid, trace_id, observed):
    if not isinstance(observed, dict):
        raise ValueError(f"Missing module observations for {exe}")
    managed = compiler in MANAGED
    requirements = {n: m["functions"] for n, m in owner.get("modules", {}).items()}
    builds = {name: modules[name] for name in requirements}
    if compiler == "dotnet.exe":
        host = sdk_files(exe)[0]
        builds[host] = build["runtime_files"][host]
        requirements[host] = [owner["entry"]] if "entry" in owner else []
    elif "entry" in owner:
        builds[exe] = build
        requirements[exe] = [owner["entry"]]
    gaps = []
    if set(observed) - set(builds):
        raise ValueError("Unexpected module observations")
    for name, build in builds.items():
        image = observed.get(name)
        if not image:
            if name == exe and "entry" in owner:
                gaps.append("entry checkpoint unverified")
            else:
                gaps.append(f"{name}: load unverified")
            continue
        if not isinstance(image, dict) or not isinstance(image.get("functions"), list):
            raise ValueError(f"Invalid module observations: {name}")
        method = "CLR.StackFrame" if image["functions"] else "CLR.Module"
        if (image.get("path") != str(root / name)
                or image.get("pid") != pid
                or image.get("trace_id") != trace_id
                or image.get("method") != (method if managed else "K32GetModuleFileNameExW")
                or image.get("sha256") != build["sha256"]
                or (managed and any(image.get(k) != build[k] for k in ("assembly", "mvid")))
                or not all(text(f) for f in image["functions"])):
            raise ValueError(f"Invalid module evidence: {name}")
        required = requirements[name]
        missing = [f for f in required if f not in image["functions"]]
        if missing:
            gaps.append(f"{name}: loaded, execution unverified for {missing}")
    if gaps:
        raise ValueError(f"{exe}: " + ", ".join(gaps))


def check_binary(root, spec, record):
    build, image = record.get("build"), record.get("image")
    if not isinstance(build, dict) or not isinstance(image, dict):
        raise ValueError("Missing build or process evidence")
    path = document(root, spec["run"][0])
    digest = file_digest(path)
    if (path != root / spec["run"][0] or build.get("exit") != 0
            or build.get("recipe") != spec["build"]
            or build.get("inputs") != fingerprint(record["inputs"])
            or build.get("sha256") != digest or image.get("sha256") != digest
            or image.get("path") != str(path) or image.get("method") != "QueryFullProcessImageNameW"
            or type(image.get("pid")) is not int or image["pid"] <= 0):
        raise ValueError("Stale or inconsistent build, binary or process image")
    if needs_modules(spec):
        check_module_builds(root, spec, record)
    if "trace" in record["inputs"]:
        import compiled_coverage
        compiled_coverage.verify_symbols(root, record)


def run_inputs(root, key, spec, versions):
    targets = {}
    for name in spec["targets"]:
        path = document(root, name)
        if path != root / name or path.suffix.lower() == ".pyc":
            raise ValueError(f"Use direct target files without links or bytecode: {name}")
        targets[name] = change_evidence.check_digest(spec, name, file_digest(path))
    inputs = dict(format=1, check=key, workspace=fingerprint(str(root)), definition=fingerprint(spec),
                  parents={p: versions[p] for p in spec.get("depends_on", [])},
                  targets=targets, argv=spec["run"])
    if "_source_review" in spec:
        review = spec["_source_review"]
        for source in [review, *review.get("references", [])]:
            if file_digest(document(root, source["path"])) != source["sha256"]:
                raise ValueError("Requirement text changed during verification: " + source["path"])
        inputs["source_review"] = review
        inputs["source_tool"] = file_digest(Path(requirement_text.__file__))
        inputs["readiness_tool"] = file_digest(Path(requirement_readiness.__file__))
    if "_stage_trace" in spec:
        inputs["stage_trace"] = stage_trace.binding(root, spec, targets, sys.modules[__name__])
    if "intent_change" in spec:
        inputs["intent_change"] = intent_change.bind(root, spec, targets, sys.modules[__name__])
    coverage.bind(inputs, spec)
    stage_trace.attach(root, spec, inputs, sys.modules[__name__])
    if "mutations" in spec:
        inputs["mutation_tool"] = file_digest(Path(mutation.__file__))
        if "strengthen" in spec:
            inputs["repair_tool"] = file_digest(Path(mutation.repair.__file__))
            inputs["case_tool"] = file_digest(Path(requirement_cases.__file__))
    if "tasks" in spec:
        inputs["tasks"] = spec["tasks"]
        if "processing" in spec["tasks"]:
            import processing_evidence
            inputs["processor_sha256"] = file_digest(processing_evidence.HOST)
            inputs["processor_python_sha256"] = file_digest(processing_evidence.INTERPRETER)
    if needs_modules(spec):
        inputs["modules"] = spec.get("modules", {})
        if "children" in spec:
            inputs["children"] = spec["children"]
        if spec["build"][0] == "dotnet.exe":
            inputs["framework"] = spec["framework"]
        inputs["probe_sha256"] = file_digest(probe_path(spec["build"][0]))
    return inputs


def validate_execution(root, key, spec, versions, row):
    record = row.get("execution")
    if not isinstance(record, dict) or record.get("inputs") != run_inputs(root, key, spec, versions):
        raise ValueError("Missing or stale execution inputs")
    intent_change.verify(spec, record, sys.modules[__name__])
    stage_trace.verify(root, spec, record, sys.modules[__name__])
    coverage.verify(record)
    mutation.verify(spec, record)
    if "build" in spec:
        check_binary(root, spec, record)
    if needs_modules(spec):
        check_module_calls(root, spec, record)
    if "tasks" in spec:
        task_evidence.verify(spec, record)
    if record.get("exit") != 0 or not text(record.get("stdout")):
        raise ValueError("Execution failed or produced no observation")
    return record


def captured(root, key, spec, versions, row):
    record = validate_execution(root, key, spec, versions, row)
    if "processing" in spec.get("tasks", {}):
        import processing_evidence
        processing_evidence.verify(root, record)
    elif "processing" in record:
        raise ValueError("Unexpected business processing evidence")
    return fingerprint(record), record["stdout"].strip()


def validate_proof(spec):
    if not isinstance(spec, dict):
        raise ValueError("Expected a check definition")
    if "run" in spec:
        raise ValueError("Run evidence requires run_evidence.py")
    for field in ("source", "check", "expected", "proof"):
        if not text(spec.get(field)):
            raise ValueError(f"Missing {field}")
    if spec.get("mode", "exact") not in ("exact", "review"):
        raise ValueError("Unknown comparison mode")
    if "when" in spec and not text(spec["when"]):
        raise ValueError("Empty applicability condition")
    targets = spec.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ValueError("Missing targets")
    if not all(text(name) for name in targets):
        raise ValueError("Expected target file names")


def snapshot(root, key, spec, versions):
    """Bind one decision to its own contract, affected files and saved observation."""
    validate_proof(spec)
    targets = spec["targets"]
    digest = hashlib.sha256(json.dumps([key, spec], sort_keys=True).encode("utf-8"))
    for parent in spec.get("depends_on", []):
        digest.update(bytes.fromhex(versions[parent]))
    for name in targets:
        current = change_evidence.check_digest(spec, name, file_digest(document(root, name)))
        digest.update(bytes.fromhex(current))
    proof = document(root, spec["proof"]).read_bytes()
    observed = proof.decode("utf-8-sig").strip()
    if not observed:
        raise ValueError("Empty proof")
    digest.update(proof)
    return digest.hexdigest(), observed


def verify_control(spec, proof, observed):
    """Compare two observations from the same capture with independent expectations."""
    try:
        values = json.loads(proof, object_pairs_hook=unique)
    except (ValueError, RecursionError) as exc:
        raise ValueError("Invalid control proof JSON") from exc
    if not isinstance(values, dict) or set(values) != {"primary", "control"}:
        raise ValueError("Control proof needs exactly primary and control")
    if values["primary"] != spec["expected"] or observed != values["primary"]:
        raise ValueError("Primary observation differs from the recorded or expected result")
    if values["control"] != spec["control"]["expected"]:
        raise ValueError("Unexpected control result")


def verify(root, key, spec, row, versions, require_control, trusted):
    if not isinstance(row, dict):
        raise ValueError("Missing result")
    status = row.get("status")
    if status not in ("PASS", "FAIL", "BLOCKED", "N/A"):
        raise ValueError("Unknown or missing status")
    if status != "PASS" and not text(row.get("reason")):
        raise ValueError(f"{status} needs a reason")
    if status in ("BLOCKED", "FAIL"):
        raise ValueError(f"{status}: {row['reason']}")
    if "run" in spec:
        if not trusted or status != "PASS":
            raise ValueError("Execution requires a trusted runner digest and a passing run")
        version, proof = captured(root, key, spec, versions, row)
    else:
        if trusted and status == "PASS":
            raise ValueError("Missing execution declaration")
        version, proof = snapshot(root, key, spec, versions)
        if row.get("snapshot") != version:
            raise ValueError("Missing or stale snapshot")
    observed = row.get("observed")
    if status == "PASS":
        gap = policy.control_gap(spec, require_control)
        if gap:
            raise ValueError(gap)
        if "control" in spec:
            verify_control(spec, proof, observed)
            return version
    if not text(observed) or (observed not in proof.splitlines() and observed != proof):
        raise ValueError("Observed text absent from proof")
    if status == "N/A":
        if "when" not in spec:
            raise ValueError("Unconditional check cannot be N/A")
    elif spec.get("mode", "exact") == "review":
        if not text(row.get("reason")):
            raise ValueError("Review needs a reason linking observation to expectation")
    elif proof != spec["expected"] or observed != proof:
        raise ValueError("Expected and observed results differ")
    return version


def dependencies(specs):
    graph = {}
    for key, spec in specs.items():
        if not isinstance(spec, dict):
            raise ValueError(f"{key}: expected a check definition")
        if "work" in spec:
            raise ValueError(f"{key}: work belongs on a child declaration")
        if "build" in spec and "run" not in spec:
            raise ValueError(f"{key}: build requires run")
        if "run" in spec:
            args, targets = spec["run"], spec.get("targets")
            if (not isinstance(args, list) or not args or not all(text(v) for v in args)
                    or not isinstance(targets, list) or not all(text(v) for v in targets)
                    or not all(text(spec.get(k)) for k in ("source", "check", "expected"))
                    or "proof" in spec or spec.get("mode", "exact") != "exact"):
                raise ValueError(f"{key}: run needs an exact check with declared targets")
            if "build" in spec:
                validate_build(spec)
            elif args[0] not in targets or not args[0].endswith(".py"):
                raise ValueError(f"{key}: Python script must be in targets")
        if "modules" in spec:
            validate_modules(spec)
        if "children" in spec:
            validate_children(spec)
        if "tasks" in spec:
            task_evidence.validate(spec)
        needs = spec.get("depends_on", [])
        if (not isinstance(needs, list) or not all(text(k) for k in needs)
                or len(needs) != len(set(needs))):
            raise ValueError(f"{key}: depends_on must list distinct check IDs")
        for parent in needs:
            if parent not in specs:
                raise ValueError(f"{key}: unknown prerequisite {parent}")
        stage = spec.get("defined_at", 2)
        if type(stage) is not int or not 1 <= stage <= 9:
            raise ValueError(f"{key}: defined_at must be a step from 1 to 9")
        if "revision" in spec and not text(spec["revision"]):
            raise ValueError(f"{key}: revision must be a nonempty string")
        if "control" in spec:
            control = spec["control"]
            if (spec.get("mode", "exact") != "exact" or not isinstance(control, dict)
                    or set(control) != {"case", "expected"}
                    or not all(text(v) for v in control.values())
                    or not text(spec.get("expected"))
                    or control["expected"].strip() == spec["expected"].strip()):
                raise ValueError(f"{key}: control needs an exact check, case and distinct expected result")
        if "intent_change" in spec:
            intent_change.validate(spec)
        if "_stage_trace" in spec:
            raise ValueError("Stage trace is derived by the verifier")
        if "_intent_review" in spec:
            raise ValueError("Intent review is derived by the verifier")
        policy.validate(key, spec, specs)
        graph[key] = needs
    return graph


def required_ids(graph, order, selected):
    needed = set(selected)
    if needed - graph.keys():
        raise ValueError(f"Unknown check ID: {sorted(needed - graph.keys())}")
    for key in reversed(order):
        if key in needed:
            needed.update(graph[key])
    return needed


def fingerprints(root, specs, graph, order, selected):
    needed = required_ids(graph, order, selected)
    versions = {}
    for key in order:
        if key in needed:
            versions[key], _ = snapshot(root, key, specs[key], versions)
    return {key: versions[key] for key in selected}


CAUSES = {"scope": 1, "requirements": 2, "plan": 3, "design": 5, "implementation": 7}


def recovery(spec, row):
    """Route a reported diagnosis. A mismatch alone cannot identify a faulty stage."""
    if not isinstance(row, dict):
        return dict(action="verify", return_to=8)
    status = row.get("status")
    if status == "BLOCKED":
        return dict(action="unblock", return_to=None)
    if status != "FAIL" or not text(row.get("reason")):
        return dict(action="verify", return_to=8)
    cause = row.get("cause", "unknown")
    attempts = row.get("failed_corrections", 0)
    if (not text(cause) or type(attempts) is not int or attempts < 0
            or cause not in (*CAUSES, "verification", "unknown")):
        return dict(action="correct_diagnosis", return_to=None)
    stage = spec.get("defined_at", 2) if cause == "verification" else CAUSES.get(cause)
    if attempts >= 2:
        return dict(action="reassess", return_to=stage)
    if stage is None:
        return dict(action="diagnose", return_to=None)
    return dict(action="repair_check" if cause == "verification" else "correct", return_to=stage)


def reported_origins(specs, graph, results):
    """A failure observed at integration can disprove a shared upstream decision."""
    reports = {}
    for key, row in results.items():
        if key not in graph or not isinstance(row, dict) or "origin" not in row:
            continue
        origin = row["origin"]
        pending = list(graph[key])
        seen = set()
        while pending:
            parent = pending.pop()
            if parent not in seen:
                seen.add(parent)
                pending.extend(graph[parent])
        if not text(origin) or origin not in seen:
            raise ValueError(f"{key}: origin must be an upstream check ID")
        route = recovery(specs[origin], row)
        if row.get("status") != "FAIL" or route["return_to"] is None:
            raise ValueError(f"{key}: origin requires a diagnosed failure with a reason")
        reports.setdefault(origin, {})[key] = route
    return reports


def upstream_action(routes):
    if len({route["return_to"] for route in routes}) > 1:
        return dict(action="diagnose", return_to=None)
    if any(route["action"] == "reassess" for route in routes):
        return dict(action="reassess", return_to=routes[0]["return_to"])
    if any(route != routes[0] for route in routes):
        return dict(action="diagnose", return_to=None)
    return routes[0]


def audit(root, specs, graph, order, results, require_control=False, trusted=False, require_execution=False,
          require_mutations=False):
    issues = {key: "Unknown check ID" for key in results.keys() - specs.keys()}
    reports = reported_origins(specs, graph, results)
    versions, actions = {}, {}
    for key in order:
        spec, row = specs[key], results.get(key)
        status = row.get("status") if isinstance(row, dict) else None
        waiting = [p for p in graph[key] if p in issues or
                   (results[p]["status"] == "N/A" and status != "N/A")]
        if key in reports and status not in ("FAIL", "BLOCKED"):
            issues[key] = "Reopened by: " + ", ".join(reports[key])
            actions[key] = dict(upstream_action(list(reports[key].values())), waiting_for=waiting)
        elif waiting and status not in ("FAIL", "BLOCKED"):
            issues[key] = "Unmet prerequisite: " + ", ".join(waiting)
            actions[key] = dict(action="recheck", return_to=8, waiting_for=waiting)
        else:
            try:
                versions[key] = verify(root, key, spec, row, versions, require_control, trusted)
            except (ValueError, OSError, RuntimeError) as exc:
                issues[key] = str(exc)
                route = recovery(spec, row)
                if status == "FAIL" and "origin" in row:
                    route = dict(action="recheck", return_to=8, origin=row["origin"])
                elif status == "FAIL" and key in reports:
                    route = upstream_action([route, *reports[key].values()])
                actions[key] = dict(route, waiting_for=waiting)
        if key in reports:
            actions[key]["reported_by"] = list(reports[key])
    execution, blocked = coverage.report(specs, order, results, issues, require_execution)
    tests, gaps = mutation.report(specs, order, results, issues, require_mutations)
    for key, reason in gaps.items():
        blocked.setdefault(key, reason)
    for key in order:
        waiting = [p for p in graph[key] if p in blocked]
        if waiting:
            blocked[key] = "Unmet prerequisite: " + ", ".join(waiting)
        if key in blocked and key not in issues:
            issues[key] = blocked[key]
            actions[key] = dict(action="recheck" if waiting else "extend_tests", return_to=7, waiting_for=waiting)
    output = dict(complete=not issues, checks=len(specs), issues=issues, execution_coverage=execution)
    if tests["status"] != "not-requested":
        output["mutation_testing"] = tests
    if issues:
        output.update(recovery=actions, recheck_order=[k for k in order if k in actions],
                      unaffected=[k for k in order if k not in actions])
    return output


def readiness(root, specs, graph, order, results, key, require_control=False, trusted=False, require_execution=False,
          require_mutations=False):
    """Check prerequisites for starting an applicable check, never the check itself."""
    needed = required_ids(graph, order, [key]) - {key}
    if results.keys() - specs.keys():
        raise ValueError(f"Unknown result IDs: {sorted(results.keys() - specs.keys())}")
    # Keep all diagnoses, including consumers that reopened a shared decision.
    ancestors = [parent for parent in order if parent in needed]
    issues = audit(root, specs, graph, ancestors, results, require_control, trusted, require_execution, require_mutations)["issues"]
    for parent in ancestors:
        if parent not in issues and results[parent]["status"] == "N/A":
            issues[parent] = "N/A cannot satisfy a required prerequisite"
    return dict(before=key, ready=not issues, issues=issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("--require-derived", nargs=2, action="append", metavar=("ID", "CLAUSE"), default=[],
                        help="Require automatic semantic probes from this source clause (repeatable)")
    parser.add_argument("--require-semantics", nargs=2, action="append", metavar=("ID", "CLAUSE"), default=[],
                        help="Require semantic replay for a specific stage obligation (repeatable)")
    parser.add_argument("--require-stages", action="append", metavar="ID", default=[],
                        help="Require plan, design and execution trace for this in-scope check ID")
    parser.add_argument("--require-review", action="append", metavar="ID", default=[],
                        help="Require intent clause review for this in-scope check ID (repeatable)")
    parser.add_argument("--require-intent", action="append", metavar="ID", default=[],
                        help="Require a reviewed change and reversal runs for this check ID (repeatable)")
    parser.add_argument("--require-source", action="store_true",
                        help="Require source text comparison for every executable check in scope")
    parser.add_argument("--require-mutations", action="store_true",
                        help="Require a mutation plan for each executable check in scope")
    parser.add_argument("--require-execution-coverage", action="store_true",
                        help="Also block unmeasured changes instead of reporting them separately")
    parser.add_argument("--all-changes", action="store_true",
                        help="Show every coverage path instead of the first 20 per list")
    parser.add_argument("--plan", action="store_true",
                        help="Explain verification depth, optionally using audited results")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--results", type=Path)
    parser.add_argument("--trusted", metavar="SHA256",
                        help="Require run evidence bound to a digest retained from run_evidence.py")
    parser.add_argument("--require-control", action="store_true",
                        help="Require contrasting evidence for every PASS evaluated with --results")
    parser.add_argument("--show-work", action="store_true",
                        help="List verified worker arguments and results after a trusted audit")
    parser.add_argument("--before", metavar="ID", action="append",
                        help="With --results, check prerequisites for starting one ID")
    mode.add_argument("--snapshot", nargs="*", metavar="ID",
                      help="Print fingerprints after checks, optionally for selected IDs only")
    args = parser.parse_args()
    if args.require_mutations and args.snapshot is not None:
        parser.error("--require-mutations needs --plan or --results")
    if args.require_execution_coverage and args.snapshot is not None:
        parser.error("--require-execution-coverage needs --plan or --results")
    if args.all_changes and (args.before or not (args.plan or args.results)):
        parser.error("--all-changes requires a full --plan or --results audit")
    if args.plan and (args.snapshot is not None or args.before):
        parser.error("--plan cannot be used with --snapshot or --before")
    if not args.plan and args.snapshot is None and not args.results:
        parser.error("Choose --plan, --results or --snapshot")
    if args.show_work and (args.trusted is None or not args.results or args.before):
        parser.error("--show-work needs --results and --trusted without --before")
    if args.trusted is not None and not args.results:
        parser.error("--trusted requires --results")
    if args.require_control and not (args.results or args.plan):
        parser.error("--require-control requires --results or --plan")
    if args.before and (not args.results or len(args.before) != 1):
        parser.error("Use --before once with --results")
    try:
        root = args.requirements.resolve().parent
        specs, graph, order = requirements(args.requirements, args.before or args.snapshot, bool(args.before))
        for key, clause in args.require_derived:
            if clause not in specs.get(key, {}).get("_stage_trace", {}).get("derived", {}):
                raise ValueError(f"Missing required derivation for {key} {clause}")
        for key, clause in args.require_semantics:
            if clause not in specs.get(key, {}).get("_stage_trace", {}).get("semantics", {}):
                raise ValueError(f"Missing required semantics for {key} {clause}")
        for key in args.require_stages:
            if "_stage_trace" not in specs.get(key, {}):
                raise ValueError("Missing required stage_trace for " + key)
        for key in args.require_review:
            if "_intent_review" not in specs.get(key, {}):
                raise ValueError("Missing required intent_review for " + key)
        for key in args.require_intent:
            if "intent_change" not in specs.get(key, {}):
                raise ValueError("Missing required intent_change for " + key)
        if args.require_source:
            scoped = required_ids(graph, order, args.before or args.snapshot) if args.before or args.snapshot else order
            missing = [k for k in order if k in scoped and k not in (args.before or [])
                       and "run" in specs[k] and "_source_review" not in specs[k]]
            if missing:
                raise ValueError(f"Missing requirement text for {missing}")
        if args.results:
            results = read(args.results, args.trusted)
            options = dict(require_control=args.require_control, trusted=args.trusted is not None,
                           require_execution=args.require_execution_coverage, require_mutations=args.require_mutations)
            if args.before:
                output = readiness(root, specs, graph, order, results, args.before[0], **options)
            else:
                output = audit(root, specs, graph, order, results, **options)
                selection = policy.plan(specs, order, args.require_control, results, output)
                output["level"] = selection["level"]
                changed = {k: sorted(specs[k]["intent_change"]["changes"]) for k in order
                           if "intent_change" in specs[k] and k not in output["issues"]}
                if changed:
                    output["verified_changes"] = changed
                traced = {k: specs[k]["_stage_trace"]["ids"] for k in order
                          if "_stage_trace" in specs[k] and k not in output["issues"]}
                if traced:
                    output["verified_stages"] = traced
                    verified = {k: specs[k]["_stage_trace"]["semantics"] for k in traced
                                if "semantics" in specs[k]["_stage_trace"] and results[k]["status"] == "PASS"}
                    if verified:
                        output["verified_semantics"] = verified
                        derived = {k: {clause: counts[clause] for clause in specs[k]["_stage_trace"]["derived"]}
                                   for k, counts in verified.items() if "derived" in specs[k]["_stage_trace"]}
                        if derived:
                            output["verified_derived"] = derived
                if args.plan:
                    output.update(selection)
                if args.show_work:
                    output["work"] = {
                        key: work_evidence.summary(results[key]["execution"]) for key in order
                        if key not in output["issues"] and results[key]["status"] == "PASS"
                        and any("work" in child for _, child in descendants(specs[key]))
                    }
                    for key in order:
                        if key not in output["issues"] and results[key]["status"] == "PASS" and "tasks" in specs[key]:
                            rows = task_evidence.verify(specs[key], results[key]["execution"])
                            if "processing" in specs[key]["tasks"]:
                                import processing_evidence
                                processing_evidence.describe(results[key]["execution"], rows)
                            output["work"].setdefault(key, []).extend(rows)
        elif args.plan:
            for key, spec in specs.items():
                if "run" not in spec:
                    validate_proof(spec)
                elif "intent_change" in spec:
                    run_inputs(root, key, spec, {p: "pending" for p in graph[key]})
            output = policy.plan(specs, order, args.require_control)
            execution, blocked = coverage.report(specs, order, strict=args.require_execution_coverage)
            output["execution_coverage"] = execution
            tests, gaps = mutation.report(specs, order, strict=args.require_mutations)
            if tests["status"] != "not-requested":
                output["mutation_testing"] = tests
            blocked.update(gaps)
            for key, reason in blocked.items():
                output["gaps"].setdefault(key, reason)
                output["plan"][key].update(level="expanded", action="define-coverage")
                output["plan"][key]["reasons"].append(reason)
                output["level"] = "expanded"
                output["guidance"].update(policy.GUIDANCE)
        else:
            output = fingerprints(root, specs, graph, order, args.snapshot or specs)
        if args.plan or (args.results and not args.before):
            change_coverage.apply(output, args.requirements, specs, args.results, args.all_changes)
            if args.plan:
                from verification_schedule import advisory
                output["schedule"] = advisory(specs, order, output)
            if args.plan and output["coverage"]["status"] == "incomplete":
                output["guidance"].update(policy.GUIDANCE)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(output, indent=2, sort_keys=True))
    if args.before:
        return int(not output["ready"])
    if args.plan and not args.results:
        return int(bool(output["gaps"]) or output["coverage"]["status"] == "incomplete")
    return int(bool(args.results) and not output["complete"])


if __name__ == "__main__":
    raise SystemExit(main())
