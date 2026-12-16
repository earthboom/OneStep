"""Hidden behavioral probes. Only run reviewed submissions in an isolated sandbox."""
import copy
import json
from pathlib import Path
import sys


def dispatch(fn):
    def rejects(items, capacity):
        try:
            fn(items, capacity)
        except ValueError:
            return True
        return False

    def ordinary():
        rows = [("c", 1), ("a", 3), ("b", 3)]
        original = copy.deepcopy(rows)
        return (fn(rows, 5) == [["c", "a"], ["b"]] and rows == original
                and fn([], 5) == [])

    def boundary():
        return fn([("z", 2), ("a", 3), ("c", 5), ("d", 1)], 5) == [
            ["z", "a"], ["c"], ["d"]]

    def oversize():
        return fn([("a", 2), ("b", 6), ("c", 7), ("d", 3), ("e", 1)], 4) == [
            ["a"], ["b"], ["c"], ["d", "e"]]

    def replay():
        items = [("x", 8), ("x", 1), ("a", 2), ("b", 2), ("a", 4), ("y", 3)]
        return fn(iter(items), 5) == [["x"], ["a", "b"], ["y"]]

    def invalid():
        return all(rejects([], n) and rejects([("a", n)], 5)
                   and rejects([("z", 5), ("z", n)], 4)
                   for n in (True, False, -1, 0, 2.0, "3", None))

    return [ordinary, boundary, oversize, replay, invalid]


def snapshot(fn):
    def unordered():
        rows = [("n", 9, "now"), ("x", 1, 4), ("n", 7, "old"), ("x", 3, 9)]
        return fn(rows) == {"n": "now", "x": 9} and fn([]) == {}

    def tombstone():
        return fn([("b", 9, None), ("a", 1, 5), ("a", 5, None),
                   ("b", 2, 1), ("a", 2, 7)]) == {}

    def ties():
        return fn([("a", 1, 1), ("a", 1, 2), ("b", 2, None), ("b", 2, 3),
                   ("c", 1, 4), ("c", 1, None), ("d", 4, None), ("d", 6, 9)]) == {
                       "a": 2, "b": 3, "d": 9}

    def falsy():
        return all((lambda d: "x" in d and d["x"] == v and type(d["x"]) is type(v))(
            fn([("x", 1, 12), ("x", 2, v)])) for v in (0, False, "", [], [1, 2]))

    def iterator():
        rows = [("a", -5, 1), ("a", -7, 2), ("z", -10, [])]
        original = copy.deepcopy(rows)
        result = fn(iter(rows))
        return type(result) is dict and result == {"a": 1, "z": []} and rows == original

    return [unordered, tombstone, ties, falsy, iterator]


def check(case, source):
    tests, name = {"dispatch": (dispatch, "batches"), "snapshot": (snapshot, "latest")}[case]
    namespace = {"__name__": "submission"}
    try:
        exec(compile(source, "submission.py", "exec"), namespace)
        checks = tests(namespace[name])
    except (SyntaxError, KeyError, ImportError, NameError):
        return [0] * 5
    result = []
    for test in checks:
        try:
            result.append(int(test() is True))
        except Exception:
            result.append(0)
    return result


if __name__ == "__main__":
    print(json.dumps(check(sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8"))))
