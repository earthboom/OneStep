"""Compare short, scoped lessons. Similarity suggests inspection, never a merge."""
import argparse
import json
import re
import unicodedata


def words(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    tokens = re.findall(r"[a-z0-9_]+|[가-힣]+|[^\W_]+", text)
    return {word for token in tokens for word in
            ([token] + ([token[:2]] if re.fullmatch("[가-힣]{3,}", token) else []))
            if len(word) > 1}


def related(candidate, entries):
    source = words(candidate["trigger"] + " " + candidate["action"])
    matches = []
    for entry in entries:
        if candidate["scope"].casefold() != entry["scope"].casefold():
            continue
        other = words(entry["trigger"] + " " + entry["action"])
        similarity = len(source & other) / max(1, len(source | other))
        if similarity >= .45:
            matches.append((similarity, entry["id"]))
    return [ident for _, ident in sorted(matches, reverse=True)[:5]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    import sys
    from capture import Journal
    with Journal(args.project) as journal:
        print(json.dumps(related(json.load(sys.stdin), journal.notes())))
