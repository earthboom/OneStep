"""Compare selected operations without importing, evaluating or running project code."""
import ast
from bisect import bisect_left
from collections import Counter
import re

from compiled_coverage import SUFFIXES as COMPILED

SUFFIXES = COMPILED | {".py", ".pyw", ".sql", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
GUARD = re.compile(r"login_required|permission_required|require_?(?:auth|admin|role|permission)|"
                   r"authorize|check_?permission|is_?(?:admin|authenticated)|has_?(?:role|permission)", re.I)
SQL = {
    "data": re.compile(r"\b(?:delete\s+from|drop\s+(?:database|table|schema|column)|truncate|"
                       r"update\s+[\w.]+\s+set|alter\s+table)\b", re.I),
    "access": re.compile(r"\b(?:grant|revoke)\b", re.I),
}
RELEASE = re.compile(r"\b(?:npm publish|twine upload|kubectl (?:apply|delete|replace)|"
                     r"terraform (?:apply|destroy)|docker push|git push|helm (?:upgrade|install))\b", re.I)


def event(kind, rule, identity, line):
    return (kind, rule, identity), line


def name(node):
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Call):
        return name(node.func)
    return ""


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(literal(v) or "?" for v in node.values)
    if isinstance(node, (ast.List, ast.Tuple)):
        return " ".join(literal(v) or "?" for v in node.elts)
    return ""


def python_events(source):
    tree = ast.parse(source)
    owners = {tree: ()}
    bindings = {}
    for node in ast.walk(tree):
        owner = owners[node]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            owner += (node.name,)
            for decorator in node.decorator_list:
                if GUARD.fullmatch(name(decorator)):
                    yield event("access", "guard", (owner, ast.dump(decorator)), decorator.lineno)
        for child in ast.iter_child_nodes(node):
            owners[child] = owner
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            bindings.setdefault((owner, node.targets[0].id), []).append((node.lineno, literal(node.value)))
    for node, owner in owners.items():
        if isinstance(node, (ast.If, ast.Assert)):
            if any(GUARD.fullmatch(name(n)) for n in ast.walk(node.test)):
                exits = tuple(type(n).__name__ for n in ast.walk(node) if isinstance(n, (ast.Raise, ast.Return)))
                yield event("access", "guard", (owner, ast.dump(node.test), exits), node.lineno)
        if not isinstance(node, ast.Call):
            continue
        method = name(node.func).casefold()
        obj = name(getattr(node.func, "value", None)).casefold()
        first = node.args[0] if node.args else None
        arg = literal(first)
        if isinstance(first, ast.Name):
            values = bindings.get((owner, first.id), [])
            if len(values) == 1 and values[0][0] < node.lineno:
                arg = values[0][1]
        kind, rule = None, "call"
        if GUARD.fullmatch(method):
            kind, rule = "access", "guard"
        elif method in {"delete", "delete_many", "delete_one", "rmtree", "unlink", "truncate",
                        "drop_all", "drop_table", "flushall"} or (obj == "os" and method in {"remove", "rmdir"}):
            kind = "data"
        elif method in {"chmod", "chown", "grant", "revoke", "set_permissions", "add_role"}:
            kind = "access"
        elif (method in {"post", "put", "patch", "sendmail", "send_email", "send_mail", "charge", "refund"}
              or (method == "request" and arg.upper() in {"POST", "PUT", "PATCH", "DELETE"})):
            kind = "external"
        elif method in {"run", "system", "popen", "call", "check_call", "check_output"} and RELEASE.search(arg):
            kind = "release"
        elif method in {"execute", "executemany", "executescript", "raw", "text"}:
            for (category, _, statement), _ in sql_events(arg):
                yield event(category, "sql", (owner, ast.dump(node), statement), node.lineno)
        if kind:
            yield event(kind, rule, (owner, ast.dump(node), arg), node.lineno)


# Mask comments and literal contents before looking for executable tokens.
TOKEN = re.compile(r"""(?P<comment>/\*[\s\S]*?\*/|//[^\n]*)|(?P<string>"(?:\\.|""|[^"\\])*"|'(?:\\.|''|[^'\\])*'|`(?:\\.|[^`\\])*`)""")
SQL_TOKEN = re.compile(r"(?P<comment>/\*[\s\S]*?\*/|--[^\n]*)|'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"")


def mask(match):
    return re.sub(r"[^\n]", " ", match.group())


def strip_comment(match):
    return mask(match) if match.group("comment") else match.group()


def sql_events(source):
    code = SQL_TOKEN.sub(mask, source)
    text = SQL_TOKEN.sub(strip_comment, source)
    lines = [m.start() for m in re.finditer("\n", source)]
    for statement in re.finditer(r"[^;]+", code):
        for kind, pattern in SQL.items():
            hit = pattern.search(statement.group())
            if hit:
                pos = statement.start() + hit.start()
                yield event(kind, "sql", " ".join(text[pos:statement.end()].split()), bisect_left(lines, pos) + 1)


BRACE_RULES = (
    ("access", "guard", r"\[\s*Authorize\b[^\]]*\]|@(?:UseGuards|Authorize)\s*\([^)]*\)|"
                        r"\b(?:requireAuth|checkPermission|requireRole|isAdmin|isAuthenticated)\b"),
    ("access", "call", r"\[\s*AllowAnonymous\s*\]|\b(?:grant|revoke|setPermissions|addRole)\s*\("),
    ("data", "call", r"\.\s*(?:delete|deleteMany|remove|removeRange|destroy|truncate|dropTable|unlink|rmSync)\s*\("),
    ("external", "call", r"\.\s*(?:post|put|patch|postAsync|sendMail|sendAsync|charge|refund)\s*\("),
    ("external", "fetch", r"\bfetch\s*\("),
    ("data", "sql", r"\b(?:query|execute|ExecuteSqlRaw|SqlCommand)\s*\("),
    ("release", "command", r"\b(?:exec|execSync|spawn|Start)\s*\("),
)


def call_ends(code):
    stack, ends = [], {}
    for i, char in enumerate(code):
        if char == "(":
            stack.append(i)
        elif char == ")" and stack:
            ends[stack.pop()] = i + 1
    return ends


def brace_events(source):
    code = TOKEN.sub(mask, source)
    text = TOKEN.sub(strip_comment, source)
    lines = [m.start() for m in re.finditer("\n", source)]
    ends = call_ends(code)
    for kind, rule, pattern in BRACE_RULES:
        for match in re.finditer(pattern, code, re.I):
            pos = match.start()
            start = pos
            while start and (code[start-1].isalnum() or code[start-1] in "_.$"):
                start -= 1
            end = ends.get(match.end() - 1, match.end())
            snippet = text[start:end]
            if rule == "fetch" and not re.search(r"""\bmethod['"]?\s*:\s*['"](?:POST|PUT|DELETE|PATCH)['"]""", snippet, re.I):
                continue
            elif rule == "command" and not RELEASE.search(snippet):
                continue
            elif rule == "sql":
                for token in TOKEN.finditer(snippet):
                    for (category, _, statement), _ in sql_events(token.group()[1:-1]):
                        yield event(category, rule, statement, bisect_left(lines, pos) + 1)
                continue
            yield event(kind, rule, " ".join(snippet.split()), bisect_left(lines, pos) + 1)


def changes(suffix, before, after):
    analyzer = python_events if suffix in {".py", ".pyw"} else sql_events if suffix == ".sql" else brace_events
    old, new = list(analyzer(before)), list(analyzer(after))
    # Keep multiplicity. Removing a dangerous call is different from removing a guard.
    seen = set()
    for removed, events, other in ((False, new, old), (True, old, new)):
        counts = Counter(key for key, _ in other)
        for key, line in events:
            kind, rule, _ = key
            if (rule == "guard") != removed:
                continue
            if counts[key]:
                counts[key] -= 1
                continue
            if (kind, rule) not in seen:
                seen.add((kind, rule))
                yield dict(category=kind, field="code", rule=rule, line=line,
                           change="removed" if removed else "added-or-changed")
