"""Promote current, reviewed discovery edges only after live differential replays."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import check_evidence as evidence
from execution_trace import seal
import mutation_evidence as mutation
import run_evidence as runner
from requirement_readiness import digest


PROBE = Path(__file__).with_name("dependency_probe.py")


class Replay:
    stage = staticmethod(runner.stage)
    run_check = staticmethod(runner.run_check)

    def __init__(self, chain):
        self.chain = chain
        self.hits = None

    def run_python(self, folder, command, timeout, inputs, run_id):
        request = dict(files=inputs["targets"], chain=self.chain, id=run_id)
        with tempfile.TemporaryDirectory() as tmp:
            config, receipt = Path(tmp)/"request.json", Path(tmp)/"receipt.json"
            config.write_text(json.dumps(request), encoding="utf8")
            proc = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", PROBE, config, receipt,
                                   folder/command[0], *command[1:]], cwd=folder, timeout=timeout,
                                  stdin=subprocess.DEVNULL, capture_output=True)
            data = evidence.read(receipt)
            hits = data.get("hits")
            if (data.get("run") != run_id or not isinstance(hits, dict) or set(hits) != {"matched", "outside"}
                    or data.get("seal") != seal(request, hits)):
                raise ValueError("Invalid call chain receipt")
            self.hits = hits
        return dict(exit=proc.returncode, stdout=proc.stdout.decode("utf-8-sig"),
                    stderr=proc.stderr.decode("utf-8", "replace"), trace=data,
                    interpreter_sha256=evidence.file_digest(Path(sys.executable)))


def prepare(item, specs, compiler):
    spec = specs[item["check"]]
    if item["cycle"]:
        raise ValueError("Resolve candidate cycles before execution")
    if any(k in spec for k in ("tasks", "modules", "children", "control", "when")):
        raise ValueError("Use a standalone, unconditional test with one exact result")
    run = spec.get("run")
    if (not isinstance(run, list) or not run or not all(evidence.text(v) for v in run)
            or not evidence.text(spec.get("expected")) or spec.get("mode", "exact") != "exact"):
        raise ValueError("The consumer needs a reviewed run and exact expected stdout")
    edges = item["evidence"]
    chain = [edges[0]["uses"], *[edge["path"] for edge in edges]]
    local = dict(run=run, expected=spec["expected"], targets=chain)
    build = None
    if all(e["reason"] == "python_import" for e in edges):
        if "build" in spec or run[0] != chain[-1]:
            raise ValueError("Run the Python consumer script directly")
    elif len(edges) == 1 and edges[0]["reason"] in ("include", "csharp_type"):
        local["build"] = spec.get("build")
        evidence.validate_build(local)
        tool, *sources = local["build"]
        required = {"include": "cl.exe", "csharp_type": "csc.exe"}[edges[0]["reason"]]
        expected = chain if required == "csc.exe" else [chain[-1]]
        if (not compiler or not compiler.is_absolute() or not compiler.is_file()
                or compiler.resolve().name.lower() != required or required != tool
                or set(sources) != set(expected)):
            raise ValueError("Use --compiler with the matching absolute MSVC or Framework C# compiler path")
        build = [str(compiler.resolve()), *sources]
    else:
        raise ValueError("This reference has no supported execution probe")
    return local, chain, build


def confirm(root, item, spec, chain, build):
    raw = evidence.document(root, chain[0]).read_bytes()
    if mutation.digest(raw) != item["sha256"][chain[0]]:
        raise ValueError("Provider changed before confirmation")
    sites = mutation.candidates("", raw, Path(chain[0]).suffix.lower())
    sites = [dict(s, file=chain[0], id=digest(s)) for s in sites if s["kind"] in ("comparison", "logic", "return")]
    inputs = dict(targets=item["sha256"], argv=spec["run"], check=item["check"], definition=item["id"])
    rows = []
    report = dict(candidate=item["id"], check=item["check"], depends_on=item["depends_on"],
                  command=spec["run"], expected=spec["expected"], build=spec.get("build"),
                  chain=chain, files=item["sha256"], trials=rows, status="pending", reason="no_detected_change")

    def trial(site=None):
        probe = Replay(chain)
        row = mutation.trial(root, spec, inputs, site, build, 10, probe)
        if probe.hits is not None:
            row["hits"] = probe.hits
        rows.append(row)
        return row

    def reached(row, site):
        if build:
            return bool(row.get("image"))
        hits = row.get("hits", {})
        return site["line"] in hits.get("matched", []) and site["line"] not in hits.get("outside", [])

    def stable(a, b):
        return (a.get("run") and a["run"] != b.get("run") and
                all(a.get(k) == b.get(k) for k in ("result", "exit", "output", "tool", "assertion_line", "hits")))

    if not sites:
        return dict(report, reason="no_supported_mutation")
    initial = trial()
    if initial["result"] != "match":
        return dict(report, reason="baseline_failed")
    eligible = [s for s in sites if reached(initial, s)]
    if not eligible:
        return dict(report, reason="missing_or_mixed_call_path")
    report["mutations"] = {s["id"]: s for s in eligible}
    for site in eligible:
        changed = trial(site)
        if changed["result"] == "match":
            continue
        if changed["result"] not in ("assertion", "mismatch") or not reached(changed, site):
            return dict(report, reason="invalid_mutation_run")
        repeat = trial(site)
        if not stable(changed, repeat) or not reached(repeat, site):
            return dict(report, reason="unstable_mutation")
        restored = trial()
        if (not stable(initial, restored) or changed["tool"] != initial["tool"]
                or len({r.get("run") for r in rows}) != len(rows)):
            return dict(report, reason="unstable_control")
        binding = digest([item["id"], spec, site, initial["tool"], evidence.file_digest(PROBE),
                          evidence.file_digest(Path(__file__)), evidence.file_digest(Path(mutation.__file__))])
        return dict(report, status="confirmed", reason=changed["result"], site=site,
                    binding=binding, receipt=digest([binding, rows]))
    return report


def covered(hint, edge):
    """Only discharge the corresponding prefix/suffix file hints of a witnessed route."""
    path, route = hint.get("evidence", []), edge["evidence"]
    if not path or len(path) >= len(route):
        return False
    if hint["kind"] == "consumer" and hint["check"] == edge["depends_on"]:
        return path == route[:len(path)]
    if hint["kind"] == "input" and hint["check"] == edge["check"]:
        return path[::-1] == route[-len(path):]
    return False


def promote(root, specs, nodes, discovery, requested, compiler, blocked):
    if len(requested) > 8 or len(set(requested)) != len(requested):
        raise ValueError("Select 1 to 8 distinct reviewed candidate IDs")
    pending = discovery["candidates"]
    choices = {h["id"]: h for h in pending if h["kind"] == "dependency"}
    if set(requested) - choices.keys():
        raise ValueError("Unknown, stale or non-dependency candidate ID. Discover again")
    if not discovery["complete"] or discovery["stale_dismissals"]:
        raise ValueError("Resolve discovery gaps and stale dismissals before confirmation")
    plans = []
    for token in requested:
        edge = choices[token]
        participants = {edge["check"], edge["depends_on"]}
        for key in reversed(nodes):
            if key in participants:
                participants.update(nodes[key]["depends_on"])
        if any("run" in specs[k] or "proof" in specs[k] for k in participants - {edge["check"], edge["depends_on"]}):
            raise ValueError("Use a standalone test without unverified executable prerequisites")
        if participants & blocked.keys() or any(h["kind"] == "requirement" and h["check"] in participants for h in pending):
            raise ValueError("Resolve the affected requirements before confirmation")
        plans.append((edge, *prepare(edge, specs, compiler)))
    reports = [confirm(root, *plan) for plan in plans]
    for report, (edge, *_) in zip(reports, plans):
        if report["status"] != "confirmed":
            continue
        child = nodes[edge["check"]]
        parent = edge["depends_on"]
        child["depends_on"] = sorted(set(child["depends_on"]) | {parent})
        child.setdefault("verified_dependencies", {})[edge["id"]] = report["binding"]
        pending[:] = [h for h in pending if h is not edge and not covered(h, edge)]
    discovery["confirmations"] = reports
    discovery["clear"] = not pending
