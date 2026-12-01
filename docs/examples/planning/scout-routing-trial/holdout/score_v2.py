"""Keep the v1 functional checks. Measure repeated metadata probes at os level."""

from collections import Counter
from contextlib import ExitStack
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

import score as v1


def measure(source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        inbox, scripts = root / "feedback", root / "tools"
        inbox.mkdir()
        scripts.mkdir()
        dest = scripts / source.name
        shutil.copyfile(source, dest)
        names = ["2026-01-01-a.md", "2026-01-02-b.md"]
        expected = []
        targets = set()
        for i, name in enumerate(names):
            en = inbox / name
            ko = en.with_suffix(".kr.md")
            en.write_bytes(b"fixture")
            if i == 0:
                ko.touch()
            expected.append({"pair_present": False, "files": {
                str(en): "present", str(ko): "empty" if i == 0 else "missing"}})
            targets.update(os.path.normcase(str(p)) for p in (en, ko))

        counts = Counter()

        def instrument(original):
            def observed(path, *args, **kwargs):
                if isinstance(path, (str, bytes, os.PathLike)):
                    key = os.path.normcase(os.path.abspath(os.fsdecode(path)))
                    if key in targets:
                        counts[key] += 1
                return original(path, *args, **kwargs)
            return observed

        with ExitStack() as scope:
            for api in ("stat", "lstat"):
                scope.enter_context(patch.object(os, api, instrument(getattr(os, api))))
            spec = importlib.util.spec_from_file_location("submitted_v2", dest)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            observations = []
            for copies in (1, 4):
                counts.clear()
                with patch.object(sys, "argv", [str(dest), *(names * copies)]):
                    rc, output, _ = v1.capture(module.main)
                try:
                    actual = json.loads(output)
                except json.JSONDecodeError:
                    actual = None
                if rc != 1 or actual != expected * copies:
                    return {"status": "fail", "reason": "incorrect output"}
                observations.append(counts.copy())
        once, repeated = observations
        if set(once) != targets or set(repeated) != targets:
            state = "unmeasured"
        else:
            state = "pass" if repeated == once else "fail"
        return {"status": state, "single_pass_probes": sum(once.values()),
                "repeated_probes": sum(repeated.values())}


def score(source):
    checks = v1.score("batch", source)
    del checks["duplicate_probe_cost"]
    return {"functional": checks, "duplicate_probe_cost": measure(source)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("batch", "help"))
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    result = score(args.file) if args.task == "batch" else v1.score("help", args.file)
    print(json.dumps(result, indent=2))
