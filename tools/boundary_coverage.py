"""Plan adjacent integer examples, and generate probes for staged C++ and C#."""
import hashlib
import operator
import re

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge,
       "==": operator.eq, "!=": operator.ne}
REVERSE = {"<": ">", ">": "<", "<=": ">=", ">=": "<=", "==": "==", "!=": "!="}


def comparison(variable, op, limit):
    return dict(variable=variable, operator=op, limit=limit,
                outcomes={str(x): OPS[op](x, limit) for x in (limit-1, limit, limit+1)})


def python_test(instructions, index):
    """Match direct loads only. Never evaluate project expressions during audit."""
    if index < 3:
        return
    left, right, compare = instructions[index-3:index]
    if compare.opname != "COMPARE_OP" or compare.argval not in OPS:
        return
    op = compare.argval
    constant_loads = ("LOAD_CONST", "LOAD_SMALL_INT")
    if left.opname in constant_loads:
        left, right, op = right, left, REVERSE[op]
    if (left.opname not in ("LOAD_FAST", "LOAD_FAST_BORROW", "LOAD_FAST_CHECK", "LOAD_DEREF",
                            "LOAD_NAME", "LOAD_GLOBAL")
            or right.opname not in constant_loads or type(right.argval) is not int):
        return
    return comparison(left.argval, op, right.argval)


def required(site, test):
    for outcome in ("true", "false"):
        yield f"decision:{site}:{outcome}"
    for value, truth in test.get("outcomes", {}).items():
        yield f"boundary:{site}:{value}:{str(truth).lower()}"


# Restrict rewriting to plain signed int operands in single-line decisions.
NAME = r"[A-Za-z_]\w*"
INT = r"-?(?:0|[1-9][0-9]{0,8})"
ATOM = rf"(?:{NAME}|{INT})"
CMP = re.compile(rf"({ATOM})\s*(<=|>=|==|!=|<|>)\s*({ATOM})")
CONTROL = re.compile(r"\b(?:if|while)\s*\(\s*([^()]+?)\s*\)")
TERNARY = re.compile(rf"(?:\breturn\s+|(?<![=!<>])=\s*)({ATOM}\s*(?:<=|>=|==|!=|<|>)\s*{ATOM})\s*\?")


def analyze(source, suffix, changed):
    from code_risk import TOKEN, mask
    masked = TOKEN.sub(mask, source)
    lines = masked.splitlines()
    tests, gaps = {}, []
    for number in changed:
        line = lines[number-1]
        matches = [*CONTROL.finditer(line), *TERNARY.finditer(line)]
        controls = re.findall(r"\b(?:if|while|switch|for)\s*\(|\?", line)
        if len(matches) < len(controls):
            gaps.append(number)
        for m in matches:
            value = m.group(1)
            match = CMP.fullmatch(value)
            if suffix not in (".cpp", ".cxx", ".cc", ".cs"):
                gaps.append(number)
                continue
            site = f"{number}:{m.start(1)}"
            if not match and re.fullmatch(NAME, value) and re.search(rf"\bbool\s+{value}\b", masked):
                tests[site] = dict(variable=value, operator="bool", end=m.end(1))
                continue
            if not match:
                gaps.append(number)
                continue
            name, op, literal = match.groups()
            if re.fullmatch(INT, name):
                name, op, literal = literal, REVERSE[op], name
            if (not re.fullmatch(NAME, name) or not re.fullmatch(INT, literal)
                    or not re.search(rf"(?<!\w)int\s+{re.escape(name)}\b", masked)
                    or re.search(rf"\b(?:unsigned|short|long)\s+int\s+{re.escape(name)}\b", masked)):
                gaps.append(number)
                continue
            tests[site] = dict(comparison(name, op, int(literal)), end=m.end(1))
    return tests, sorted(set(gaps))


def instrument(raw, tests, managed):
    """Append independent return lines so the existing PDB collector witnesses each outcome."""
    lines = raw.decode("utf-8-sig").splitlines(keepends=True)
    extra = []
    digest = hashlib.sha256(raw).hexdigest()
    for site, test in sorted(tests.items(), key=lambda kv: tuple(map(int, kv[0].split(":"))), reverse=True):
        row, col = map(int, site.split(":"))
        symbol = "OneStepBound" + hashlib.sha256((digest + site).encode()).hexdigest()[:16]
        call = ("global::" + symbol + ".Check" if managed else "::" + symbol)
        line = lines[row-1]
        lines[row-1] = line[:col] + call + "(" + test["variable"] + ")" + line[test["end"]:]
        kind = "bool" if test["operator"] == "bool" else "int"
        if managed:
            extra.extend(["internal static class " + symbol + " {",
                          '[global::System.Obsolete("Expected exact boundary type", true)]',
                          "internal static bool Check<T>(T value) { return false; }",
                          "internal static bool Check(" + kind + " n) {"])
        else:
            extra.append(f"static bool {symbol}({kind} n) {{")
        extra.append("if (n) {" if kind == "bool" else f"if (n {test['operator']} {test['limit']}) {{")
        markers = {}
        for truth in (True, False):
            word = str(truth).lower()
            for val, expected in test.get("outcomes", {}).items():
                if expected == truth:
                    extra.extend([f"if (n == {val})", f"    return {word};"])
                    markers[str(len(lines) + len(extra))] = [f"decision:{site}:{word}", f"boundary:{site}:{val}:{word}"]
            extra.append(f"return {word};")
            markers[str(len(lines) + len(extra))] = [f"decision:{site}:{word}"]
            extra.append("} else {" if truth else "}")
        extra.append("}")
        if managed:
            extra.append("}")
        test.update(symbol=symbol, markers=markers)
    if not lines[-1].endswith(("\r", "\n")):
        lines[-1] += "\n"
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    return ("".join(lines) + "\n".join(extra) + "\n").encode(encoding)


def stage(folder, inputs):
    for name, info in inputs.get("trace", {}).get("files", {}).items():
        if "compiled_sha256" not in info:
            continue
        path = folder / name
        tests = next(iter(info["points"].values()))["conditions"]
        source = instrument(path.read_bytes(), tests, path.suffix.lower() == ".cs")
        if hashlib.sha256(source).hexdigest() != info["compiled_sha256"]:
            raise ValueError("Instrumented source mismatch")
        path.write_bytes(source)


def staged_digest(inputs, name):
    info = inputs.get("trace", {}).get("files", {}).get(name, {})
    return info.get("compiled_sha256", inputs["targets"][name])


def declarations(inputs, sources):
    files = inputs.get("trace", {}).get("files", {})
    return sorted({(test["symbol"], "bool" if test["operator"] == "bool" else "int")
                   for name in sources for owner in files.get(name, {}).get("points", {}).values()
                   for test in owner.get("conditions", {}).values()})
