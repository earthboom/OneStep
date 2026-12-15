"""Generate a standalone regression caller from reviewed ranges or typed cases."""
import json
from pathlib import Path
import re

import requirement_cases
from requirement_cases import valid_value, validate_cases


def validate(spec):
    if "strengthen" not in spec:
        return
    rule = spec["strengthen"]
    common = {"caller", "function", "source"}
    if (not spec.get("mutations") or "modules" in spec or spec.get("children")
            or not isinstance(rule, dict)
            or set(rule) not in (common | {"ranges"}, common | {"parameters", "returns", "cases"},
                                 common | {"parameters", "returns", "decision"},
                                 common | {"parameters", "returns", "decision", "cases"})
            or not all(isinstance(rule[k], str) and rule[k].strip() for k in ("source", "caller", "function"))):
        raise ValueError("strengthen needs mutations, a separate caller, function, source and ranges or typed cases")
    caller, fn = rule["caller"], rule["function"]
    ext = Path(caller).suffix
    compiler = spec.get("build", [None])[0]
    expected = {None: ".py", "cl.exe": ".cpp", "dotnet.exe": ".cs", "csc.exe": ".cs"}
    identifier = r"[A-Za-z_][A-Za-z_0-9]*"
    pattern = identifier if compiler == "cl.exe" else identifier + r"\." + identifier
    if (ext != expected[compiler] or caller not in spec["targets"]
            or any(Path(n) == Path(caller) for n in spec["mutations"])
            or not re.fullmatch(pattern, fn)
            or (compiler and caller not in spec["build"][1:])
            or (not compiler and (caller != spec["run"][0] or
                (Path(caller).parent / (fn.split(".")[0] + ".py")).as_posix() not in spec["mutations"]))):
        raise ValueError("Unsupported strengthen caller or function")
    if "decision" in rule:
        requirement_cases.plan(rule)
        return
    if "cases" in rule:
        return validate_cases(rule)
    ranges = rule["ranges"]
    if not isinstance(ranges, list) or not 1 <= len(ranges) <= 8:
        raise ValueError("strengthen requires 1 to 8 inclusive integer ranges")
    previous = -(2**31) - 1
    for row in ranges:
        if (not isinstance(row, list) or len(row) != 3
                or not all(type(v) is int and -(2**31) <= v < 2**31 for v in row)
                or not previous < row[0] <= row[1]):
            raise ValueError("Use ordered disjoint [low, high, expected] signed integer triples")
        previous = row[1]


def range_cases(spec, survivors):
    rule = spec["strengthen"]
    # Only sample points with explicit expectations, even for a known threshold.
    candidates = {0}
    for site in survivors:
        entry = spec["_code"][site["file"]]
        for scope in [entry, *entry.get("points", {}).values()]:
            for key, condition in scope.get("conditions", {}).items():
                if str(key).split(":")[0] == str(site["line"]) and "limit" in condition:
                    candidates.update(condition["limit"] + d for d in (-1, 0, 1))
    cases = []
    for low, high, expected in rule["ranges"]:
        points = candidates | {low, low+1, (low+high)//2, high-1, high}
        cases.extend([n, expected] for n in sorted(points) if low <= n <= high)
    return cases


def cpp_type(kind):
    if kind.endswith("[]"):
        return f"std::vector<{cpp_type(kind[:-2])}>"
    return "std::string" if kind == "string" else kind


def literal(kind, value, cpp):
    """Only fixed type tokens and encoded data may enter the generated source."""
    if kind.endswith("[]"):
        prefix = cpp_type(kind) if cpp else "new " + kind
        return prefix + "{" + ", ".join(literal(kind[:-2], v, cpp) for v in value) + "}"
    if kind == "string":
        if cpp:
            raw = value.encode("utf8")
            text = "".join(f"\\x{v:02x}" for v in raw)
            return f'std::string("{text}", {len(raw)})'
        raw = value.encode("utf-16-be").hex()
        return '"' + "".join("\\u" + raw[i:i+4] for i in range(0, len(raw), 4)) + '"'
    if kind == "int" and value == -(2**31):
        return "(-2147483647 - 1)"
    return json.dumps(value, allow_nan=False)


def python_caller(fn, cases):
    module, method = fn.split(".")
    lines = [f"import {module} as subject", "", "cases = ["]
    lines.extend(f"    ({ascii(args)}, {ascii(expected)})," for args, expected in cases)
    lines.extend([
        "]", "", "def matches(value, expected):",
        "    if type(value) is not type(expected):",
        "        return False",
        "    if isinstance(expected, list):",
        "        return len(value) == len(expected) and all(matches(x, y) for x, y in zip(value, expected))",
        "    return value == expected", "",
        f'bits = "".join("1" if matches(subject.{method}(*args), y) else "0" for args, y in cases)',
        'print("M:" + bits, end="")', 'raise SystemExit(int("0" in bits))'])
    return lines


def compiled_caller(fn, parameters, result, cases, cpp):
    if cpp:
        types = ", ".join(map(cpp_type, parameters))
        lines = ["#include <cstdio>", "#include <string>", "#include <vector>",
                 f"{cpp_type(result)} {fn}({types});", "int main() {", "    std::string bits;"]
    else:
        types = ", ".join([*parameters, result])
        lines = ["class Regression {", "    static int Main() {",
                 f"        System.Func<{types}> invoke = global::{fn};", '        string bits = "";']
    for args, expected in cases:
        values = ", ".join(literal(t, x, cpp) for t, x in zip(parameters, args))
        target = literal(result, expected, cpp)
        if cpp:
            lines.append(f"    bits += (::{fn}({values}) == {target} ? '1' : '0');")
        else:
            call = f"invoke({values})"
            if result.endswith("[]"):
                check = f"System.Linq.Enumerable.SequenceEqual({call}, {target})"
            else:
                check = f"{call} == {target}"
            lines.append(f'        bits += ({check} ? "1" : "0");')
    if cpp:
        lines.extend(['    std::printf("M:%s", bits.c_str());',
                      "    return bits.find('0') != std::string::npos;", "}"])
    else:
        lines.extend(['        System.Console.Write("M:" + bits);',
                      "        return bits.IndexOf('0') >= 0 ? 1 : 0;", "    }", "}"])
    return lines


def generate(spec, survivors):
    rule = spec["strengthen"]
    if "ranges" in rule:
        # Keep scalar inputs in legacy evidence and witnesses.
        cases = range_cases(spec, survivors)
        calls = [([x], y) for x, y in cases]
        parameters, result = ["int"], "int"
    else:
        cases = rule.get("cases", [])
        if "decision" in rule:
            cases = cases + requirement_cases.plan(rule)["missing"]
        calls = cases
        parameters, result = rule["parameters"], rule["returns"]
    ext = Path(rule["caller"]).suffix
    if ext == ".py":
        lines = python_caller(rule["function"], calls)
    else:
        lines = compiled_caller(rule["function"], parameters, result, calls, ext == ".cpp")
    return cases, ("\n".join(lines) + "\n").encode()


def probe(sample, record, count):
    out = record["stdout"]
    if not re.fullmatch(r"M:[01]{%d}" % count, out) or record["exit"] != int("0" in out):
        return "invalid_output"
    sample["bits"] = out[2:]
    return "match" if record["exit"] == 0 else "mismatch"


def collect(spec, survivors, run, digest):
    cases, source = generate(spec, survivors)

    def replay(site=None):
        return run(site, source, len(cases))

    before = replay()
    rows = [[replay(site), replay(site)] for site in survivors] if before["result"] == "match" else []
    return dict(cases=cases, sha256=digest(source), before=before, trials=rows, after=replay())


def verify(spec, outcomes, data, validate_sample, digest):
    survivors = [s for s in outcomes if s["status"] == "survived"]
    if "strengthen" not in spec or not survivors and "decision" not in spec["strengthen"]:
        if "repair" in data:
            raise ValueError("Unexpected regression trials")
        return
    repair = data.get("repair")
    cases, source = generate(spec, survivors)
    if (not isinstance(repair, dict) or repair.get("sha256") != digest(source)
            or json.dumps(repair.get("cases"), allow_nan=False) != json.dumps(cases)
            or not isinstance(repair.get("trials"), list)):
        raise ValueError("Missing or changed regression caller")

    def check(sample, site=None):
        result = validate_sample(sample, site, repair["sha256"])
        if result in ("match", "mismatch", "assertion"):
            bits = sample.get("bits")
            if (not isinstance(bits, str) or not re.fullmatch(r"[01]{%d}" % len(cases), bits)
                    or digest(("M:" + bits).encode()) != sample["output"]
                    or result != ("mismatch" if "0" in bits else "match")):
                raise ValueError("Inconsistent generated test results")
        return result

    before, after = check(repair.get("before")), check(repair.get("after"))
    rows = repair["trials"]
    if len(rows) != (len(survivors) if before == "match" else 0):
        raise ValueError("Incomplete regression trials")
    if not survivors and (before != "match" or after != "match"):
        for site in outcomes:
            site.update(status="inconclusive", reason="regression_control_failed")
    for index, site in enumerate(survivors):
        site.update(original="survived", witnesses=[], status="inconclusive", reason="regression_control_failed")
        if before != "match":
            continue
        pair = rows[index]
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Expected two generated test attempts")
        first, second = (check(sample, site) for sample in pair)
        if after != "match":
            continue
        if first == second == "match":
            site.update(status="survived", reason="no_witness")
        elif first == second == "mismatch" and pair[0]["bits"] == pair[1]["bits"]:
            failures = [x for (x, _), bit in zip(cases, pair[0]["bits"]) if bit == "0"]
            site.update(status="killed", reason="generated_regression", witnesses=failures)
        else:
            site.update(reason="unconfirmed_regression")
