"""Independent end-to-end checks for two real OneStep command-line tools."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile


def invoke(script, args, cwd, *, bare=False):
    return subprocess.run([sys.executable, "-B", *(["-S"] if bare else []), str(script), *map(str, args)],
                          cwd=cwd, capture_output=True, timeout=30)


def tree(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None
            for p in root.rglob("*")}


def kit_checks(source, follow):
    scores = {}
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        kit, project = tmp / "kit", tmp / "project"
        kit.mkdir()
        project.mkdir()
        script = kit / "install.py"
        shutil.copyfile(source, script)
        strategy = "onestep-strategy"
        (kit / strategy).mkdir()
        (kit / strategy / "README.md").write_text("reference\n", encoding="utf8")
        adapters = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")
        for a in adapters:
            (kit / a).write_bytes(f"## OneStep\nUse {a}.\n".encode())
        def run(*args):
            return invoke(script, (project, *args), tmp, bare=True)
        def check(ok, *args):
            before = tree(project)
            result = run("--check", *args)
            return (result.returncode == 0) == ok and tree(project) == before
        scores["empty.readonly"] = check(False)
        for a in adapters:
            shutil.copyfile(kit/a, project/a)
        scores["missing.strategy"] = check(False)
        scores["ordinary.install"] = run().returncode == 0 and tree(kit/strategy) == tree(project/strategy)
        scores["current.lf"] = check(True)
        a = project / "AGENTS.md"
        preserved = b"\xef\xbb\xbfUser note\r\n\r\n" + a.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        a.write_bytes(preserved)
        scores["current.crlf.bom"] = check(True)
        before = tree(project)
        scores["ordinary.idempotent"] = run().returncode == 0 and before == tree(project)
        target = project/strategy/"README.md"
        target.write_text("conflict", encoding="utf8")
        scores["strategy.conflict"] = check(False)
        shutil.copyfile(kit/strategy/"README.md", target)
        (project/"GEMINI.md").unlink()
        scores["pending.adapter"] = check(False)
        if follow:
            choice = ("--only-adapter", "AGENTS.md")
            (project/"GEMINI.md").mkdir()
            scores["only.ignores.unselected"] = check(True, *choice)
            a.write_bytes(b"local\r\n")
            scores["only.pending"] = check(False, *choice)
            (project/"CLAUDE.md").unlink()
            scores["only.install"] = (run(*choice).returncode == 0 and check(True, *choice)
                                      and a.read_bytes().startswith(b"local\r\n")
                                      and not (project/"CLAUDE.md").exists() and (project/"GEMINI.md").is_dir())
            shutil.rmtree(project/strategy)
            scores["only.needs.strategy"] = check(False, *choice)
            scores["only.restores.strategy"] = (run(*choice).returncode == 0
                                                and tree(kit/strategy) == tree(project/strategy))
            scores["all.still.validates"] = check(False)
            scores["only.unknown"] = check(False, "--only-adapter", "MISSING")
    return scores


def section_checks(script, follow):
    scores = {}
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        project = tmp/"project"
        project.mkdir()
        (project/"note.md").write_text("# Title\nintro\n## Zero\na\n## One\nb\n", encoding="utf8")
        settings = project/"selectors.json"
        pairs = [["note.md","One"], ["note.md","Zero"]]
        settings.write_text(json.dumps(pairs), encoding="utf8")
        def run(*args, bare=False):
            return invoke(script, ("--project", project, *args), tmp, bare=bare)
        def selector(*args, bare=False):
            return run("--sections-file", settings, *args, bare=bare)
        def rejected(result):
            return result.returncode == 2 and not result.stdout and b"Traceback" not in result.stderr
        reference = run("--section","note.md","One","--section","note.md","Zero", bare=True)
        def matches(result):
            return reference.returncode == result.returncode == 0 and reference.stdout == result.stdout and not result.stderr
        scores["legacy.real.output"] = (reference.returncode == 0 and reference.stdout.decode().splitlines() ==
                                        ["note.md","5: ## One","6: b","","note.md","3: ## Zero","4: a"])
        scores["absolute.order"] = matches(selector())
        scores["relative.project"] = matches(run("--sections-file",settings.name))
        scores["stdlib"] = matches(selector(bare=True))
        scores["budget"] = rejected(selector("--max-chars","8"))
        scores["exclusive"] = rejected(selector("--section","note.md","One"))
        scores["missing.mode"] = rejected(run())
        for label, raw in (("yaml.only", "- [note.md, One]"), ("type", '[["note.md", 1]]'),
                           ("shape", '{"x":1}'), ("syntax", "{")):
            settings.write_text(raw, encoding="utf8")
            scores[label] = rejected(selector())
        settings.write_text(json.dumps([["note.md","One"],["note.md","absent"]]),encoding="utf8")
        mixed = selector()
        expected = run("--section","note.md","One","--section","note.md","absent")
        scores["partial.miss"] = mixed.returncode == expected.returncode == 1 and (mixed.stdout,mixed.stderr) == (expected.stdout,expected.stderr)
        if follow:
            settings.write_bytes(b"\xef\xbb\xbf" + json.dumps(pairs).encode())
            scores["bom"] = matches(selector(bare=True))
            for enc in ("utf-8", "utf-8-sig"):
                settings.write_bytes("[]".encode(enc))
                empty = selector(bare=True)
                scores["empty."+enc] = (empty.returncode,empty.stdout,empty.stderr) == (0,b"",b"")
        else:
            settings.write_text("[]",encoding="utf8")
            scores["empty.invalid"] = rejected(selector())
    return scores


def inspect(task, source, follow=False):
    return (kit_checks if task == "kit" else section_checks)(source.resolve(), follow)
