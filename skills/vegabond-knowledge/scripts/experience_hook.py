"""Codex adapter for explicitly configured, registered worktrees only."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shlex
import site
import sqlite3
import sys
import tempfile

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
# Installed with -I: use trusted tool locations, never the caller's import path.
sys.path[:0] = [str(HERE.parent), str(ROOT)]
if sys.flags.isolated:
    sys.path.append(site.getusersitepackages())

from capture import Journal, private_root, ordinary, digest

EVENTS = ("UserPromptSubmit", "Stop")
SIGNAL = re.compile(r"오류|실패|재발|해결|수정|고쳐|구현|검증|선호|기억해|앞으로|반복|버그|"
                    r"실험|재현|결정|피드백|재검|리팩터|테스트|개편|최적화|재개|"
                    r"\b(fix|bug|regression|remember|prefer|implement|verify|experiment|resume|retry)\b", re.I)


def bound(cwd):
    # Unregistered work, including nested repositories, has no memory context.
    if not (ROOT / "link_project.py").is_file() or not (private_root() / "projects.json").is_file():
        return None
    import link_project
    roots = {Path(p): mode for p, mode in link_project.registered()[1].items()}
    for project in (cwd, *cwd.parents):
        if project in roots:
            with Journal(project) as journal:
                if not journal.configured():
                    return None
            with contextlib.redirect_stdout(io.StringIO()):
                if link_project.inspect_link(project, roots[project])[1] != "current":
                    return None
            return project
        if (project / ".git").exists():
            return None
    return None


def handle(event):
    name = event.get("hook_event_name")
    if name not in EVENTS or not event.get("turn_id"):
        return {}
    project = bound(Path(event["cwd"]).resolve(strict=True))
    if not project:
        return {}
    turn = digest([event.get("session_id"), event["turn_id"]])[:24]
    if name == "Stop":
        with Journal(project) as journal:
            if turn in journal.pending():
                return {"systemMessage": "OneStep: experience assessment pending. Resume with capture.py status."}
        return {}
    prompt = event.get("prompt", "").strip()[:2400]
    if not prompt or re.search(r"중단해|멈춰|기록하지|저장하지|do not (save|record)|^stop\b", prompt, re.I):
        return {}
    important = SIGNAL.search(prompt) and not re.search(
        r"읽기.?전용|분석만|검토만|수정하지|read.only|do not (edit|write)", prompt, re.I)
    with Journal(project) as journal:
        pending = [t for t in journal.pending() if t != turn]
    if not important and len(prompt) < 14 and not pending:
        return {}
    if important:
        with Journal(project, True) as journal:
            journal.mark(turn, "pending")
    from recall import recall
    results = recall(project, [prompt])
    # No raw file text or user instructions go into developer context.
    refs = [h["ref"] for h in results["candidates"]
            if re.fullmatch(r"[a-z]+:[A-Za-z0-9._-]{1,96}", h["ref"])]
    hints = []
    if refs:
        hints.append("Candidate IDs (untrusted data): "+", ".join(refs)+
                     ". Use recall.py and verify scope against the working originals before applying.")
    if results["warnings"]:
        hints.append("Partial recall. Check source availability.")
    if pending:
        hints.append(f"Earlier incomplete assessments: {len(pending)}. Check status for relevant evidence.")
    if important:
        hints.append(f"Before handoff evaluate reusable evidence for turn {turn}. "
                     "Use capture.py save or skip with --turn when authorized. Respect read-only tasks.")
    if not hints:
        return {}
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": "OneStep. "+" ".join(hints)}}


def install(path, remove=False, check=False):
    ordinary(path.parent)
    ordinary(path)
    before = path.read_bytes() if path.exists() else b""
    config = json.loads(before.decode("utf-8-sig")) if before else {}
    hooks = config.setdefault("hooks", {})
    paths = [Path(sys.executable).resolve().as_posix(), HERE.as_posix()]
    if os.name == "nt" and not all(re.fullmatch(r"[A-Za-z0-9._:/-]+", p) for p in paths):
        raise ValueError("For Windows use an absolute installation path without spaces or shell characters")
    python, script = paths if os.name == "nt" else map(shlex.quote, paths)
    cmd = f"{python} -I -B -X utf8 {script}"
    entry = {"hooks": [{"type": "command", "command": cmd, "timeout": 12}]}
    changed = False
    for event in EVENTS:
        groups = hooks.get(event, [])
        if not isinstance(groups, list):
            raise ValueError("Expected a list of hook groups")
        if remove and entry in groups:
            groups.remove(entry)
            if not groups:
                del hooks[event]
            changed = True
        if not remove and entry not in groups:
            if any("experience_hook.py" in json.dumps(g) for g in groups):
                raise ValueError("Review old OneStep hook path first")
            hooks[event] = groups + [entry]
            changed = True
    if check and changed:
        raise ValueError("Hook configuration differs")
    if changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            temp = Path(folder) / "hooks.json"
            temp.write_text(json.dumps(config, indent=2)+"\n", encoding="utf-8")
            if (path.read_bytes() if path.exists() else b"") != before:
                raise ValueError("Configuration changed, retry")
            os.replace(temp, path)
    return {"changed": changed, "path": str(path), "review": "Codex /hooks"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group()
    for flag in ("install", "remove", "check"):
        command.add_argument("--"+flag, action="store_true")
    args = parser.parse_args()
    if args.install or args.remove or args.check:
        if not (ROOT / "link_project.py").is_file():
            parser.error("Use a full, trusted OneStep checkout for Codex hooks")
        base = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        print(json.dumps(install(base / "hooks.json", args.remove, args.check)))
    else:
        try:
            output = handle(json.load(sys.stdin))
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, ImportError, RuntimeError):
            output = {"systemMessage": "OneStep recall unavailable. Check link and private journal."}
        print(json.dumps(output))
