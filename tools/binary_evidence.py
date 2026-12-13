"""Build declared sources and verify execution of a Windows host and its workers."""
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

import check_evidence as evidence
import compiled_coverage
import boundary_coverage
import effect_evidence


def now():
    return datetime.now(timezone.utc).isoformat()


def compile_binary(folder, inputs, build, timeout, dll=None, child=None, owner=None):
    tool = Path(build[0]).resolve(strict=True)
    compiler = tool.name.lower()
    sources = [str(evidence.document(folder, name)) for name in build[1:]]
    output = folder / (dll or child or inputs["argv"][0])
    libraries = (owner or inputs).get("modules", {})
    if folder not in output.resolve().parents or output.exists():
        raise ValueError("Build output must be new and inside the staged tree")
    output.parent.mkdir(parents=True, exist_ok=True)
    if compiler == "cl.exe":
        args = ["/nologo", "/EHsc", "/Fe:" + str(output), *sources, "/link", "/INCREMENTAL:NO"]
        if "trace" in inputs:
            args[:0] = ["/Od", "/Z7"]
            symbols = boundary_coverage.declarations(inputs, build[1:])
            if symbols:
                header = output.with_suffix(".onestep.h")
                with header.open("x", encoding="ascii") as stream:
                    for symbol, kind in symbols:
                        stream.write(f"template<class T> static bool {symbol}(T) = delete;\n")
                        stream.write(f"static bool {symbol}({kind});\n")
                args.insert(0, "/FI" + str(header))
            args.extend(["/DEBUG:FULL", "/PROFILE"])
        if "modules" in inputs:
            args[:0] = ["/I" + str(folder)]
        if dll:
            args.insert(0, "/LD")
    elif compiler == "csc.exe":
        target = "library" if dll else "exe"
        args = ["/nologo", "/target:" + target, "/out:" + str(output), *sources]
        if "trace" in inputs and "modules" not in inputs:
            args.extend(["/debug:full", "/optimize-"])
        if "modules" in inputs:
            # Keep small methods visible in CLR stack frames, including leaf overloads.
            args.extend(["/optimize-", "/debug:full", str(folder / evidence.probe_path(compiler).name)])
            if not dll:
                args.extend("/reference:" + str(folder / name) for name in libraries)
    else:
        args = [*sources, "-o", str(output)]
    env = os.environ.copy()
    for name in ("CL", "_CL_", "LINK", "_LINK_"):
        env.pop(name, None)
    record = dict(recipe=[compiler, *build[1:]], compiler=str(tool),
                  compiler_sha256=evidence.file_digest(tool), args=args,
                  inputs=evidence.fingerprint(inputs), started=now())
    if "trace" in inputs:
        record["coverage"] = True
    if compiler == "dotnet.exe":
        from sdk_build import compile_sdk
        references = [] if dll else [folder / n for n in libraries]
        proc = compile_sdk(tool, output, sources, folder / evidence.probe_path(compiler).name,
                           inputs["framework"], timeout, record, references)
    else:
        proc = subprocess.run([str(tool), *args], cwd=folder, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout)
    record.update(finished=now(), exit=proc.returncode,
                  stdout=proc.stdout.decode("utf-8", "replace"), stderr=proc.stderr.decode("utf-8", "replace"))
    if proc.returncode:
        raise ValueError(f"Build failed ({proc.returncode}): {(record['stdout'] + record['stderr'])[-800:]}")
    if (output.resolve(strict=True) != output or not output.is_file()
            or evidence.file_digest(tool) != record["compiler_sha256"]):
        raise ValueError("Missing build output or compiler changed")
    if "trace" in inputs:
        compiled_coverage.symbols(output, compiler, folder, inputs, record)
    record["sha256"] = evidence.file_digest(output)
    if dll or child:
        record["output"] = dll or child
    return output, record


def inspect_assemblies(folder, probe, compiler, modules, timeout, framework=None):
    """Read identities from staged DLL metadata without executing their code."""
    with tempfile.TemporaryDirectory() as tmp:
        inspector = Path(tmp) / "inspect.exe"
        commands = []
        if framework:
            from sdk_build import compile_sdk
            proc = compile_sdk(compiler, inspector, [], probe, framework, timeout, {}, inspect=True)
            if proc.returncode:
                raise ValueError(f"SDK inspector build failed: {(proc.stdout + proc.stderr)[-800:]}")
        else:
            commands.append([compiler, "/nologo", "/define:ONESTEP_INSPECT", "/out:" + str(inspector), str(probe)])
        commands.append([str(inspector), *(str(folder / name) for name in modules)])
        for command in commands:
            result = subprocess.run(command, cwd=tmp, stdin=subprocess.DEVNULL,
                                    capture_output=True, timeout=timeout)
            if result.returncode:
                error = (result.stdout + result.stderr).decode("utf-8", "replace")
                raise ValueError(f"Managed metadata inspection failed: {error[-800:]}")
        lines = result.stdout.splitlines()
        if len(lines) != len(modules):
            raise ValueError("Missing managed metadata")
        for build, line in zip(modules.values(), lines):
            mvid, assembly = line.split(b" ", 1)
            build.update(mvid=str(uuid.UUID(mvid.decode("ascii"))),
                         assembly=base64.b64decode(assembly, validate=True).decode("utf-8"))


@contextmanager
def locked_image(path, digest):
    """Deny writers and deletion from comparison through process exit."""
    import ctypes
    from ctypes import wintypes
    import _winapi

    create = ctypes.WinDLL("kernel32", use_last_error=True).CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    handle = create(str(path), 0x80000000, 1, None, 3, 0, None)  # GENERIC_READ, SHARE_READ, OPEN_EXISTING
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if path.resolve(strict=True) != path or evidence.file_digest(path) != digest:
            raise ValueError("Existing binary differs from fresh build")
        yield
    finally:
        _winapi.CloseHandle(handle)


def process_image(process):
    import ctypes
    from ctypes import wintypes

    query = ctypes.WinDLL("kernel32", use_last_error=True).QueryFullProcessImageNameW
    query.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    query.restype = wintypes.BOOL
    size = wintypes.DWORD(32768)
    buf = ctypes.create_unicode_buffer(size.value)
    if not query(process, 0, buf, ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    return Path(buf.value).resolve(strict=True)


def observe(root, source, digest, phase, trace, timeout):
    """Run a reviewed, fingerprinted observer outside the application job."""
    request = dict(root=str(root), phase=phase, trace_id=trace)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "observer.py"
        shutil.copyfile(evidence.document(root, source), path)
        if evidence.file_digest(path) != digest:
            raise ValueError("Observer changed before execution")
        result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(path)],
                                input=json.dumps(request).encode(), capture_output=True,
                                cwd=tmp, timeout=timeout)
        if result.returncode or evidence.file_digest(path) != digest:
            raise ValueError(f"Observer failed or changed during {phase} observation")
    data = json.loads(result.stdout.decode("utf-8-sig"), object_pairs_hook=evidence.unique)
    return effect_evidence.snapshot(data, phase, trace)


def launch(path, digest, args, cwd, timeout, modules=None, runtime_files=None, children=None, by_pid=False,
           task_compiler=None, observer_inputs=None):
    """Inspect the OS-selected image before even a short-lived program can exit."""
    import ctypes
    from ctypes import wintypes
    import msvcrt
    import _winapi

    resume = ctypes.WinDLL("kernel32", use_last_error=True).ResumeThread
    resume.argtypes = [wintypes.HANDLE]
    resume.restype = wintypes.DWORD
    with ExitStack() as stack, locked_image(path, digest), open(os.devnull, "rb") as stdin, \
            tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        trace = None
        if modules or children or task_compiler or runtime_files:
            from module_trace import Trace
            tracked = dict(modules)
            for name, item in (children or {}).items():
                if "runtime_files" in item:
                    stack.enter_context(locked_image(cwd / name, item["sha256"]))
                else:
                    tracked[name] = item
            for files in [runtime_files or {}, *(b.get("runtime_files", {}) for b in (children or {}).values())]:
                for name, item in files.items():
                    if name.endswith(".dll"):
                        tracked[name] = item
                    else:
                        stack.enter_context(locked_image(cwd / name, item["sha256"]))
            for name, item in tracked.items():
                stack.enter_context(locked_image(cwd / name, item["sha256"]))
            if children or task_compiler:
                from child_trace import ChildTrace
                trace = ChildTrace(stack, cwd, tracked, children, by_pid, task_compiler)
            else:
                trace = Trace(stack, cwd, tracked)
        if "receiver" in (observer_inputs or {}).get("tasks", {}):
            from pipe_receiver import Receiver
            trace.receiver = Receiver(trace, cwd, observer_inputs)
        observer = (observer_inputs or {}).get("tasks", {}).get("observer")
        if observer:
            observer_hash = observer_inputs["targets"][observer]
            before = observe(cwd, observer, observer_hash, "before", trace.token, timeout)
        handles = [msvcrt.get_osfhandle(f.fileno()) for f in (stdin, stdout, stderr)]
        startup = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESTDHANDLES,
                                         hStdInput=handles[0], hStdOutput=handles[1],
                                         hStdError=handles[2], lpAttributeList={"handle_list": handles})
        cmd = subprocess.list2cmdline([str(path), *args])
        try:
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            # Keep the initial thread handle so we can release it only after the identity check.
            process, thread, pid, _ = _winapi.CreateProcess(
                str(path), cmd, None, None, True, 0x4, trace.env if trace else None,
                str(cwd), startup)  # CREATE_SUSPENDED
        finally:
            for handle in handles:
                os.set_handle_inheritable(handle, False)
        try:
            image = process_image(process)
            if image != path or evidence.file_digest(image) != digest:
                raise ValueError("OS process image differs from build output")
            proof = dict(pid=pid, path=str(image), sha256=digest, method="QueryFullProcessImageNameW")
            if children or task_compiler:
                trace.attach(process)
            started = now()
            if resume(thread) != 1:
                raise ValueError("Could not start verified process")
            if trace:
                trace.wait(process, pid, timeout, cmd)
            elif _winapi.WaitForSingleObject(process, timeout * 1000) != 0:
                raise subprocess.TimeoutExpired(cmd, timeout)
            status = _winapi.GetExitCodeProcess(process)
        finally:
            try:
                if _winapi.WaitForSingleObject(process, 0) == _winapi.WAIT_TIMEOUT:
                    _winapi.TerminateProcess(process, 1)
                    _winapi.WaitForSingleObject(process, 5000)
            finally:
                _winapi.CloseHandle(thread)
                _winapi.CloseHandle(process)
        stdout.seek(0)
        stderr.seek(0)
        result = dict(image=proof, started=started, finished=now(), exit=status,
                      stdout=stdout.read().decode("utf-8-sig"), stderr=stderr.read().decode("utf-8", "replace"))
        if trace:
            result.update(modules=modules, loaded=trace.observed, trace_id=trace.token)
        if children or task_compiler:
            result.update(child_builds=children, children=trace.results, process_count=trace.count)
            if trace.tasks:
                result["task_events"] = trace.tasks
            if trace.events:
                result["work_events"] = trace.events
        if task_compiler and trace.receiver:
            result["observation"] = trace.receiver.finish()
        if observer:
            after = observe(cwd, observer, observer_hash, "after", trace.token, timeout)
            result["observation"] = dict(source=observer, sha256=observer_hash, before=before, after=after)
        return result


def build_and_run(root, folder, inputs, build, timeout, run_id):
    if os.name != "nt":
        raise ValueError("Process image verification requires Windows")
    path = root / inputs["argv"][0]
    modules = {}
    products = {}
    children = {}
    if "trace" in inputs:
        compiled_coverage.collector()  # Check availability before publishing any products.
    recipes = evidence.module_recipes(inputs)
    executables = evidence.child_recipes(inputs)
    for dest in [path, *(root / n for n in [*recipes, *executables])]:
        if dest.parent.resolve(strict=True) != dest.parent or dest.resolve() != dest:
            raise ValueError("Expected a direct binary path under the workspace root")
    compiler = Path(build[0]).name.lower()
    if "modules" in inputs:
        source = evidence.probe_path(compiler)
        probe = folder / source.name
        with probe.open("xb") as f:
            f.write(source.read_bytes())
        if evidence.file_digest(probe) != inputs["probe_sha256"]:
            raise ValueError("Module probe changed")
        for name, module in recipes.items():
            products[root / name], modules[name] = compile_binary(
                folder, inputs, [build[0], *module["sources"]], timeout, dll=name)
        for name, child in executables.items():
            products[root / name], children[name] = compile_binary(
                folder, inputs, [build[0], *child["sources"]], timeout, child=name, owner=child)
    output, record = compile_binary(folder, inputs, build, timeout)
    products[path] = output
    if "modules" in inputs and compiler in evidence.MANAGED:
        inspected = dict(modules)
        if compiler == "dotnet.exe":
            for exe, item in [(inputs["argv"][0], record), *children.items()]:
                item["runtime_files"] = {}
                for name in evidence.sdk_files(exe):
                    products[root / name] = folder / name
                    file = dict(sha256=evidence.file_digest(folder / name))
                    item["runtime_files"][name] = file
                    if name.endswith(".dll"):
                        inspected[name] = file
        else:
            inspected.update(children)
        if inspected:
            inspect_assemblies(folder, probe, build[0], inspected, timeout, inputs.get("framework"))
    for name, expected in inputs["targets"].items():
        if (evidence.file_digest(evidence.document(root, name)) != expected
                or evidence.file_digest(evidence.document(folder, name)) != boundary_coverage.staged_digest(inputs, name)):
            raise ValueError(f"Source changed during build: {name}")
    builds = dict(build=record)
    if "modules" in inputs:
        builds["modules"] = modules
    if children or "tasks" in inputs:
        builds["child_builds"] = children
    if "trace" in inputs:
        for name, meta in compiled_coverage.products(inputs, builds):
            pdb = Path(name).with_suffix(".pdb")
            if root / pdb in products or (folder / pdb).resolve() != folder / pdb:
                raise ValueError("Use distinct symbol paths for coverage")
            products[root / pdb] = folder / pdb
    for dest, compiled in products.items():
        if dest.exists() and evidence.file_digest(dest) != evidence.file_digest(compiled):
            raise ValueError(f"Existing binary differs from fresh build: {dest.name}")
    for dest, compiled in products.items():
        if not dest.exists():
            with compiled.open("rb") as source, dest.open("xb") as stream:
                shutil.copyfileobj(source, stream)
    return dict(build=record, **compiled_coverage.run(root, inputs, builds, timeout, run_id))


def rerun(root, spec, inputs, previous, timeout):
    if os.name != "nt":
        raise ValueError("Process image verification requires Windows")
    if not isinstance(previous, dict) or previous.get("inputs") != inputs:
        raise ValueError("Missing or stale build inputs")
    evidence.check_binary(root, spec, previous)
    build = previous["build"]
    run_id = uuid.uuid4().hex
    if "trace" in inputs:
        evidence.coverage.verify(previous)
    return dict(id=run_id, inputs=inputs, build=build, reused_from=previous["id"],
                **compiled_coverage.run(root, inputs, previous, timeout, run_id))
