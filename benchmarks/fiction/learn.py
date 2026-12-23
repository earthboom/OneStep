"""Coordinate an offline fiction reception exercise. The agent supplies judgments."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Also under python -I
from trial import digest, load, nonempty, save

AXES = ("premise", "entry", "character", "relationships", "craft",
        "dialogue", "combat", "world", "pace", "causality", "payoff")
SIGNS = ("positive", "negative")
EXPOSURES = ("synopsis-seen", "excerpt-seen", "masked", "replay")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(items, fields):
    require(isinstance(items, list) and items, "Expected a nonempty list")
    for row in items:
        require(isinstance(row, dict) and set(row) == set(fields.split()), fields)
        for field in row:
            nonempty(row[field], field)
        if "url" in row:
            require(re.fullmatch(r"https://[^/\s]+/[^\s]*", row["url"]), "Source URL")
        if "axis" in row:
            require(row["axis"] in AXES and row["polarity"] in SIGNS, "Invalid label")
        yield row


def packet(works, split, lesson=None):
    seen = set()
    cards = []
    for w in rows(works, "id title author url split brief"):
        require(w["split"] in ("study", "test"), "Unknown split")
        require(re.fullmatch("[a-z0-9-]+", w["id"]), "Invalid ID")
        for key in ("id", "title", "url"):
            tag = (key, "".join(w[key].casefold().split()))
            require(tag not in seen, "Duplicate work")
            seen.add(tag)
        if w["split"] == split:
            cards.append(dict(id=w["id"], brief=w["brief"]))
    require(cards, "Empty split")
    public = dict(axes=list(AXES), polarity=list(SIGNS), cards=cards)
    if lesson:
        public["lesson"] = {k: lesson[k] for k in ("change", "protect", "exception")}
    return public


def carry(path, works):
    previous = path.parent / "run"
    report = compare(previous, load(path.parent / "reviews.json"))
    require(report == load(previous / "report.json"), "Source report changed")
    plan = load(path)
    supported = {p["id"] + "/" + p["axis"] for p in report["results"]
                 if p["outcome"] != "unknown"}
    require(plan["source"] in supported, "Lesson needs observed evidence")
    earlier = load(previous / "catalog.json")
    old = earlier["works"]
    packet(old + works, earlier["split"])
    lesson = {k: nonempty(plan[k], k) for k in ("source", "change", "protect", "exception")}
    lesson["report"] = fingerprint(previous / "report.json")
    return lesson


def prepare(library, root, split, path=None):
    works = load(library)
    catalog = dict(split=split, works=works)
    if path:
        catalog["lesson"] = carry(path, works)
    public = packet(**catalog)
    root.mkdir(parents=True)
    save(root / "catalog.json", catalog)
    save(root / "prompt.json", public)


def check(root):
    catalog = load(root / "catalog.json")
    public = packet(**catalog)
    require(public == load(root / "prompt.json"), "Prompt changed")
    return {c["id"] for c in public["cards"]}


def fingerprint(path):
    return digest(path.read_bytes())


def forecast(root, predictions, exposure):
    required = check(root)
    seen = set()
    for p in rows(predictions, "id axis polarity reason alternative"):
        key = p["id"], p["axis"]
        require(key not in seen, "Duplicate prediction")
        seen.add(key)
    require({i for i, _ in seen} == required, "Cover exactly the assigned works")
    require(exposure in EXPOSURES, "Unknown exposure")
    if load(root / "catalog.json")["split"] == "study":
        require(exposure == "replay", "Study material is exposed")
    return dict(catalog=fingerprint(root / "catalog.json"), exposure=exposure,
                predictions=predictions)


def compare(root, observations):
    locked = load(root / "locked.json")
    require(locked == forecast(root, locked["predictions"], locked["exposure"]),
            "Registration changed")
    required = {p["id"] for p in locked["predictions"]}
    evidence = {}
    sources = set()
    for r in rows(observations, "id url locator scope axis polarity note"):
        require(r["id"] in required, "Unassigned work")
        key = (r["id"], r["axis"])
        source = (*key, r["url"], r["locator"], r["polarity"])
        require(source not in sources, "Repeated evidence")
        sources.add(source)
        evidence.setdefault(key, []).append(r)
    require({i for i, _ in evidence} == required, "Missing work evidence")
    results = []
    for p in locked["predictions"]:
        refs = evidence.pop((p["id"], p["axis"]), [])
        signs = {r["polarity"] for r in refs}
        if not signs:
            outcome = "unknown"
        elif len(signs) > 1:
            outcome = "mixed"
        elif p["polarity"] in signs:
            outcome = "aligned"
        else:
            outcome = "opposed"
        results.append(dict(**p, outcome=outcome, evidence=refs))
    return dict(lock=fingerprint(root / "locked.json"), exposure=locked["exposure"],
                results=results, unpredicted=[r for group in evidence.values() for r in group])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("prepare")
    start.add_argument("library", type=Path)
    start.add_argument("root", type=Path)
    start.add_argument("--split", choices=("study", "test"), default="test")
    start.add_argument("--lesson", type=Path)
    lock = commands.add_parser("lock")
    lock.add_argument("root", type=Path)
    lock.add_argument("forecast", type=Path)
    lock.add_argument("--exposure", choices=EXPOSURES, required=True)
    for name in ("reveal", "verify"):
        compare_cmd = commands.add_parser(name)
        compare_cmd.add_argument("root", type=Path)
        compare_cmd.add_argument("reviews", type=Path)
    args = parser.parse_args()
    root = args.root
    try:
        if args.command == "prepare":
            prepare(args.library, root, args.split, args.lesson)
        elif args.command == "lock":
            save(root / "locked.json", forecast(root, load(args.forecast), args.exposure))
        else:
            report = compare(root, load(args.reviews))
            path = root / "report.json"
            if args.command == "verify":
                require(load(path) == report, "Evidence or report changed")
            else:
                save(path, report)
            for row in report["results"]:
                print(row["id"], row["axis"], row["outcome"])
            print("Unpredicted observations:", len(report["unpredicted"]))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
