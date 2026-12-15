"""Read only declared source targets and raw, pinned Git objects. No filters or checkout."""
import hashlib
import os
from pathlib import Path
import re
import subprocess

import code_risk
import semantic_risk
import execution_coverage
import boundary_coverage


LIMIT = 2 * 1024 * 1024
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def git(root, *args, missing=False, warnings=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1")
    try:
        pathspec = ["--literal-pathspecs"] if warnings is None else []
        proc = subprocess.run(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *pathspec, *args],
                              cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("Git unavailable for source comparison") from exc
    if missing and proc.returncode == 1:
        return None
    if proc.returncode:
        raise ValueError("Cannot read local Git baseline")
    if warnings is not None and proc.stderr:
        warnings.append("Git reported an inventory warning. Check worktree access and Git status")
    return proc.stdout


def revision(repo, base):
    oid = git(repo, "rev-parse", "--verify", "--quiet", base + "^{commit}", missing=True)
    if oid is not None:
        return oid.strip().decode("ascii")
    if base == "HEAD":
        ref = git(repo, "symbolic-ref", "--quiet", "HEAD").strip().decode()
        if git(repo, "show-ref", "--verify", "--quiet", ref, missing=True) is None:
            return None  # Unborn branch, all existing targets are new.
    raise ValueError("Unknown Git base commit")


def blob(repo, commit, name):
    if commit is None:
        return b""
    entry = git(repo, "ls-tree", "-zl", commit, "--", name)
    if not entry:
        return b""
    mode, kind, oid, size = entry.split(b"\t", 1)[0].split()
    if mode not in (b"100644", b"100755") or kind != b"blob" or int(size) > LIMIT:
        raise ValueError("Unsupported Git target or baseline over 2 MiB")
    return git(repo, "cat-file", "blob", oid.decode("ascii"))


def compare(repo, commit, path, mutate=False):
    before = blob(repo, commit, path.relative_to(repo).as_posix())
    after = b""
    if path.exists():
        if not path.is_file() or path.stat().st_size > LIMIT:
            raise ValueError("Unsupported source target or file over 2 MiB")
        after = path.read_bytes()
    for data in (before, after):
        if b"\0" in data or data.startswith(b"version https://git-lfs.github.com/spec/"):
            raise ValueError("Cannot compare binary or LFS source")
    old, new = (data.decode("utf-8-sig").replace("\r\n", "\n") for data in (before, after))
    try:
        signals = list(code_risk.changes(path.suffix.lower(), old, new)) if old != new else []
        extra = {}
        if old != new:
            delta = semantic_risk.compare(semantic_risk.snapshot(path.name, old) if before else None,
                                          semantic_risk.snapshot(path.name, new) if after else None)
            if delta:
                delta.pop("sites")
                extra["semantic"] = delta
        if old != new and path.suffix.lower() in {".py", ".pyw"}:
            extra["points"] = execution_coverage.points(old, new)
        if old != new and path.suffix.lower() in code_risk.COMPILED:
            a, b = (code_risk.TOKEN.sub(code_risk.strip_comment, s) for s in (old, new))
            # Ignore indentation, trailing comments and pure blank edits.
            a, b = ("\n".join(line.strip() for line in text.splitlines()) for text in (a, b))
            lines = b.splitlines()
            extra["compiled_lines"] = [n for n in sorted(execution_coverage.changed_lines(a, b))
                                       if lines[n-1].strip(" \t{}")
                                       and not lines[n-1].startswith("#include ")
                                       and not re.fullmatch(r"(?:namespace|(?:public |internal )?(?:class|struct)) "
                                                            r"[\w.]+\s*\{?|using [\w.]+;", lines[n-1])]
            tests, gaps = boundary_coverage.analyze(new, path.suffix.lower(), extra["compiled_lines"])
            if tests:
                instrumented = boundary_coverage.instrument(after, tests, path.suffix.lower() == ".cs")
                extra.update(conditions=tests, compiled_sha256=hashlib.sha256(instrumented).hexdigest())
            if gaps:
                extra["condition_gaps"] = gaps
            if not extra["compiled_lines"] and a.split() == b.split():
                extra["points"] = None
        if mutate and old != new and extra.get("points", False) is not None:
            import mutation_evidence
            extra["mutants"] = mutation_evidence.candidates(old, after, path.suffix.lower())
    except (SyntaxError, RecursionError, OverflowError) as exc:
        raise ValueError("Cannot analyze changed source syntax") from exc
    return dict(baseline=hashlib.sha256(before).hexdigest(), current=hashlib.sha256(after).hexdigest(),
                changed=old != new, signals=signals, **extra)


def repository(root):
    return next((p for p in (root, *root.parents) if (p / ".git").exists()), None)


def bind(root, specs):
    """Include derived observations in the same fingerprints as their definitions."""
    repo = repository(root)
    revisions, cache = {}, {}
    for key, spec in specs.items():
        if not isinstance(spec, dict):
            continue
        if "_code" in spec or "_removed" in spec:
            raise ValueError(f"{key}: reserved _code field")
        if "base_commit" in spec:
            base = spec["base_commit"]
            if not isinstance(base, str) or not OID.fullmatch(base) or repo is None:
                raise ValueError(f"{key}: base_commit needs a full local Git commit ID")
        else:
            base = "HEAD"
        targets = spec.get("targets")
        removed = spec.get("removed_targets", [])
        if not isinstance(removed, list) or not all(isinstance(n, str) and n.strip() for n in removed):
            raise ValueError(f"{key}: removed_targets must list file names")
        if removed and (repo is None or not isinstance(targets, list)
                        or len(set(removed)) != len(removed) or any(n in targets for n in removed)):
            raise ValueError(f"{key}: removed_targets need distinct paths and a Git baseline")
        if repo is None or not isinstance(targets, list):
            continue
        for name in targets + removed:
            if not isinstance(name, str) or (name not in removed and Path(name).suffix.lower() not in code_risk.SUFFIXES):
                continue
            path = root / name
            if (":" in name or Path(name).anchor or ".." in Path(name).parts
                    or name.lower().endswith(".kr.md")
                    or ".git" in {part.casefold() for part in Path(name).parts}
                    or path.resolve() != path or path.is_symlink()):
                raise ValueError(f"{key}: expected direct local source targets")
            if base not in revisions:
                revisions[base] = revision(repo, base)
            pair = revisions[base], path
            if name in removed:
                if not pair[0] or path.exists():
                    raise ValueError(f"{key}: removal needs an absent path and a baseline commit")
                entry = git(repo, "ls-tree", "-z", pair[0], "--", path.relative_to(repo).as_posix())
                if not entry.startswith((b"100644 blob ", b"100755 blob ")):
                    raise ValueError(f"{key}: no regular file at the baseline for removal")
                spec.setdefault("_removed", {})[name] = entry.split(b"\t", 1)[0].split()[2].decode("ascii")
                if path.suffix.lower() not in code_risk.SUFFIXES:
                    continue
            selected = spec.get("mutations")
            comparison = (*pair, isinstance(selected, list) and name in selected and name not in removed)
            if comparison not in cache:
                cache[comparison] = compare(repo, *comparison)
            spec.setdefault("_code", {})[name] = cache[comparison]
    return specs


def check_digest(spec, name, digest):
    entry = spec.get("_code", {}).get(name)
    if entry and digest != entry["current"]:
        raise ValueError("Source changed since risk comparison")
    return digest
