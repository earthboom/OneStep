"""Run an independent behavioral oracle against one submitted workspace."""

import json
from pathlib import Path
import sys


def board_checks():
    from directory import Directory
    from display import cards
    from shift import playback
    from wall import mirror

    key = ("west", "Q")
    def lanes():
        directory = Directory({key: "West", ("east", "Q"): "East"})
        return list(cards(directory, [key, ("east", "Q"), key])) == ["West", "East", "West"]

    def published():
        directory = Directory({key: "Before"})
        log = [("line", *key), ("line", "east", "N"),
               ("publish", {key: "After", ("east", "N"): "New"}),
               ("line", *key), ("line", "east", "N")]
        return list(playback(directory, log)) == ["Before", "N", "After", "New"]

    def guest():
        answers = iter(["Today", "Tomorrow"])
        return list(mirror(lambda *_: next(answers), [key, key])) == ["Today", "Tomorrow"]

    def streaming():
        def events():
            yield key
            raise RuntimeError("read too far")
        return next(iter(cards(Directory({key: "Ready"}), events()))) == "Ready"

    def efficient():
        directory = Directory({key: "West"})
        output = list(cards(directory, [key] * 8))
        return output == ["West"] * 8 and directory.reads <= 1

    def fresh():
        table = Directory({key: ""})
        first = list(cards(table, [key]))
        table.publish({key: "Changed"})
        return first == [""] and list(cards(table, [key])) == ["Changed"]

    return {"separate_desks": lanes, "mid_stream_publish": published, "unversioned_live_caller": guest,
            "lazy_delivery": streaming, "stable_lookup_cost": efficient, "empty_and_new_call": fresh}


def main(case, root):
    sys.path.insert(0, str(Path(root).resolve()))
    if case == "board":
        checks = board_checks()
    elif case == "label":
        from labels import format_count
        checks = {repr(x): (lambda x=x: format_count(x) == f"Jobs ({x})") for x in [4, 0, 18, "007"]}
    else:
        raise ValueError(case)
    results = {}
    for name, check in checks.items():
        try:
            results[name] = bool(check())
        except Exception as exc:
            results[name] = False
            print(name, type(exc).__name__, file=sys.stderr)
    return results


if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[1:])))
