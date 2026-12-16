"""Verify stage continuity and run field_acceptance.py on snapshots in a read-only sandbox."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import check_local_reads
import field_project as project
import report
import run

PROBE = Path(__file__).with_name('field_acceptance.py')
CHECKS = ('rates', 'aggregates', 'dedupe', 'invalid', 'output', 'clean_failure', 'regressions')


def metrics(step, evidence):
    events = step / "events.jsonl"
    if run.digest(events) != evidence["events"] or run.digest(step / "answer.txt") != evidence["answer"]:
        raise ValueError("Changed session")
    items, turns, messages = [], [], []
    with events.open(encoding="utf-8-sig") as stream:
        for e in map(json.loads, stream):
            if e["type"] == "turn.failed":
                raise ValueError("Model failure")
            if e["type"] == "turn.completed":
                turns.append(e["usage"])
            if e["type"] == "item.completed":
                item = e["item"]
                if item["type"] == "agent_message":
                    messages.append(item["text"])
                if item["type"] == "command_execution":
                    items.append(item)
    if len(turns) != 1 or not messages or messages[-1] != (step / "answer.txt").read_text(encoding='utf8').rstrip("\r\n"):
        raise ValueError("Unmatched turn")
    usage = turns[0]
    fresh = usage["input_tokens"] - usage["cached_input_tokens"]
    if fresh < 0:
        raise ValueError("Invalid usage")
    return dict(input=usage["input_tokens"], cached=usage["cached_input_tokens"],
                uncached=fresh, output=usage["output_tokens"], seconds=evidence["seconds"],
                commands=len(items), nonzero=sum(i["exit_code"] != 0 for i in items))


def acceptance(root, phase):
    # Model output is untrusted. Do not import it into this process.
    command = run.LAUNCH + ["sandbox", "-c", 'sandbox_mode="read-only"', "--",
                            sys.executable, "-I", "-B", "-S", str(PROBE), str(phase)]
    job = subprocess.run(command, cwd=root, capture_output=True, timeout=60)
    if job.returncode:
        raise RuntimeError(job.stderr.decode("utf8", "replace")[-500:])
    result = json.loads(job.stdout)
    if set(result) != set(CHECKS) or any(type(v) is not bool for v in result.values()):
        raise ValueError("Invalid probe output")
    return result


def reading_evidence(events, root, files):
    """Count whole guidance in tool output. A section alone is not a full read."""
    texts = check_local_reads.documents(root, files)
    review = "skills/vegabond-review/references/local-review.md"
    section = "## Code review checks"
    if review in texts:
        lines = (root / review).read_text(encoding="utf-8-sig").splitlines()
        start = lines.index(section)
        end = next((i for i in range(start + 1, len(lines))
                    if lines[i].startswith("## ")), len(lines))
        texts[section] = " ".join(" ".join(lines[start:end]).split())
    with events.open(encoding="utf-8-sig") as stream:
        counts = check_local_reads.full_reads(map(json.loads, stream), texts)
    checks = counts.pop(section, 0)
    return dict(reads=dict(counts), review_sections=checks)


def evaluate(folder, plan_hash, probe_hash, arms):
    if run.digest(folder/"plan.json") != plan_hash or run.digest(PROBE) != probe_hash:
        raise ValueError("Changed plan or hidden tests")
    plan = report.read(folder/"plan.json")
    if (plan['source'] != run.digest(project.CASE) or plan['runner'] != run.digest(Path(project.__file__))
            or plan['launcher'] != run.digest(run.ROOT/'tools/codex_cli.py')):
        raise ValueError("Project sources changed")
    case = report.read(project.CASE)
    trials = plan["trials"]
    pairs = {(arm, r) for arm in arms for r in range(1, 4)}
    if len(trials) != len(pairs) or {(t["arm"], t["repeat"]) for t in trials} != pairs:
        raise ValueError("Incomplete project trial")
    rows = []
    for t in trials:
        parent = folder/t["id"]
        expected = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in case["files"].items()}
        protected = {k: hashlib.sha256(v).hexdigest() for k, v in arms[t["arm"]].items()}
        before = {**expected, **protected}
        if before != t["files"]:
            raise ValueError("Unmatched project")
        for phase in (1, 2):
            step = parent / str(phase)
            evidence = report.read(step / "execution.json")
            root = step / "artifact"
            outputs = project.files(root)
            after = {**protected, **outputs}
            if (before != evidence["before"] or after != evidence["after"]
                    or outputs.keys() & protected.keys()):
                raise ValueError("Stale or unrelated snapshot")
            usage = metrics(step, evidence)
            reads = reading_evidence(step / "events.jsonl", parent / "project", t["files"])
            results = acceptance(root, phase)
            if project.files(root) != outputs:
                raise ValueError("Probe changed output")
            rows.append(dict(arm=t["arm"], repeat=t["repeat"], phase=phase, metrics=usage,
                             events=evidence["events"], answer=evidence["answer"],
                             files=outputs, checks=results, score=sum(results.values()), **reads))
            before = after
        if project.files(parent / "project") != before:
            raise ValueError("Live files differ from final snapshot")
    return rows
