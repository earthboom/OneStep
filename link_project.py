"""Connect a project to this OneStep checkout. Python 3.8+, standard library."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


CHECKOUT = Path(__file__).resolve().parent
POINTER = ".onestep/checkout.local.json"
PERSONAL = "onestep-local.json"
TEAM_RULES_LINK = re.compile(r"(?<!!)\[[^]\r\n]*\]\([ \t]*(?:\./)?AGENTS\.md[ \t]*\)")
PERSONAL_STARTUP = f"""For each new substantive task in a Git worktree, check its private Git directory
for `{PERSONAL}` (from inside the worktree, `git rev-parse --absolute-git-dir`
returns the directory containing the marker). If present, read the absolute
`checkout` path from that JSON file and follow `agents/vegabond-agent.md` and
`skills/vegabond-scout/SKILL.md` there for this project. Use this personal
checkout for OneStep and preserve the project's own instructions. A missing
marker is normal."""
GEMINI_STARTUP = """For a personally linked worktree, the OneStep SessionStart hook supplies the
live agent and Scout instructions from the checkout selected by onestep-local.json.
Apply that session context alongside this project's own instructions."""
GEMINI_EXTENSION = "onestep-personal"
START = "<!-- onestep:checkout:start -->"
END = "<!-- onestep:checkout:end -->"
RULE = f"""{START}
## OneStep

For substantive work read `{POINTER}` in this project root.
Resolve `checkout` from this root, using `../OneStep` only if the file is absent.
Follow that checkout's `agents/vegabond-agent.md` and
`skills/vegabond-scout/SKILL.md`. Resolve links from their source documents.
Keep the working directory, instructions, sources and private records here.
Use current files. Report the path and access problem if unavailable.
{END}"""

# Exact previous template, used only for conservative bulk migration.
PREVIOUS_RULE = f"""{START}
## OneStep

For each new substantive task, read `{POINTER}` in this project root.
Its `checkout` value locates the OneStep folder. Resolve relative values from
this project root. If the file is absent, use the sibling folder `../OneStep`.
From that checkout read `agents/vegabond-agent.md` and
`skills/vegabond-scout/SKILL.md`, then follow the selected procedures.
Resolve OneStep links in their source documents. Keep the current working
directory, deliverables, project rules and private records in this project.

Consult this project's sources first. For game-specific gaps, search the
checkout's `knowledge/game/index.md`, `knowledge/code/index.md` and
`records/code/index.md` by API symbol, Korean or English term, or symptom.
Read matching evidence before use. For literal candidates use search.py find
with --project, --store and --query (no packages required). With Python and
PyYAML you can run the checkout's `skills/vegabond-knowledge/scripts/search.py`
with `search --project "<resolved checkout>" --query "<term>" --no-cache`.
Use the current files on disk. If the checkout cannot be read, report the
path and access issue so the connection can be repaired.
{END}"""

# Frozen copy of the original ZIP entry for migrating an unedited installation.
ZIP_RULE = """## OneStep

For each new substantive task, read onestep-strategy/agents/vegabond-agent.md
and onestep-strategy/skills/vegabond-scout/SKILL.md relative to this project root.
Use onestep-strategy as the root for paths to OneStep procedures. Resolve
relative Markdown links from their containing document. Read only the procedures
needed for the task. Use this working project's instructions, sources and
stores first. Treat the bundled strategy as reference material. Report any
required checks you cannot perform."""


def read_file(path):
    if path.is_symlink() or path.resolve() != path:
        raise ValueError(f"Cannot update a linked file or directory: {path}")
    if not path.exists():
        return b""
    if not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes()


def merge_rule(data, block=RULE, start=START, end=END):
    text = data.decode("utf-8-sig")
    if "\x00" in text:
        raise ValueError("Project instructions must use UTF-8 for automatic merging.")
    newline = "\r\n" if "\r\n" in text else "\n"
    rule = block.replace("\n", newline)
    if start in text or end in text:
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
            raise ValueError("OneStep markers are incomplete or duplicated. Check the project instructions.")
        first, last = text.index(start), text.index(end) + len(end)
        text = text[:first] + rule + text[last:]
    elif start == START and ZIP_RULE.replace("\n", newline) in text:
        text = text.replace(ZIP_RULE.replace("\n", newline), rule, 1)
    else:
        text += (newline * 2 if text else "") + rule + newline
    return (b"\xef\xbb\xbf" if data.startswith(b"\xef\xbb\xbf") else b"") + text.encode("utf-8")


def verify_checkout():
    for relative in ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md",
                     "knowledge/game/index.md", "knowledge/code/index.md", "records/code/index.md"):
        if not (CHECKOUT / relative).is_file():
            raise ValueError(f"Incomplete OneStep checkout: {CHECKOUT / relative}")


def discovery_files():
    home = Path.home()
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser().resolve()
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude").expanduser().resolve()
    gemini = Path(os.environ.get("GEMINI_CLI_HOME") or home).expanduser().resolve() / ".gemini"
    override = codex / "AGENTS.override.md"
    return [override if read_file(override).strip() else codex / "AGENTS.md",
            claude / "CLAUDE.md", gemini / "GEMINI.md"]


def gemini_extension_files(gemini_dir, interpreter, linker):
    directory = gemini_dir / "extensions" / GEMINI_EXTENSION
    manifest = {"name": GEMINI_EXTENSION, "version": "1.0.0",
                "description": "OneStep personal worktree startup (managed by link_project.py)"}
    # Keep paths as environment values, including spaces and shell metacharacters.
    command = ('& $env:ONESTEP_PYTHON -I $env:ONESTEP_LINKER --gemini-session-start' if os.name == "nt"
               else 'exec "$ONESTEP_PYTHON" -I "$ONESTEP_LINKER" --gemini-session-start')
    hook = {"name": "onestep-personal-start", "type": "command", "command": command,
            "env": {"ONESTEP_PYTHON": str(interpreter), "ONESTEP_LINKER": str(linker)}}
    config = {"hooks": {"SessionStart": [{"hooks": [hook]}]}}
    return {directory / "gemini-extension.json": manifest, directory / "hooks/hooks.json": config}


def gemini_registered(path, text):
    # The registered bootstrap checkout can differ from the worktree's bound checkout.
    block = text.partition(b"<!-- onestep:discovery:start -->")[2].partition(b"<!-- onestep:discovery:end -->")[0]
    if GEMINI_STARTUP.encode() not in block:
        return False
    root = block.partition(b"Local checkout: `")[2].partition(b"`.")[0]
    if not root:
        return False
    linker = Path(root.decode("utf-8")) / "link_project.py"
    hook_path = path.parent / "extensions" / GEMINI_EXTENSION / "hooks/hooks.json"
    try:
        config = json.loads(read_file(hook_path))
        executable = Path(config["hooks"]["SessionStart"][0]["hooks"][0]["env"]["ONESTEP_PYTHON"])
        files = gemini_extension_files(path.parent, executable, linker)
        return (executable.is_absolute() and executable.is_file() and linker.is_absolute() and linker.is_file()
                and all(json.loads(read_file(p)) == data for p, data in files.items()))
    except (IndexError, KeyError, TypeError, ValueError):
        return False


def gemini_personal_checkout(project, git):
    if git.is_file():
        gitfile = os.fsdecode(read_file(git)).rstrip("\r\n")
        if not gitfile.startswith("gitdir: "):
            raise ValueError(f"Invalid Git directory pointer: {git}")
        git = (project / gitfile[len("gitdir: "):]).resolve()
    marker = git / PERSONAL
    if not marker.exists() and not marker.is_symlink():
        return None
    config = json.loads(read_file(marker))
    if not isinstance(config, dict) or set(config) != {"checkout"} or not isinstance(config["checkout"], str):
        raise ValueError("Invalid personal checkout marker.")
    checkout = Path(config["checkout"])
    if not checkout.is_absolute():
        raise ValueError("The personal checkout must be an absolute path.")
    return checkout


def gemini_session_start():
    # Only load the named documents. Never execute code from a project-selected checkout.
    cwd = Path.cwd().resolve()
    for project in (cwd, *cwd.parents):
        git = project / ".git"
        git_root = git.exists() or git.is_symlink()
        checkout = gemini_personal_checkout(project, git) if git_root else None
        entry = project / "GEMINI.md"
        instructions = ""
        if entry.is_file() and not entry.is_symlink():
            instructions = read_file(entry).decode("utf-8-sig", errors="surrogateescape")
        if checkout is not None:
            break
        lines = instructions.splitlines()
        if START in lines:
            if lines.count(START) != 1 or lines.count(END) != 1 or lines.index(START) > lines.index(END):
                raise ValueError(f"Invalid OneStep shared instruction block: {entry}")
            pointer = project / POINTER
            checkout = shared_checkout(project, pointer, read_file(pointer))
            break
        if git_root:
            return {}
    else:
        return {}

    sections = [f"OneStep instructions for {project}. Read from {checkout}. Preserve the project's own instructions."]
    if TEAM_RULES_LINK.search(instructions):
        team_file = project / "AGENTS.md"
        try:
            team_rules = read_file(team_file).decode("utf-8-sig")
            if team_rules.strip():
                sections.append(f"## Project instructions from AGENTS.md\n\n{team_rules}")
        except (OSError, ValueError) as error:
            sections.append(f"Could not load project instructions from {team_file}: {error}")
    for name in ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md"):
        content = read_file(checkout / name).decode("utf-8-sig")
        if not content.strip():
            raise ValueError(f"Missing or empty OneStep instruction: {checkout / name}")
        sections.append(f"## {name}\n\n{content}")
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n\n".join(sections)}}


def register(check):
    verify_checkout()
    paths = discovery_files()
    start, end = "<!-- onestep:discovery:start -->", "<!-- onestep:discovery:end -->"
    block = f"""{start}
## OneStep requests

Local checkout: `{CHECKOUT.as_posix()}`.

{PERSONAL_STARTUP}

When the user explicitly asks:

- **Connect this project** ("OneStep 연결해줘", "link this project to OneStep"):
  run this checkout's `link_project.py` with Python 3.8+ and the current working
  project's root as its argument. Add `--local` for personal use ("개인용으로
  연결") or when project rules protect team instructions. If the scope is
  unspecified and `git -C "<project-root>" ls-files -- AGENTS.md CLAUDE.md GEMINI.md AGENTS.override.md`
  lists team files, use `--local`. Use the shared setup for an authorized team
  installation. Run the linker again with the project root and `--check`.
  On success, read the shared `agents/vegabond-agent.md` and
  `skills/vegabond-scout/SKILL.md` now and apply them to the requested work.
- **Use OneStep for this task** ("이번 작업에 OneStep 써줘"): read those two
  files from the project's configured checkout if present, otherwise from the
  checkout above. Apply them in this session without changing project setup.

Keep the target project as the working directory. A question about OneStep
alone does not request setup. If checkout access or project writes are denied,
report the specific path and permission needed.
{end}"""
    changes = []
    for path in paths:
        before = read_file(path)
        instructions = block.replace(PERSONAL_STARTUP, GEMINI_STARTUP) if path == paths[-1] else block
        after = merge_rule(before, instructions, start, end)
        if before != after:
            changes.append((path, before, after))
    files = gemini_extension_files(paths[-1].parent, sys.executable, CHECKOUT / "link_project.py")
    manifest = next(iter(files))
    if manifest.parent.exists() and json.loads(read_file(manifest) or b"null") != files[manifest]:
        raise ValueError(f"Existing Gemini extension is not managed by OneStep: {manifest.parent}")
    for path, data in files.items():
        before = read_file(path)
        after = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        if before != after:
            changes.append((path, before, after))
    if check and changes:
        raise ValueError("Run link_project.py --register to refresh discovery instructions: " + ", ".join(str(p) for p, _, _ in changes))
    for path, before, after in changes:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            staged = Path(stream.name)
        try:
            staged.write_bytes(after)
            if read_file(path) != before:
                raise ValueError(f"Instructions changed during registration: {path}. Retry.")
            if path.exists():
                shutil.copymode(path, staged)
            os.replace(staged, path)
        finally:
            if staged.exists():
                staged.unlink()
    print(f"OneStep discovery: {CHECKOUT} ({len(changes)} files updated)")
    for path in paths:
        print(path)


def personal_marker(project, required):
    git = project / ".git"
    if not required and git.is_dir():
        return git / PERSONAL
    if not required and not git.is_file():
        return None
    try:
        result = subprocess.run(["git", "--git-dir", str(git), "rev-parse", "--absolute-git-dir"],
                                cwd=project, capture_output=True)
    except FileNotFoundError:
        raise ValueError("Git is required to locate the worktree's private directory. Check Git on PATH.")
    if result.returncode:
        raise ValueError("Cannot locate the private Git directory. Use a valid Git worktree root.")
    return Path(os.fsdecode(result.stdout.rstrip(b"\r\n"))).resolve() / PERSONAL


def shared_checkout(project, pointer, data):
    if not pointer.exists():
        return (project / "../OneStep").resolve()
    config = json.loads(data.decode("utf-8-sig"))
    if not isinstance(config, dict) or set(config) != {"checkout"} or not isinstance(config["checkout"], str) or not config["checkout"].strip():
        raise ValueError(f"Invalid checkout pointer: {pointer}")
    return (project / config["checkout"]).resolve()


def connect_personally(project, marker, check):
    for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "AGENTS.override.md"):
        existing = read_file(project / name).replace(b"\r\n", b"\n")
        if ZIP_RULE.encode() in existing:
            raise ValueError(f"{name} already selects the portable OneStep kit. Resolve the conflicting setup first.")
        if START.encode() in existing:
            pointer = project / POINTER
            if shared_checkout(project, pointer, read_file(pointer)) != CHECKOUT:
                raise ValueError(f"{name} selects a different shared checkout. Personal setup would give conflicting instructions.")
    hosts, missing = [], []
    for host, path in zip(("Codex", "Claude Code", "Gemini CLI"), discovery_files()):
        text = read_file(path).replace(b"\r\n", b"\n")
        if (gemini_registered(path, text) if host == "Gemini CLI" else PERSONAL_STARTUP.encode() in text):
            hosts.append(host)
        else:
            missing.append(host)
    if not hosts:
        raise ValueError("Run link_project.py --register to enable personal links in new sessions.")
    coverage = "Registered hosts: " + ", ".join(hosts)
    if missing:
        coverage += ". Missing startup rule: " + ", ".join(missing)
    before = read_file(marker)
    after = (json.dumps({"checkout": CHECKOUT.as_posix()}, ensure_ascii=False) + "\n").encode("utf-8")
    if check:
        if not before or json.loads(before.decode("utf-8-sig")) != {"checkout": CHECKOUT.as_posix()}:
            raise ValueError("Personal connection differs. Rerun link_project.py with the project and --local.")
        print(f"Personal connection verified: {marker} -> {CHECKOUT}. {coverage}")
        return
    if before != after:
        with tempfile.NamedTemporaryFile(dir=marker.parent, delete=False) as out:
            staged = Path(out.name)
        try:
            staged.write_bytes(after)
            if read_file(marker) != before:
                raise ValueError(f"Personal connection changed during setup: {marker}. Retry.")
            os.replace(staged, marker)
        finally:
            if staged.exists():
                staged.unlink()
    print(f"Personal connection: {marker} -> {CHECKOUT} ({int(before != after)} files updated). {coverage}")


def connect(project, check, local=False):
    project = project.resolve(strict=True)
    if not project.is_dir() or project == CHECKOUT or CHECKOUT in project.parents:
        raise ValueError("Choose a working project separate from the OneStep checkout.")
    verify_checkout()

    marker = personal_marker(project, local)
    if local or (marker is not None and (marker.exists() or marker.is_symlink())):
        connect_personally(project, marker, check)
        return

    override = project / "AGENTS.override.md"
    entry_files = ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]
    if read_file(override).strip():
        entry_files.append(override.name)
    changes = []
    for name in entry_files:
        path = project / name
        original = read_file(path)
        updated = merge_rule(original)
        if original != updated:
            changes.append((path, original, updated))

    pointer = project / POINTER
    prior_pointer = read_file(pointer)
    bound = shared_checkout(project, pointer, prior_pointer)
    if check:
        if changes or bound != CHECKOUT or not bound.is_dir():
            raise ValueError("Connection differs from this checkout. Rerun the same command without --check.")
        print(f"Connected: {project} -> {bound}")
        return

    try:
        location = Path(os.path.relpath(CHECKOUT, project)).as_posix()
    except ValueError:  # Different Windows drives.
        location = CHECKOUT.as_posix()
    binding = (json.dumps({"checkout": location}, ensure_ascii=False) + "\n").encode("utf-8")
    ignore = pointer.parent / ".gitignore"
    ignored = read_file(ignore)
    if b"/checkout.local.json" not in ignored.splitlines():
        changes.insert(0, (ignore, ignored, ignored + (b"\n" if ignored else b"") + b"/checkout.local.json\n"))
    if prior_pointer != binding:
        changes.append((pointer, prior_pointer, binding))
    # Preflight all inputs first. Replace one file atomically and retry safely if interrupted.
    if changes:
        pointer.parent.mkdir(exist_ok=True)
        replace_files(project, changes)
    print(f"Connected: {project} -> {CHECKOUT} ({len(changes)} files updated)")


def replace_files(project, changes):
    """Only replace the exact bytes checked in preflight."""
    with tempfile.TemporaryDirectory(dir=project) as scratch:
        for index, (path, before, after) in enumerate(changes):
            if read_file(path) != before:
                raise ValueError(f"File changed during setup. Rerun after checking {path}.")
            staged = Path(scratch) / str(index)
            staged.write_bytes(after)
            if path.exists():
                shutil.copymode(path, staged)
            os.replace(staged, path)


ENTRY_FILES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "AGENTS.override.md")
MODES = ("shared", "personal", "direct", "junction")


def registry_path():
    return Path(os.environ.get("ONESTEP_HOME") or Path.home() / ".onestep").expanduser().absolute() / "projects.json"


def registered():
    path = registry_path()
    raw = read_file(path)
    data = json.loads(raw.decode("utf-8")) if path.exists() else {}
    if not isinstance(data, dict) or any(not Path(k).is_absolute() or v not in MODES
                                         for k, v in data.items()):
        raise ValueError(f"Invalid project list: {path}")
    return raw, data


def remember(project, mode):
    path = registry_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    before, projects = registered()
    projects[str(project)] = mode
    after = (json.dumps(projects, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    if before == after:
        return
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / "projects.json"
        staged.write_bytes(after)
        if read_file(path) != before:
            raise ValueError(f"Project list changed, retry: {path}")
        os.replace(staged, path)


def inspect_link(project, expected=None, update=False):
    if not project.is_dir() or project.resolve() != project or project == CHECKOUT or CHECKOUT in project.parents:
        raise ValueError("Missing, relocated or invalid project root")
    marker = personal_marker(project, False)
    personal = marker and (marker.exists() or marker.is_symlink())
    originals = {name: read_file(project / name) for name in ENTRY_FILES}
    docs = {name: raw.decode("utf-8-sig").replace("\r\n", "\n")
            for name, raw in originals.items()}
    shared = any(START in t or END in t for t in docs.values())
    mode = "personal" if personal else "shared" if shared else "direct"
    if mode == "direct":
        t = docs["AGENTS.override.md"].strip() or docs["AGENTS.md"]
        for rel in ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md"):
            refs = re.findall(r'[\x60(]([^\x60()\r\n]*?' + re.escape(rel) + r')[\x60)]', t)
            if not refs or any((project / ref).resolve() != CHECKOUT / rel for ref in refs):
                raise ValueError(f"Missing or conflicting direct reference to {rel}")
        links = [project / ".agents" / name for name in ("agents", "skills")]
        if any(link.resolve() != link for link in links):
            if not all(link.resolve() == CHECKOUT / link.name for link in links):
                raise ValueError("Incomplete or conflicting .agents links")
            mode = "junction"
    if expected and mode != expected:
        raise ValueError(f"Connection type changed to {mode}. Review before tracking again.")
    if personal:
        # The existing personal setup supports a co-located team link. Keep it read-only.
        connect(project, True, True)
    changes = []
    for name, t in docs.items():
        if ZIP_RULE in t or re.search(r'vegabond-(create|revise|research)\b|create/revise/research|single/staged', t):
            raise ValueError(f"{name} contains portable or retired instructions. Review manually.")
        if not shared or (name == "AGENTS.override.md" and not t.strip()):
            continue
        if t.count(START) != 1 or t.count(END) != 1 or t.index(START) > t.index(END):
            raise ValueError(f"Missing or invalid managed block in {name}")
        current = t[t.index(START):t.index(END) + len(END)]
        if current not in (RULE, PREVIOUS_RULE):
            raise ValueError(f"Custom managed block in {name}. Review manually.")
        if current == PREVIOUS_RULE:
            before = originals[name]
            changes.append((project / name, before, merge_rule(before)))
    if mode == "shared":
        pointer = project / POINTER
        if shared_checkout(project, pointer, read_file(pointer)) != CHECKOUT:
            raise ValueError("Shared checkout differs")
        if changes and update:
            replace_files(project, changes)
            return inspect_link(project, mode)
    elif changes:
        raise ValueError("Team block needs a separate shared update. Personal connection is read-only.")
    return mode, "outdated" if changes else "current"


def manage(args):
    if args.list:
        print(json.dumps(registered()[1], ensure_ascii=True, indent=2))
        return 0
    verify_checkout()
    if args.track:
        project = args.track.resolve(strict=True)
        mode, status = inspect_link(project)
        remember(project, mode)
        print(f"{mode} {status} {project}")
        return 0
    failed = False
    if args.doctor:
        import importlib.util
        print(f"Python {sys.version.split()[0]} | registry {registry_path()}")
        print("Ranked search requires Python 3.9+ and PyYAML. PyYAML detected:",
              importlib.util.find_spec("yaml") is not None)
        for host, path in zip(("Codex", "Claude Code", "Gemini CLI"), discovery_files()):
            text = read_file(path).replace(b"\r\n", b"\n")
            ok = gemini_registered(path, text) if host == "Gemini CLI" else PERSONAL_STARTUP.encode() in text
            print(host, "registered" if ok else "not registered", path)
    projects = registered()[1]
    if not projects:
        print("No tracked projects. Use --track with an existing linked root.")
    for path, expected in projects.items():
        try:
            mode, status = inspect_link(Path(path), expected, args.update_all)
            failed |= status != "current"
            print(f"{mode} {status} {path}")
        except (OSError, ValueError, RuntimeError) as exc:
            failed = True
            print(f"{expected} error {path}: {exc}")
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("project", nargs="?", type=Path, help="Existing game, writing or other working project")
    target.add_argument("--register", action="store_true",
                        help="Make this checkout discoverable on request in local Codex, Claude Code and Gemini CLI sessions")
    target.add_argument("--gemini-session-start", action="store_true", help=argparse.SUPPRESS)
    target.add_argument("--track", type=Path, help="Register a verified existing connection without editing it")
    target.add_argument("--list", action="store_true", help="List machine-local connections")
    target.add_argument("--doctor", action="store_true", help="Inspect registration, runtime and known projects")
    target.add_argument("--check-all", action="store_true", help="Validate all known links without writing")
    target.add_argument("--update-all", action="store_true", help="Refresh only recognized shared templates")
    parser.add_argument("--check", action="store_true", help="Verify the connection without writing")
    parser.add_argument("--local", action="store_true", help="Use a personal binding in this Git worktree")
    args = parser.parse_args()
    try:
        if args.list or args.doctor or args.track or args.check_all or args.update_all:
            if args.check or args.local:
                parser.error("--check and --local do not apply to project management")
            sys.exit(manage(args))
        if args.gemini_session_start:
            print(json.dumps(gemini_session_start(), ensure_ascii=True))
        elif args.register:
            if args.local:
                parser.error("--local takes a project path; use --register separately")
            register(args.check)
        else:
            connect(args.project, args.check, args.local)
            if not args.check:
                project = args.project.resolve()
                marker = personal_marker(project, False)
                remember(project, "personal" if marker and marker.is_file() else "shared")
    except (OSError, ValueError) as error:
        parser.exit(1, f"OneStep: {error}\n")
