"""Find review candidates without importing project code or changing declared dependencies."""
import ast
from collections import defaultdict, deque
import hashlib
import os
from pathlib import Path
import re

from requirement_readiness import diagnose, digest
import requirement_text as source


DOCS = {".txt", ".md"}
NATIVE = {".h", ".hh", ".hpp", ".c", ".cc", ".cpp", ".cxx"}
SKIP = {".git", ".hg", ".svn", ".venv", "venv", "__pycache__", ".cache", "node_modules",
        "bin", "obj", "build", "dist", ".vs", "knowledge", "records"}
MAX_FILES = 1000
MAX_PAIRS = 512


def inventory(root, gaps):
    files, hashes = {}, {}
    total = 0

    def error(exc):
        gaps.append(dict(path=str(exc.filename), problem=str(exc)))

    for parent, dirs, names in os.walk(root, onerror=error):
        dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP and not d.startswith("."))
        for name in [*dirs, *sorted(names)]:
            path = Path(parent)/name
            folder = name in dirs
            if not folder and (name.startswith(".") or name.lower().endswith(".kr.md") or
                               path.suffix.lower() not in DOCS | NATIVE | {".py", ".cs"}):
                continue
            rel = path.relative_to(root).as_posix()
            try:
                if (path.is_symlink() or getattr(path, "is_junction", lambda: False)()
                        or path.resolve(strict=True) != path):
                    raise ValueError("Skipped linked path")
                if folder:
                    continue
                if len(files) >= MAX_FILES or total >= 16 * 1024 * 1024:
                    gaps.append(dict(path=rel, problem="Inventory limit reached. Narrow the project scope"))
                    return files, hashes
                if not path.is_file() or path.stat().st_size > 256 * 1024:
                    raise ValueError("Expected a regular file up to 256 KiB")
                raw = path.read_bytes()
                total += len(raw)
                files[rel] = raw.decode("utf-8-sig")
                hashes[rel] = hashlib.sha256(raw).hexdigest()
            except (OSError, ValueError, RuntimeError) as exc:
                if folder:
                    dirs.remove(name)
                gaps.append(dict(path=rel, problem=str(exc)))
    return files, hashes


def predicates(specs, nodes):
    """Index literal comparisons by the original argument name, operator and typed value."""
    index = defaultdict(list)
    for key, node in nodes.items():
        if "policy" not in node:
            continue
        table = node["policy"]["table"]
        binding = specs[key]["requirement_text"]
        for entry in [binding, *binding.get("references", [])]:
            for section in ("rules", "exceptions"):
                for number, row in enumerate(table.get(section, [])):
                    for i, op, value in row["when"]:
                        if type(value) in (int, str, float, bool):
                            name = entry["arguments"][i].casefold()
                            index[name, op, type(value), value].append((key, f"{section}/{number}"))
    return index


def implementations(path, tree, index):
    operators = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
    emitted = set()
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        inputs = {arg.arg for arg in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
        todo = list(fn.body)
        while todo:
            node = todo.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            todo.extend(ast.iter_child_nodes(node))
            if (not isinstance(node, ast.Compare) or len(node.ops) != 1 or not isinstance(node.left, ast.Name)
                    or node.left.id not in inputs or not isinstance(node.comparators[0], ast.Constant)):
                continue
            value = node.comparators[0].value
            op = operators.get(type(node.ops[0]))
            for key, clause in index.get((node.left.id.casefold(), op, type(value), value), []):
                if (key, fn.lineno) not in emitted:
                    emitted.add((key, fn.lineno))
                    yield dict(kind="implementation", check=key, path=path, line=node.lineno,
                               function=fn.name, predicate=[node.left.id, op, value], clause=clause)


def python_edges(path, body, modules, gaps, index, hints):
    try:
        tree = ast.parse(body)
    except (SyntaxError, ValueError, RecursionError) as exc:
        gaps.append(dict(path=path, problem=str(exc)))
        return
    if index:
        hints.extend(implementations(path, tree, index))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            package = []
            if node.level:
                parts = Path(path).parent.parts
                if node.level > len(parts):
                    gaps.append(dict(path=path, line=node.lineno, problem="Relative import outside package"))
                    continue
                package = list(parts[:len(parts)+1-node.level])
            base = ".".join(package + ([node.module] if node.module else []))
            names = [base] + [base+"."+a.name for a in node.names]
        else:
            continue
        for name in names:
            if name in modules:
                yield modules[name], node.lineno, "python_import"


def strip_comments(body):
    # Retain line numbers and quoted include paths.
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
                  lambda m: "\n"*m[0].count("\n")+" " if m[0].startswith("/") else m[0], body, flags=re.S)


def edges(files, gaps, index, hints):
    """Yield provider, consumer, location and reason. Resolve only indexed files."""
    modules, classes, cleaned = {}, defaultdict(set), {}
    for path, body in files.items():
        suffix = Path(path).suffix.lower()
        if suffix == ".py":
            name = ".".join(Path(path).with_suffix("").parts).removesuffix(".__init__")
            if name in modules:
                gaps.append(dict(path=path, problem="Ambiguous Python module " + name))
            modules[name] = path
        if suffix == ".cs":
            clean = cleaned[path] = re.sub(r'"(?:\\.|[^"\\])*"', '""', strip_comments(body))
            for name in re.findall(r"\b(?:class|struct|interface|enum|record)\s+(\w+)", clean):
                classes[name].add(path)

    for path, body in files.items():
        suffix = Path(path).suffix.lower()
        if suffix == ".py":
            for provider, line, reason in python_edges(path, body, modules, gaps, index, hints):
                yield provider, path, line, reason
            continue
        if suffix in NATIVE:
            body = strip_comments(body)
        for line, raw in enumerate(cleaned.get(path, body).splitlines(), 1):
            if suffix == ".cs":
                for name in sorted(set(re.findall(r"\b\w+\b", raw)) & classes.keys()):
                    if len(classes[name]) == 1:
                        yield next(iter(classes[name])), path, line, "csharp_type"
                    elif path not in classes[name]:
                        gaps.append(dict(path=path, line=line, problem="Ambiguous type " + name))
                continue
            if suffix in NATIVE:
                links = re.findall(r'^\s*#\s*include\s*"([^"]+)"', raw)
            else:
                links = re.findall(r'\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)', raw)
            for link in links:
                if ":" in link or Path(link).anchor:
                    continue
                local = Path(os.path.normpath(Path(path).parent/link)).as_posix()
                if local in files:
                    yield local, path, line, "include" if suffix in NATIVE else "document_link"
                elif suffix in NATIVE and Path(link).as_posix() in files:
                    yield Path(link).as_posix(), path, line, "include"


def file_owners(specs, nodes, files, gaps):
    owners = defaultdict(set)
    for key, node in nodes.items():
        links = node["artifacts"]
        paths = list(node["documents"])
        for group in ("designs", "tests", "targets"):
            paths.extend(links.get(group, []))
        paths.extend(links.get("run", [])[:1])
        rule = specs[key].get("strengthen")
        if isinstance(rule, dict) and isinstance(rule.get("function"), str):
            module = rule["function"].rpartition(".")[0].replace(".", "/")+".py"
            if module in files:
                paths.append(module)
        for path in paths:
            rel = Path(path).as_posix()
            if rel in files:
                owners[rel].add(key)
            elif Path(rel).suffix.lower() in DOCS | NATIVE | {".cs", ".py"}:
                gaps.append(dict(path=rel, check=key, problem="Declared path outside scanned inventory"))
    return owners


def trace(files, owners, parents, gaps, index):
    forward, reverse = defaultdict(dict), defaultdict(dict)
    hints = []
    for provider, consumer, line, reason in edges(files, gaps, index, hints):
        if provider == consumer:
            continue
        ref = dict(path=consumer, line=line, uses=provider, reason=reason)
        forward[provider].setdefault(consumer, ref)
        reverse[consumer].setdefault(provider, ref)
    for hint in hints:
        if hint["path"] not in owners:
            hint["evidence"] = list(forward[hint["path"]].values())
            yield hint
    for origin in sorted(owners):
        for owner in sorted(owners[origin]):
            for graph, direction in ((forward, "consumer"), (reverse, "input")):
                pending = deque([(origin, [])])
                visited = {origin}
                while pending:
                    current, chain = pending.popleft()
                    for other, reason in graph[current].items():
                        if other in visited:
                            continue
                        visited.add(other)
                        route = chain + [reason]
                        if other in owners:
                            if direction == "consumer":
                                for child in sorted(owners[other]):
                                    if owner != child and owner not in parents[child]:
                                        yield dict(kind="dependency", check=child, depends_on=owner,
                                                   evidence=route)
                            continue
                        yield dict(kind=direction, check=owner, path=other, evidence=route)
                        pending.append((other, route))


RULE = re.compile(r"^(?:(?:if|when|except when) .+?,\s*return\s+|exclude when |"
                  r".+?(?:면|인 경우|일 때).*(?:허용한다|거부한다|반환한다|제외한다))", re.I)


OBLIGATION = re.compile(r"\b(?:must|shall|required to)\b|해야\s*한다|하여야\s*한다|해서는\s*안\s*된다|금지한다|필수이다", re.I)


def policies(specs, nodes, files, gaps):
    checked = 0
    registered = {Path(p).as_posix() for node in nodes.values() for p in node["documents"]}
    for path, body in files.items():
        if Path(path).suffix.lower() not in DOCS or path in registered:
            continue
        if path.lower().endswith(".md"):
            body = re.sub(r"(?m)^[ \t]*(?:[-*+]|\d+[.)])[ \t]+", "", body)
        lines = []
        for line, column, raw in source.sentences(body):
            if len(raw) <= 1024 and RULE.match(raw.strip()):
                lines.append((line, raw.strip()))
            elif OBLIGATION.search(raw):
                yield dict(kind="unassigned", path=path, line=line, offset=column, reason="obligation")
        if not lines:
            continue
        matched = False
        for key, node in nodes.items():
            policy = node.get("policy")
            if not policy:
                continue
            binding = specs[key]["requirement_text"]
            for entry in [binding, *binding.get("references", [])]:
                names = entry["arguments"]
                if not any(name in s for _, s in lines for name in names):
                    continue
                checked += 1
                if checked > MAX_PAIRS:
                    gaps.append(dict(path=path, problem="Document comparison limit reached"))
                    return
                types, result = policy["types"], policy["returns"]
                if len(body.encode("utf8")) > 65536:
                    gaps.append(dict(path=path, problem="Split policy above 64 KiB"))
                    break
                draft = diagnose(body, names, types, result, source.extract)
                table, links = draft["decision"], draft["sources"]
                clauses = [ref for tag, ref in links.items() if tag.startswith(("rules/", "exceptions/", "exclude/"))]
                if not clauses:
                    continue
                matched = True
                candidate = dict(kind="requirement", check=key, path=path, arguments=names,
                                 line=clauses[0]["line"], comparison="partial")
                if draft["issues"]:
                    candidate["problem"] = draft["issues"][0]["problem"]
                else:
                    try:
                        _, diff = source.differences(policy["table"], table, types)
                    except OverflowError as exc:
                        gaps.append(dict(path=path, problem=str(exc)))
                    else:
                        candidate["comparison"] = "disagrees" if diff else "agrees"
                        if diff:
                            witness = diff[0]
                            witness["inputs"] = dict(zip(names, witness["arguments"]))
                            witness["candidate_line"] = links[witness["clauses"][1]]["line"]
                            witness["original"] = binding["path"]
                            candidate["witness"] = witness
                yield candidate
                break
        if not matched:
            yield dict(kind="unassigned", path=path, line=lines[0][0], reason="unmapped_rule")


def mark_cycles(pending, parents):
    graph = {k: set(ps) for k, ps in parents.items()}
    links = [c for c in pending if c["kind"] == "dependency"]
    for item in links:
        graph[item["check"]].add(item["depends_on"])
    for item in links:
        reached = set()
        todo = [item["depends_on"]]
        while todo:
            key = todo.pop()
            if key not in reached:
                reached.add(key)
                todo.extend(graph[key] - reached)
        item["cycle"] = item["check"] in reached


def scan(root, specs, nodes, dismissals, *, inventory_data=None):
    """Keep hints out of the trusted graph, even when they close a cycle."""
    if not all(isinstance(v, str) and v.strip() for v in dismissals.values()):
        raise ValueError("A dismissal needs an explanation for each candidate ID")
    gaps = []
    files, hashes = inventory(root, gaps) if inventory_data is None else inventory_data
    for node in nodes.values():
        for name, metadata in node["documents"].items():
            path = Path(name).as_posix()
            if path in hashes and metadata["sha256"] != hashes[path]:
                gaps.append(dict(path=path, problem="Source changed during discovery"))
    owners = file_owners(specs, nodes, files, gaps)
    parents = {}
    for key, node in nodes.items():
        parents[key] = set(node["depends_on"])
        for p in node["depends_on"]:
            parents[key].update(parents[p])

    pending, dismissed = [], {}
    context = digest({k: [v["definition"], v["documents"]] for k, v in nodes.items()})
    for hints in (policies(specs, nodes, files, gaps), trace(files, owners, parents, gaps, predicates(specs, nodes))):
        for item in hints:
            if len(pending)+len(dismissed) >= 512:
                gaps.append(dict(problem="Candidate limit reached"))
                break
            paths = {p for edge in item.get("evidence", []) for p in (edge["path"], edge["uses"])}
            if "path" in item:
                paths.add(item["path"])
            item["sha256"] = {p: hashes[p] for p in sorted(paths)}
            token = digest([context, item])
            item["id"] = token
            if token in dismissals:
                dismissed[token] = dismissals[token]
            else:
                pending.append(item)
    mark_cycles(pending, parents)
    stale = sorted(dismissals.keys() - dismissed.keys())
    affected = {item["check"] for item in pending if "check" in item}
    possible = [k for k in nodes if k in affected or parents[k] & affected]
    return dict(complete=not gaps, scanned=len(files), inventory_sha256=digest(hashes),
                gaps=gaps, candidates=pending, dismissed=dismissed, stale_dismissals=stale,
                review_checks=possible, clear=not (pending or gaps or stale))
