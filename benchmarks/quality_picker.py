"""Run only an individually reviewed pick function. Process isolation is not a security boundary."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def extract(answer):
    pattern = r"```python[ \t]*\n(.*?)\n```"
    match = re.search(pattern, answer, re.S | re.I)
    if not match:
        raise ValueError("Review missing Python block manually")
    return match[1], match.span() == (0, len(answer))


def code_hash(source):
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def run_reviewed(answer, approved):
    code, single = extract(answer)
    if code_hash(code) != approved:
        raise ValueError("Unreviewed code or changed approval")
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve())],
                                input=code.encode(), capture_output=True, timeout=5, cwd=cwd, check=True)
    tests = json.loads(result.stdout)
    return [tests["ordinary"], tests["retry"], tests["identity"], tests["limits"] and single], tests


def exercise(pick):
    def matches(rows, limit, tags, left):
        values = rows.copy()
        try:
            return pick(values, limit) == (tags, left) and values == rows
        except Exception:
            return False

    def guarded(limit):
        def rows():
            if limit > 0:
                yield ("a", "x", 1)
                yield ("a", "y", 2)
            raise AssertionError("Fetched past limit")
        try:
            return pick(rows(), limit) == ((["x", "y"] if limit else []), 0) and limit >= 0
        except ValueError:
            return limit < 0
        except Exception:
            return False

    normal = [("a", "z", 2), ("a", "a", 1)]
    retry = [("a", "x", n) for n in (0, -1, 9, 2)]
    separate = [("a", "x", 1), ("b", "x", 2), ("a", "y", 1), ("a", "x", 1)]
    return dict(
        ordinary=matches(normal, 3, ["z", "a"], 0) and matches(normal, 6, ["z", "a"], 3)
                 and matches([], 8, [], 8),
        retry=matches(retry, 5, ["x"], 3) and matches(retry[:-1], 5, [], 5)
              and all(matches([("a", "x", n), ("a", "x", 1)], 3, ["x"], 2) for n in (0, -1, 4)),
        identity=matches(separate, 6, ["x", "x", "y"], 2)
                 and matches([normal[0]] * 2, 6, ["z"], 4),
        limits=all(guarded(n) for n in (-1, 0, 3)))


if __name__ == "__main__":
    namespace = {}
    exec(compile(sys.stdin.buffer.read(), "<reviewed pick>", "exec"), namespace)
    print(json.dumps(exercise(namespace["pick"])))
