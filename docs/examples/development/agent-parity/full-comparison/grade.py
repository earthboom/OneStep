"""Grade a candidate directory in a fresh interpreter; do not copy into worker projects."""
import json
from pathlib import Path
import sys


def check_rota(test):
    from dial import span
    from inspection import visit
    from rota import paint

    test("legacy.closed", lambda: (span(4, 4), visit(3, 5)), ([4], (3, 4, 5)))
    test("legacy.wrap", lambda: visit(1438, 1), (1438, 1439, 0, 1))
    test("feature.empty", lambda: paint([("n", 0, 0)]), [])
    test("feature.priority", lambda: paint([("x", 3, 6), ("y", 1, 8)]),
         [(1, 3, "y"), (3, 6, "x"), (6, 8, "y")])
    test("feature.wrap", lambda: paint([("", 1438, 2), ("b", 1, 3)]),
         [(0, 2, ""), (2, 3, "b"), (1438, 1440, "")])
    rows = [("p", 5, 7), ("p", 3, 5), ("p", 8, 9)]
    test("feature.merge", lambda: (paint(rows), rows.copy()),
         ([(3, 7, "p"), (8, 9, "p")], [("p", 5, 7), ("p", 3, 5), ("p", 8, 9)]))


def check_layers(test):
    import layer
    from theme import preview

    def old():
        base, custom = {"a": 1}, {"a": None, "b": 0}
        out = preview(base, custom)
        out["x"] = 9
        return out, base, custom
    test("legacy.inherit", old, ({"a": 1, "b": 0, "x": 9}, {"a": 1}, {"a": None, "b": 0}))
    test("legacy.fresh", lambda: layer.overlay({}, {"x": None, "y": ""}), {"y": ""})

    def edit():
        d = {"a": None, "z": 5}
        edits = [("remove", "a"), ("set", "b", None), ("set", "b", 0), ("remove", "z")]
        token = layer.patch(d, edits)
        after = d.copy()
        layer.undo(d, token)
        return after, d, edits
    test("feature.presence", edit, ({"b": 0}, {"a": None, "z": 5},
         [("remove", "a"), ("set", "b", None), ("set", "b", 0), ("remove", "z")]))

    def diverged():
        d = {"x": 1, "k": 8}
        token = layer.patch(d, [("remove", "x"), ("set", "k", None), ("set", "a", 7)])
        d["x"] = None
        del d["k"]
        d["new"] = 4
        layer.undo(d, token)
        return d
    test("feature.diverged", diverged, {"x": None, "new": 4})

    def overlap():
        d = {}
        a = layer.patch(d, [("set", "k", 1), ("remove", "miss")])
        b = layer.patch(d, [("set", "k", 2)])
        layer.undo(d, a)
        first = d.copy()
        layer.undo(d, b)
        return first, d
    test("feature.overlap", overlap, ({"k": 2}, {"k": 1}))


def check_signal(test):
    from signal_bus import Bus
    from recorder import capture

    def legacy_snapshot():
        bus, seen = Bus(), []
        def tail(v):
            seen.append(v)
        bus.add(lambda v: bus.remove(tail))
        bus.add(tail)
        result = bus.publish(8)
        return seen, result
    test("legacy.snapshot", legacy_snapshot, ([8], None))

    def old():
        bus, seen = Bus(), []
        fn = seen.append
        result = bus.add(fn)
        bus.add(fn)
        removal = bus.remove(fn)
        capture(bus, [2], seen)
        bus.publish(3)
        bus.remove(fn)
        try:
            bus.remove(fn)
        except ValueError:
            return result, removal, seen
    test("legacy.duplicates", old, (None, None, [2, 2, 3]))

    def nested():
        bus, seen = Bus(), []
        def once(v):
            seen.append(("once", v))
            bus.add(lambda x: seen.append(("late", x)))
            bus.publish(2)
        bus.subscribe(once, once=True)
        bus.add(lambda x: seen.append(("old", x)))
        bus.publish(1)
        return seen
    test("feature.nested", nested, [("once", 1), ("old", 2), ("late", 2), ("old", 1)])

    def cancel():
        bus, seen = Bus(), []
        def first(v):
            stop()
            stop()
        bus.add(first)
        stop = bus.subscribe(seen.append)
        bus.subscribe(seen.append)
        bus.publish(1)
        bus.publish(2)
        return seen
    test("feature.cancel", cancel, [1, 2])

    def error():
        bus, seen = Bus(), []
        def bad(v):
            raise LookupError("sample")
        bus.subscribe(bad, once=True)
        bus.subscribe(seen.append)
        try:
            bus.publish(1)
        except LookupError:
            bus.publish(2)
            return seen
    test("feature.exception", error, [2])


def grade(case):
    results = {}
    def test(label, run, expected):
        try:
            results[label] = run() == expected
        except Exception:
            results[label] = False
    {"rota": check_rota, "layers": check_layers, "signal": check_signal}[case](test)
    return results


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[2]).resolve()))
    print(json.dumps(grade(sys.argv[1])))
