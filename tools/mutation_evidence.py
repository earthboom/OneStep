"""Plan isolated, single-edit mutation trials against a fixed, independent caller."""
import ast
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import tokenize
import uuid

import mutation_repair as repair
import requirement_cases
from code_risk import TOKEN, mask
from execution_coverage import changed_lines


LIMIT = 32
SWAP = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "==",
        "and": "or", "or": "and", "&&": "||", "||": "&&"}
LITERAL = {"True": "False", "False": "True", "true": "false", "false": "true", "0": "1"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True).encode())


def python_sites(source, changed):
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    tokens = {}
    for t in tokenize.generate_tokens(io.StringIO(source).readline):
        if t.string in SWAP and t.start[0] in changed:
            row, col = t.start
            tokens.setdefault(row, []).append((col, t.string))

    def col(row, byte):
        return len(lines[row-1].encode()[:byte].decode())

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and len(node.body) == 1:
            body = node.body[0]
            if body.lineno in changed and body.lineno == body.end_lineno:
                yield (body.lineno, col(body.lineno, body.col_offset),
                       col(body.lineno, body.end_col_offset), "handler", "pass")
        if isinstance(node, (ast.Compare, ast.BoolOp)):
            operands = [node.left, *node.comparators] if isinstance(node, ast.Compare) else node.values
            for a, b in zip(operands, operands[1:]):
                for row in range(a.end_lineno, b.lineno + 1):
                    for start, op in tokens.get(row, []):
                        if ((row, start) >= (a.end_lineno, col(a.end_lineno, a.end_col_offset))
                                and (row, start) < (b.lineno, col(b.lineno, b.col_offset))):
                            kind = "logic" if op in ("and", "or") else "comparison"
                            yield row, start, start + len(op), kind, SWAP[op]
        elif getattr(node, "lineno", None) in changed and node.lineno == node.end_lineno:
            row = node.lineno
            start = col(row, node.col_offset)
            end = col(row, node.end_col_offset)
            if isinstance(node, ast.Return) and node.value is not None:
                start = col(row, node.value.col_offset)
                text = lines[row-1][start:end]
                yield row, start, end, "return", LITERAL.get(text, "0")
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                yield row, start, end, "call", "pass"
            elif isinstance(node, ast.Raise):
                yield row, start, end, "raise", "pass"


def compiled_sites(source, changed):
    # Deliberately small lexical subset. Never rewrite strings, comments or directives.
    lines = TOKEN.sub(mask, source).splitlines()
    for row in sorted(changed):
        line = lines[row-1]
        if line.lstrip().startswith("#"):
            continue
        for m in re.finditer(r"&&|\|\||==|!=|<=|>=|(?<![<>-])[<>](?![<>=])", line):
            op = m.group()
            if op in ("<", ">") and not re.search(r"\b(?:if|while|return)\b|\?", line):
                continue
            yield row, m.start(), m.end(), "logic" if op in ("&&", "||") else "comparison", SWAP[op]
        for m in re.finditer(r"\breturn\s+(-?\d+|[A-Za-z_]\w*)\s*;", line):
            yield row, m.start(1), m.end(1), "return", LITERAL.get(m[1], "0")
        for m in re.finditer(r"\bthrow\b[^;{}]*;", line):
            yield row, m.start(), m.end(), "raise", ";"
        m = re.fullmatch(r"\s*((?!(?:if|for|while|switch|return|throw)\b)[\w.:]+\s*\([^;{}]*\);)\s*", line)
        if m:
            yield row, m.start(1), m.end(1), "call", ";"


def apply(raw, site):
    start, end = site["offset"], site["end"]
    return raw[:start] + site["replacement"].encode() + raw[end:]


def candidates(before, raw, suffix):
    source = raw.decode("utf-8-sig")
    changed = changed_lines(before, source)
    lines = source.splitlines(keepends=True)
    offsets, pos = [], 3 if raw.startswith(b"\xef\xbb\xbf") else 0
    for line in lines:
        offsets.append(pos)
        pos += len(line.encode())
    find = python_sites if suffix in (".py", ".pyw") else compiled_sites
    result, seen = [], set()
    for row, start, end, kind, replacement in find(source, changed):
        if len(result) >= LIMIT:
            raise ValueError("Too many mutations. Split the change or narrow the selected files")
        line = lines[row-1]
        site = dict(line=row, column=start+1, kind=kind, replacement=replacement,
                    offset=offsets[row-1]+len(line[:start].encode()),
                    end=offsets[row-1]+len(line[:end].encode()))
        mutated = apply(raw, site)
        if mutated != raw:
            site["sha256"] = digest(mutated)
            if site["sha256"] not in seen:
                seen.add(site["sha256"])
                result.append(site)
    return sorted(result, key=lambda m: (m["offset"], m["end"], m["kind"]))


def plan(spec):
    if "mutations" not in spec:
        return []
    names = spec["mutations"]
    if (not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names)
            or len(set(names)) != len(names) or "run" not in spec or "tasks" in spec or "children" in spec):
        raise ValueError("mutations needs distinct production files in a repeatable local run without tasks or children")
    if "build" in spec:
        from check_evidence import module_recipes
        if spec["build"][0] not in ("cl.exe", "csc.exe", "dotnet.exe"):
            raise ValueError("Mutation builds require MSVC or C#")
        allowed = set(spec["build"][1:])
        for module in module_recipes(spec).values():
            allowed.update(module["sources"])
    else:
        allowed = {n for n in spec["targets"] if Path(n).suffix in (".py", ".pyw")
                   and Path(n) != Path(spec["run"][0])}
    sites = []
    for name in names:
        entry = spec.get("_code", {}).get(name, {})
        if name not in allowed or not entry.get("mutants"):
            raise ValueError(f"No eligible Git changes for mutation in {name}. Select changed production sources")
        for site in entry["mutants"]:
            identity = fingerprint([name, entry["baseline"], entry["current"], site])
            sites.append(dict(site, file=name, id=identity))
    if len(sites) > LIMIT:
        raise ValueError("Split the selected files across checks for at most 32 mutations per check")
    return sites


def observation(spec, record, directory):
    """Only an expected-output mismatch or a caller assertion is a detected defect."""
    out = record["stdout"].strip()
    if record["exit"] != 0:
        if "build" not in spec and record["exit"] == 1:
            frames = re.findall(r'^  File "([^"]+)", line (\d+)', record["stderr"], re.M)
            if frames and Path(frames[-1][0]) == directory / spec["run"][0]:
                caller = ast.parse((directory / spec["run"][0]).read_bytes())
                number = int(frames[-1][1])
                if (any(isinstance(n, ast.Assert) and n.lineno == number for n in ast.walk(caller))
                        and re.search(r"^AssertionError(?::.*)?\s*\Z", record["stderr"], re.M)):
                    record["assertion_line"] = number
                    return "assertion"
        return "runtime_error"
    if not out:
        return "empty_output"
    if "control" in spec:
        from check_evidence import unique
        values = json.loads(out, object_pairs_hook=unique)
        if not isinstance(values, dict) or set(values) != {"primary", "control"}:
            return "invalid_output"
        if values["control"] != spec["control"]["expected"]:
            return "mismatch"
        out = values["primary"]
    return "match" if out == spec["expected"] else "mismatch"


def trial(root, spec, inputs, site, build, timeout, runner, caller=None, count=0):
    import check_evidence as evidence
    sample = dict(id=uuid.uuid4().hex, mutant=site["id"] if site else None)
    try:
        with tempfile.TemporaryDirectory(prefix="mutation ") as tmp:
            directory = Path(tmp).resolve()
            runner.stage(root, directory, inputs)
            # Compare like with like, without counting changes to coverage or the probes as kills.
            local = dict(inputs, targets=dict(inputs["targets"]), workspace=fingerprint(str(directory)))
            local.pop("trace", None)
            if caller is not None:
                name = spec["strengthen"]["caller"]
                (directory / name).write_bytes(caller)
                local["targets"][name] = digest(caller)
            if site:
                path = directory / site["file"]
                mutated = apply(path.read_bytes(), site)
                if digest(mutated) != site["sha256"]:
                    raise ValueError("Mutation digest changed")
                path.write_bytes(mutated)
                local["targets"][site["file"]] = site["sha256"]
                if not build:
                    compile(mutated, str(path), "exec", dont_inherit=True)
            sample["targets"] = fingerprint(local["targets"])
            if build:
                record = runner.run_check(directory, local, spec["run"], timeout, build)
                evidence.check_binary(directory, spec, record)
                if evidence.needs_modules(spec):
                    evidence.check_module_calls(directory, spec, record)
                sample.update(image=record["image"]["sha256"], tool=record["build"]["compiler_sha256"])
            else:
                run_id = uuid.uuid4().hex
                record = runner.run_python(directory, spec["run"], timeout, local, run_id)
                record["id"] = run_id
                sample["tool"] = record["interpreter_sha256"]
            for name, expected in local["targets"].items():
                if evidence.file_digest(evidence.document(directory, name)) != expected:
                    raise ValueError("Replay changed a test input")
            sample.update(exit=record["exit"], run=record["id"], output=digest(record["stdout"].encode()),
                          evidence=fingerprint(record))
            sample["result"] = repair.probe(sample, record, count) if count else observation(spec, record, directory)
            if "assertion_line" in record:
                sample["assertion_line"] = record["assertion_line"]
    except subprocess.TimeoutExpired:
        sample["result"] = "timeout"
    except SyntaxError:
        sample["result"] = "invalid"
    except (ValueError, OSError, RuntimeError) as exc:
        sample["result"] = "invalid" if str(exc).startswith("Build failed") else "error"
    return sample


def seal(record, report):
    return fingerprint([{k: v for k, v in record.items() if k != "mutation_testing"},
                        {k: v for k, v in report.items() if k != "binding"}])


def collect(root, spec, record, build, timeout, runner):
    def run(site=None, caller=None, count=0):
        return trial(root, spec, record["inputs"], site, build, timeout, runner, caller, count)

    initial = run()
    if initial["result"] != "match":
        raise ValueError("Unmodified mutation baseline failed in isolation")
    rows, survivors = [], []
    for site in plan(spec):
        first = run(site)
        rows.append([first, run(site)] if first["result"] in ("assertion", "mismatch") else [first])
        if first["result"] == "match":
            survivors.append(site)
    data = dict(before=initial, trials=rows)
    if "strengthen" in spec and (survivors or "decision" in spec["strengthen"]):
        data["repair"] = repair.collect(spec, survivors, run, digest)
    final = run()
    if final["result"] != "match" or final["output"] != initial["output"]:
        raise ValueError("Unstable mutation baseline after replay")
    data["after"] = final
    data["binding"] = seal(record, data)
    record["mutation_testing"] = data
    return verify(spec, record)


def verify(spec, record):
    data = record.get("mutation_testing")
    if "mutations" not in spec:
        if data is not None:
            raise ValueError("Unexpected mutation evidence")
        return []
    sites = plan(spec)
    if (not isinstance(data, dict) or data.get("binding") != seal(record, data)
            or not isinstance(data.get("trials"), list) or len(data["trials"]) != len(sites)):
        raise ValueError("Missing or stale mutation evidence")
    seen = {record["id"]}
    tool = record.get("build", {}).get("compiler_sha256") if "build" in spec else record.get("interpreter_sha256")
    if not isinstance(tool, str) or not re.fullmatch("[0-9a-f]{64}", tool):
        raise ValueError("Missing mutation tool identity")

    def validate(sample, site=None, caller_hash=None):
        if (not isinstance(sample, dict) or not isinstance(sample.get("id"), str) or not sample["id"]
                or sample["id"] in seen or sample.get("mutant") != (site["id"] if site else None)):
            raise ValueError("Missing, repeated or mismatched mutation trial")
        seen.add(sample["id"])
        result = sample.get("result")
        if (site or caller_hash) and result in ("timeout", "invalid", "error", "runtime_error", "empty_output", "invalid_output"):
            return result
        targets = dict(record["inputs"]["targets"])
        if caller_hash:
            targets[spec["strengthen"]["caller"]] = caller_hash
        if site:
            targets[site["file"]] = site["sha256"]
        if (result not in ("match", "mismatch", "assertion") or sample.get("tool") != tool
                or sample.get("targets") != fingerprint(targets)
                or not isinstance(sample.get("run"), str) or sample["run"] in seen
                or sample.get("exit") != int(result == "assertion" or bool(caller_hash and result == "mismatch"))
                or not all(re.fullmatch("[0-9a-f]{64}", str(sample.get(k))) for k in
                           (["output", "evidence", "image"] if "build" in spec else ["output", "evidence"]))
                or result == "assertion" and ("build" in spec or type(sample.get("assertion_line")) is not int)
                or not site and not caller_hash and result != "match"):
            raise ValueError("Inconsistent mutation replay evidence")
        seen.add(sample["run"])
        return result

    validate(data.get("before"))
    validate(data.get("after"))
    if data["before"]["output"] != data["after"]["output"]:
        raise ValueError("Unstable mutation controls")
    outcomes = []
    for site, runs in zip(sites, data["trials"]):
        if not isinstance(runs, list) or not runs:
            raise ValueError("Missing mutation attempt")
        first = validate(runs[0], site)
        repeat = first in ("mismatch", "assertion")
        if len(runs) != (2 if repeat else 1):
            raise ValueError("Unexpected mutation attempt count")
        status = "survived" if first == "match" else "inconclusive"
        reason = first
        if repeat:
            second = validate(runs[1], site)
            if (first == second and runs[0]["output"] == runs[1]["output"]
                    and runs[0].get("assertion_line") == runs[1].get("assertion_line")
                    and (first != "mismatch" or runs[0]["output"] != data["before"]["output"])):
                status = "killed"
            else:
                reason = "unstable"
        outcomes.append(dict(site, status=status, reason=reason))
    repair.verify(spec, outcomes, data, validate, digest)
    return outcomes


def report(specs, order, results=None, issues=None, strict=False):
    """Pool complementary callers only for identical baseline, current file and edit."""
    groups, blocked, generation = {}, {}, {}
    for key in order:
        spec = specs[key]
        if "mutations" not in spec:
            if strict and "run" in spec:
                blocked[key] = "Missing mutation plan for executable check"
            continue
        sites = plan(spec)
        evaluated = results is not None and key not in issues and results[key]["status"] == "PASS"
        if evaluated:
            sites = verify(spec, results[key]["execution"])
        if "decision" in spec.get("strengthen", {}):
            details = generation[key] = requirement_cases.plan(spec["strengthen"])
            if "_source_review" in spec:
                details["source_review"] = spec["_source_review"]
            if results is not None:
                details.pop("missing")
                details.pop("axes")
                details["controls"] = "unverified"
                if evaluated:
                    receipt = results[key]["execution"]["mutation_testing"]["repair"]
                    passed = all(receipt[k]["result"] == "match" for k in ("before", "after"))
                    details["controls"] = "passed" if passed else "failed"
        for site in sites:
            item = groups.setdefault(site["id"], dict(
                {k: site[k] for k in ("file", "line", "column", "kind", "replacement", "id")}, checks={}))
            check = item["checks"][key] = dict(status=site.get("status", "pending"), reason=site.get("reason"))
            if "original" in site:
                check.update(original=site["original"], witnesses=site["witnesses"],
                             source=spec["strengthen"]["source"])
    counts = dict(killed=0, survived=0, inconclusive=0)
    for item in groups.values():
        if results is None:
            continue
        statuses = {r["status"] for r in item["checks"].values()}
        status = ("inconclusive" if statuses & {"inconclusive", "pending"} else
                  "killed" if "killed" in statuses else "survived")
        item["status"] = status
        counts[status] += 1
        if status != "killed":
            for key in item["checks"]:
                blocked.setdefault(key, f"Mutation {status} at {item['file']}:{item['line']} ({item['kind']})")
    measured = counts["killed"] + counts["survived"]
    state = ("incomplete" if blocked else "not-requested" if not groups else
             "planned" if results is None else "passed")
    return dict(status=state, total=len(groups), **counts,
                score=round(100*counts["killed"]/measured, 1) if measured else None,
                mutants=list(groups.values()), **({"case_generation": generation} if generation else {})), blocked
