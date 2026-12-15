"""Account for Git paths independently of per-check source analysis."""
import hashlib
from pathlib import Path
import re

from change_evidence import git, repository
from code_risk import SUFFIXES


PATHS = ("--", ".", ":(exclude,icase,glob)**/*.kr.md")
CONFLICTS = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}


def inventory(repo, bases, warnings):
    # Git can call clean filters even for a status query. Disable configured
    # drivers and optional index writes; never ask Git to run external diffs.
    keys = git(repo, "config", "--null", "--name-only", "--get-regexp",
               r"^filter\..*\.(clean|process|required)$", missing=True) or b""
    options = []
    for key in keys.decode().split("\0"):
        if key:
            options.extend(["-c", key + ("=false" if key.endswith(".required") else "=")])
    raw = git(repo, *options, "status", "--porcelain=v1", "-z", "--no-renames",
              "--untracked-files=all", "--ignore-submodules=dirty", *PATHS, warnings=warnings)
    changes = {}
    for entry in raw.decode().split("\0"):
        if entry:
            changes[entry[3:]] = dict(status=entry[:2])
    for base in sorted(bases):
        raw = git(repo, *options, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                  "--name-only", "-z", base, "HEAD", *PATHS, warnings=warnings)
        for name in raw.decode().split("\0"):
            if name:
                changes.setdefault(name, {}).setdefault("bases", []).append(base)
    return changes


def path_key(repo, path):
    try:
        return path.relative_to(repo).as_posix()
    except ValueError:
        return None


def exclusions(specs, targets):
    """Only acknowledge exact, digest-pinned local edits, never staged or committed work."""
    exclusions = {}
    for key, spec in specs.items():
        entries = spec.get("excluded_changes", {})
        if not isinstance(entries, dict):
            raise ValueError(f"{key}: excluded_changes must be an object")
        for name, item in entries.items():
            path = Path(name)
            if (path.anchor or ":" in name or ".." in path.parts or path.as_posix() != name
                    or name.lower().endswith(".kr.md") or ".git" in name.lower().split("/")
                    or name in targets or name in exclusions or not isinstance(item, dict)
                    or set(item) != {"reason", "sha256"} or not isinstance(item["reason"], str)
                    or not item["reason"].strip() or not isinstance(item["sha256"], str)
                    or not re.fullmatch("[0-9a-f]{64}", item["sha256"])):
                raise ValueError(f"{key}: invalid or overlapping change exclusion")
            exclusions[name] = item["sha256"]
    return exclusions


def matches(repo, name, digest):
    path = repo / name
    if path.is_symlink() or path.resolve() != path or not path.is_file():
        return False
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            h.update(chunk)
    return h.hexdigest() == digest


def assess(requirements, specs, results=None):
    root = requirements.resolve().parent
    repo = repository(root)
    if repo is None:
        if any("excluded_changes" in spec for spec in specs.values()):
            raise ValueError("Change exclusions require a Git worktree")
        return dict(status="not-git")

    artifacts = {path_key(repo, requirements.resolve())}
    if results is not None:
        artifacts.add(path_key(repo, results.resolve()))
    owners, bases = {}, set()
    for spec in specs.values():
        base = spec.get("base_commit")
        if base:
            bases.add(base)
        targets = spec.get("targets")
        for target in (targets if isinstance(targets, list) else []) + spec.get("removed_targets", []):
            if isinstance(target, str) and not Path(target).anchor and ".." not in Path(target).parts:
                owners.setdefault(path_key(repo, root / target), set()).add(base)
        if "_source_review" in spec:
            review = spec["_source_review"]
            for source in [review, *review.get("references", [])]:
                artifacts.add(path_key(repo, root / source["path"]))
        proof = spec.get("proof")
        if isinstance(proof, str) and not Path(proof).anchor and ".." not in Path(proof).parts:
            artifacts.add(path_key(repo, root / proof))

    warnings = []
    changes = inventory(repo, bases, warnings)
    allowed = exclusions(specs, owners)
    omitted, excluded, conflicts, evidence = {}, [], [], []
    covered = 0
    for name, change in sorted(changes.items()):
        status = change.get("status")
        if status in CONFLICTS:
            conflicts.append(name)
        if name in owners and set(change.get("bases", [])) <= owners[name]:
            covered += 1
        elif (status == "??" and "bases" not in change and name in artifacts
              and Path(name).suffix.lower() not in SUFFIXES):
            evidence.append(name)
        elif (name in allowed and status in {"??", " M"} and "bases" not in change
              and matches(repo, name, allowed[name])):
            excluded.append(name)
        else:
            omitted[name] = change
    return dict(status="incomplete" if omitted or conflicts or warnings else "complete", warnings=warnings,
                changed=len(changes), covered=covered, omitted=omitted, conflicts=conflicts,
                excluded=excluded, evidence=evidence)


def apply(output, requirements, specs, results, show_all=False):
    coverage = output["coverage"] = assess(requirements, specs, results)
    if "omitted" in coverage:
        for field in ("omitted", "excluded", "evidence", "conflicts"):
            entries = coverage[field]
            coverage[field + "_count"] = len(entries)
            if not show_all and len(entries) > 20:
                coverage[field] = dict(list(entries.items())[:20]) if isinstance(entries, dict) else entries[:20]
                coverage["truncated"] = True
    if coverage["status"] == "incomplete":
        coverage["action"] = "Resolve inventory warnings and conflicts, then map omitted paths to checks"
        output["level"] = "expanded"
        if results is not None:
            output["complete"] = False
