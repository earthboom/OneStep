"""Replay the implementation checks and verify the cited design evidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from panel_score import PROTOCOL, score_reply


def direct_calls(files):
    """Exploratory compatibility comparison with the supplied public methods."""
    with tempfile.TemporaryDirectory() as folder:
        for name, body in {**PROTOCOL["files"], **files}.items():
            (Path(folder) / name).write_text(body, encoding="utf-8")
        probe = """import json, sys
sys.path.insert(0, sys.argv[1])
from supply import Supply
from counter import Counter
from strip import Strip
from ticket import Ticket
s = Supply(0)
c, b, t = Counter(s), Strip(s), Ticket(s)
c.on_delivery(25)
b.refresh(25)
t.write(25)
print(json.dumps([c.value, b.cells['packs'], t.text]))
"""
        result = subprocess.run([sys.executable, "-I", "-B", "-c", probe, folder],
                                capture_output=True, timeout=15, text=True)
    return json.loads(result.stdout) if result.returncode == 0 else {"error": result.stderr.splitlines()[-1]}


def main():
    path = Path(__file__).with_name("review-observations.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    matched = True
    for name, run in data["runs"].items():
        design = run["designer"]["reply"]["design"]
        evidence = run["design_evidence"]
        quotes_found = all(quote in design for quote in evidence.values() if quote is not None)
        verdict = score_reply(run["implementer"]["reply"])
        reply = run["implementer"]["reply"]
        direct = direct_calls(reply.get("files", reply))
        same = verdict == run["verdict"] and quotes_found and direct == run["direct"]
        matched = matched and same
        print(name, "matched" if same else "mismatch",
              "design items:", sum(q is not None for q in evidence.values()),
              "recurrence:", verdict["recurrence"], "failures:", verdict.get("failures"))
    return int(not matched)


if __name__ == "__main__":
    raise SystemExit(main())
