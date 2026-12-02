"""Replay reviewed, synthetic first submissions against the split-session trial checks."""

import json
from pathlib import Path

from sequence_trial import followup_checks


HERE = Path(__file__).resolve().parent


def ledger_checks(sample, protocol):
    results = {}
    for name, (query_rows, expected) in protocol["ledger_checks"].items():
        events = list(map(tuple, protocol["ledger_events"]))
        queries = list(map(tuple, query_rows))
        original_events, original_queries = events.copy(), queries.copy()
        try:
            results[name] = (sample(events, queries) == expected and
                             events == original_events and queries == original_queries)
        except Exception as error:
            results[name] = type(error).__name__
    return results


def score(task, code, protocol):
    namespace = {}
    try:
        exec(compile(code, "<reviewed synthetic submission>", "exec"), namespace)
        if task == "preview":
            return followup_checks(namespace["levels"])
        if task == "ledger":
            return ledger_checks(namespace["sample"], protocol)
    except Exception as error:
        return {"load_submission": type(error).__name__}
    raise ValueError(task)


if __name__ == "__main__":
    protocol = json.loads((HERE / "split-protocol.json").read_text(encoding="utf-8"))
    observations = json.loads((HERE / "split-observations.json").read_text(encoding="utf-8"))
    outputs = {}
    for run_id, run in observations["implementations"].items():
        task = run_id.split("-")[0]
        outputs[run_id] = score(task, run["reply"]["code"], protocol)
    print(json.dumps(outputs, indent=2))
    raise SystemExit(int(any(value is not True for result in outputs.values() for value in result.values())))
