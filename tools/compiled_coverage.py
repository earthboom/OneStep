"""Collect Windows native and CLR coverage around one verified process tree."""
from bisect import bisect_left, bisect_right
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

COMPILERS = {"cl.exe", "csc.exe", "dotnet.exe"}
SUFFIXES = {".cpp", ".cc", ".cxx", ".cs", ".h", ".hpp", ".hxx"}
SETTINGS = """<Configuration><CodeCoverage>
<EnableStaticNativeInstrumentation>False</EnableStaticNativeInstrumentation>
<EnableDynamicNativeInstrumentation>True</EnableDynamicNativeInstrumentation>
<CollectFromChildProcesses>True</CollectFromChildProcesses>
</CodeCoverage></Configuration>"""


def collector():
    name = "Microsoft.CodeCoverage.Console.exe"
    override = os.environ.get("ONESTEP_COVERAGE_CONSOLE")
    if override:
        path = Path(override)
        if path.is_absolute() and path.name.lower() == name.lower() and path.is_file():
            return path.resolve(strict=True)
        raise ValueError("Set ONESTEP_COVERAGE_CONSOLE to the absolute path of " + name)
    base = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Microsoft Visual Studio"
    matches = sorted(base.glob("*/*/Common7/IDE/Extensions/Microsoft/CodeCoverage.Console/" + name))
    if not matches:
        raise ValueError("Compiled coverage needs Visual Studio or ONESTEP_COVERAGE_CONSOLE")
    return matches[-1].resolve(strict=True)


def owners(spec):
    """Keep identical source compiled into different images separate."""
    from check_evidence import child_recipes, module_recipes, sdk_files
    build = spec.get("build")
    if not build or build[0] not in COMPILERS:
        return {}
    images = {spec["run"][0]: build[1:]}
    for group in (module_recipes(spec), child_recipes(spec)):
        images.update({key: value["sources"] for key, value in group.items()})
    result = {}
    for name, entry in spec.get("_code", {}).items():
        if not entry.get("compiled_lines"):
            continue
        for image, sources in images.items():
            if name in sources or (build[0] == "cl.exe" and Path(name).suffix.lower() in {".h", ".hpp", ".hxx"}):
                module = sdk_files(image)[0] if build[0] == "dotnet.exe" and image.lower().endswith(".exe") else image
                points = {"lines": entry["compiled_lines"]}
                if "conditions" in entry:
                    points["conditions"] = entry["conditions"]
                result.setdefault(name, {})[module] = points
    return result


def symbols(output, compiler, folder, inputs, record):
    """Pin CodeView GUID + age, source paths and the exact compiler symbol file."""
    from check_evidence import file_digest
    image = output.with_suffix(".dll") if compiler == "dotnet.exe" else output
    data = image.read_bytes()
    ids = [data[m.end():m.end()+20].hex() for m in re.finditer(b"RSDS", data)
           if b".pdb" in data[m.end()+20:m.end()+4096].split(b"\x00", 1)[0].lower()]
    if len(ids) != 1:
        raise ValueError(f"Expected one CodeView identity for {image.name}")
    identifier = ids[0]
    mapping = record.pop("sdk_sources", None)
    if mapping is not None:
        # Portable PDBs use the 20-byte #Pdb stream ID (GUID + stamp, not age).
        pdb = image.with_suffix(".pdb").read_bytes()
        header = pdb.find(b"#Pdb\x00", 0, 512)
        if not pdb.startswith(b"BSJB") or header < 8:
            raise ValueError("Missing portable PDB stream")
        offset = struct.unpack_from("<I", pdb, header - 8)[0]
        identifier = pdb[offset:offset+20].hex()
        if len(identifier) != 40 or not identifier.startswith(ids[0][:32]):
            raise ValueError("Portable PDB mismatch")
    else:
        mapping = {name: str(folder / name) for name in inputs["trace"]["files"]}
    record["symbols"] = dict(identifier=identifier, sha256=file_digest(image.with_suffix(".pdb")),
                             sources=mapping)


def products(inputs, record):
    from check_evidence import sdk_files
    for name, build in [(inputs["argv"][0], record["build"]), *record.get("modules", {}).items(),
                        *record.get("child_builds", {}).items()]:
        if build["recipe"][0] == "dotnet.exe" and name.lower().endswith(".exe"):
            name = sdk_files(name)[0]
        yield name, build["symbols"]


def observations(report, files, identities):
    """Count only fully covered ranges from the matching module and source."""
    from xml.etree import ElementTree
    try:
        root = ElementTree.fromstring(report)
    except ElementTree.ParseError as exc:
        raise ValueError("Invalid coverage report") from exc
    hits, mapped = {}, {}
    for name, item in files.items():
        hits[name], mapped[name] = [], []
        for image, points in item["points"].items():
            meta = identities[image]
            modules = [m for m in root.findall("./modules/module")
                       if m.get("id", "").lower() == meta["identifier"]
                       and Path(m.get("name", "")).name.lower() == Path(image).name.lower()]
            if len(modules) != 1:
                raise ValueError(f"Missing or ambiguous coverage for {image}")
            module = modules[0]
            sources = [s for s in module.findall("./source_files/source_file")
                       if Path(s.get("path", "")) == Path(meta["sources"][name])]
            if len(sources) > 1:
                raise ValueError(f"Ambiguous source mapping for {name}")
            if not sources:
                continue
            source = sources[0]
            if (source.get("checksum_type", "").upper() == "SHA256"
                    and source.get("checksum", "").lower() != item.get("compiled_sha256", item["sha256"])):
                raise ValueError(f"Coverage checksum mismatch for {name}")
            lines = {}
            markers = {int(line): events for test in points.get("conditions", {}).values()
                       for line, events in test["markers"].items()}
            required = sorted([*points["lines"], *markers])
            for span in module.findall("./functions/function/ranges/range"):
                if span.get("source_id") != source.get("id"):
                    continue
                start, end = int(span.get("start_line", "0")), int(span.get("end_line", "0"))
                for line in required[bisect_left(required, start):bisect_right(required, end)]:
                    lines[line] = lines.get(line, True) and span.get("covered") == "yes"
            for line, hit in sorted(lines.items()):
                for label in markers.get(line, [f"line:{line}"]):
                    point = [image, label]
                    if point not in mapped[name]:
                        mapped[name].append(point)
                    if hit and point not in hits[name]:
                        hits[name].append(point)
    return hits, mapped


def seal(inputs, run_id, record, trace):
    from check_evidence import fingerprint
    return fingerprint([inputs, run_id, record.get("image"), record.get("build"),
                        record.get("modules"), record.get("child_builds"),
                        {k: v for k, v in trace.items() if k != "binding"}])


def verify(inputs, run_id, record, trace):
    if (not isinstance(trace, dict) or trace.get("binding") != seal(inputs, run_id, record, trace)
            or not isinstance(trace.get("mapped"), dict)
            or trace["mapped"].keys() != inputs["trace"]["files"].keys()
            or any(not isinstance(trace.get(k), str) or not re.fullmatch("[0-9a-f]{64}", trace[k])
                   for k in ("collector", "report"))):
        raise ValueError("Missing or mismatched compiled coverage")


def verify_symbols(root, record):
    from check_evidence import document, file_digest
    try:
        for image, meta in products(record["inputs"], record):
            path = str(Path(image).with_suffix(".pdb"))
            if file_digest(document(root, path)) != meta["sha256"]:
                raise ValueError(f"Stale debug symbols for {image}")
    except (TypeError, KeyError, IndexError) as exc:
        raise ValueError("Invalid coverage symbol manifest") from exc


def run(root, inputs, record, timeout, run_id):
    """Run the normal image verifier inside the collector, never replay the program."""
    from binary_evidence import launch, locked_image
    from check_evidence import file_digest, per_instance, unique
    compiler = record["build"]["recipe"][0]
    args = [str(root / inputs["argv"][0]), record["build"]["sha256"], inputs["argv"][1:], str(root),
            timeout, record.get("modules"), record["build"].get("runtime_files"),
            record.get("child_builds"), per_instance(inputs), compiler if "tasks" in inputs else None, inputs]
    if "trace" not in inputs:
        args[0], args[3] = Path(args[0]), root
        return launch(*args)
    tool = collector()
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as locks:
        folder = Path(tmp).resolve()
        identities = dict(products(inputs, record))
        for name, meta in identities.items():
            locks.enter_context(locked_image((root / name).with_suffix(".pdb"), meta["sha256"]))
        digest = file_digest(tool)
        config, request = folder / "settings.xml", folder / "request.json"
        output, report = folder / "result.json", folder / "report.xml"
        config.write_text(SETTINGS, encoding="utf8")
        request.write_text(json.dumps(args), encoding="utf8")
        proc = subprocess.run([tool, "collect", "-s", config, "-f", "xml", "-o", report,
                               "--", sys.executable, "-I", "-B", Path(__file__).resolve(), request, output],
                              cwd=folder, capture_output=True, timeout=timeout*3+30, stdin=subprocess.DEVNULL,
                              env=dict(os.environ, DOTNET_COVERAGE_TELEMETRY_OPTOUT="1"))
        if proc.returncode or not output.is_file() or not report.is_file() or digest != file_digest(tool):
            raise ValueError("Coverage collection failed: " + (proc.stdout + proc.stderr)[-900:].decode("utf8", "replace"))
        result = json.loads(output.read_bytes(), object_pairs_hook=unique)
        raw = report.read_bytes()
        hits, mapped = observations(raw, inputs["trace"]["files"], identities)
        trace = dict(run_id=run_id, collector=digest, report=hashlib.sha256(raw).hexdigest(),
                     hits=hits, mapped=mapped)
        trace["binding"] = seal(inputs, run_id, {**record, **result}, trace)
        return dict(result, trace=trace)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from binary_evidence import launch
    arguments = json.loads(Path(sys.argv[1]).read_bytes())
    for index in (0, 3):
        arguments[index] = Path(arguments[index])
    result = launch(*arguments)
    with Path(sys.argv[2]).open("x", encoding="utf8") as stream:
        json.dump(result, stream)
