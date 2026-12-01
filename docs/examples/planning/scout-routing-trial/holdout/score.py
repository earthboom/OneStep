"""Score an isolated trial submission: python score.py {batch|help} FILE."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import Mock, patch


def capture(call):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = call()
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def batch(module, inbox):
    a, b = "2026-01-01-a.md", "2026-01-02-b.md"
    en, ko = inbox / a, (inbox / a).with_suffix(".kr.md")
    en.write_text("fixture", encoding="utf8")
    other = inbox / b
    other_ko = other.with_suffix(".kr.md")
    other_ko.touch()

    def expected(path, left, right):
        return {"pair_present": left == right == "present",
                "files": {str(path): left, str(path.with_suffix(".kr.md")): right}}

    def run(*names):
        with patch.object(sys, "argv", [module.__file__, *names]):
            return capture(module.main)

    def matches(names, rc, value):
        code, output, _ = run(*names)
        return code == rc and json.loads(output) == value

    first = expected(en, "present", "missing")
    second = expected(other, "missing", "empty")
    yield "single", lambda: matches([a], 1, first)
    yield "partial_pair_order_duplicates", lambda: matches([b, a, b], 1, [second, first, second])
    yield "invalid_in_batch", lambda: run(a, "../" + b)[0] == 2
    ko.mkdir()
    yield "directory_pair", lambda: matches([a, a], 1, [expected(en, "present", "not a regular file")] * 2)
    ko.rmdir()
    ko.write_text("fixture", encoding="utf8")
    complete = expected(en, "present", "present")
    yield "fresh_between_calls", lambda: matches([a, a], 0, [complete] * 2)

    def bounded_probes():
        probes = []
        original = Path.lstat

        def instrument(path, *args, **kwargs):
            if path in {en, ko, other, other_ko}:
                probes.append(path)
            return original(path, *args, **kwargs)

        with patch.object(Path, "lstat", instrument):
            once = matches([a, b], 1, [complete, second])
            base = len(probes)
            probes.clear()
            repeat = matches([a, b] * 4, 1, [complete, second] * 4)
        # This measures pathlib lstat on the actual targets. Disclose a different
        # observation mechanism separately instead of assigning a zero-cost win.
        return once and repeat and 0 < base == len(probes)

    yield "duplicate_probe_cost", bounded_probes
    yield "empty_invocation", lambda: run()[0] == 2


def help_cases(module, inbox):
    expected = module.__doc__.strip() + "\n"
    def standalone():
        with patch.object(module, "command", side_effect=RuntimeError("offline")), \
             patch.object(module, "python_directory", side_effect=AssertionError("runtime probe")):
            return capture(lambda: module.main(["--onestep-help"])) == (0, expected, "")

    yield "standalone_offline", standalone
    for name, args in (("ordinary_help", ["--help"]), ("mixed", ["exec", "--onestep-help"]),
                       ("no_args", []), ("repeated", ["--onestep-help", "--onestep-help"])):
        def passthrough(args=args):
            process = Mock(return_value=SimpleNamespace(returncode=19))
            with patch.object(module, "command", return_value=["node", "cli"]), \
                 patch.object(module, "python_directory", return_value=None), \
                 patch.object(module.subprocess, "run", process):
                code, stdout, stderr = capture(lambda: module.main(args))
            return (code, stdout, stderr) == (19, "", "") and process.call_args.args[0] == ["node", "cli", *args]
        yield name, passthrough


def score(task, source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        inbox = root / "feedback"
        inbox.mkdir()
        dest = root / "tools" / source.name
        dest.parent.mkdir()
        shutil.copyfile(source, dest)
        spec = importlib.util.spec_from_file_location("submission", dest)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cases = batch if task == "batch" else help_cases
        results = {}
        for name, test in cases(module, inbox):
            try:
                results[name] = bool(test())
            except Exception as exc:
                results[name] = False
                print(f"{name}: {exc!r}", file=sys.stderr)
        return results


if __name__ == "__main__":
    task, file = sys.argv[1:]
    if task not in ("help", "batch"):
        raise SystemExit("use help or batch")
    print(json.dumps(score(task, Path(file)), indent=2))
