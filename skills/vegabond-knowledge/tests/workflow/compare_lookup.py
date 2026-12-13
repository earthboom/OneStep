"""Replay identical questions against separate full pages and one brief pair.

Pass --baseline with a trusted previous search.py and its sibling modules to
compare revisions. Both programs read the current corpus without search caches.
This measures CLI output and candidate preservation, not model quality.
"""

import argparse
import json
from pathlib import Path
import subprocess
import sys


SKILL = Path(__file__).resolve().parents[2]
CURRENT = SKILL / "scripts/search.py"
QUESTIONS = [
    ("code", "Python Windows UTF-8 stdout stderr isolated read_sections",
     ["K-CODE-AI-CHANGE-QUALITY", "R-CODE-PY-ISOLATED-STDOUT-ENCODING"]),
    ("fiction", "same-speaker", ["K-FIC-N2-DIALOGUE-CHOICE", "R-FIC-N2-DIALOGUE-20261106"]),
    ("game", "RTS", ["K-GAME-STRATEGY-RTS"]),
    ("planning", "기획안 목표 성과지표", ["K-PLAN-OUTCOME-INDICATOR"]),
    ("presentation", "발표 슬라이드 청중 정보 밀도", ["K-PRES-DECISION-SLIDE"]),
]


def run(script, domain, query, store, *options):
    raw = subprocess.check_output(
        [sys.executable, "-B", str(script), "search", "--project", str(SKILL.parents[1]),
         "--domain", domain, "--query", query, "--store", store, "--no-cache", "--limit", "3",
         *options], timeout=60)
    return json.loads(raw), len(raw.replace(b"\r\n", b"\n"))


def evidence(page):
    relations = page["relations"] or {}
    return dict(ids=[hit["id"] for hit in page["results"]],
                related=[hit["id"] for hit in relations.get("related", [])],
                edges=relations.get("edges"), more_related=relations.get("truncated"),
                **{key: page[key] for key in ("ok", "retrieval_ok", "gap", "total_matches",
                                               "truncated", "source_verification")})


def compare(baseline, domain, query, required):
    stores = ["knowledge", "records"]
    original = [run(baseline, domain, query, store) for store in stores]
    paired, size = run(CURRENT, domain, query, "each", "--brief")
    pages = paired["queries"]
    same = ([p["store"] for p in pages] == stores and
            [evidence(p) for p in pages] == [evidence(p) for p, _ in original])
    ids = [hit["id"] for page in pages for hit in page["results"]]
    missing = sorted(set(required) - set(ids))
    return dict(domain=domain, full_bytes=sum(length for _, length in original),
                brief_bytes=size, ids=ids, missing=missing, equivalent=same)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=CURRENT)
    args = parser.parse_args()
    cases = [compare(args.baseline, *question) for question in QUESTIONS]
    print(json.dumps(cases, indent=2))
    sys.exit(int(any(not c["equivalent"] or c["missing"] for c in cases)))
