"""Recover only missing SQLite effects of a trusted, already verified delivery."""
import argparse
import hashlib
import json
from pathlib import Path

import check_evidence as evidence
import checkpoint_evidence as checkpoint
import processing_evidence as business


def reconcile(root, record, ledger):
    """Rebuild the failed prefix from the contract, signed-off attempts and durable rows."""
    proof = record["processing"]
    jobs, state = business.plan(root, record["inputs"])
    receipts = record["observation"]["after"]["commits"]
    attempts = proof.get("attempts")
    digest = record["inputs"]["targets"][proof["handler"]]
    if not isinstance(attempts, list) or not 0 < len(attempts) <= len(receipts):
        raise ValueError("Missing original processing attempts")
    expected_rows, decisions, remaining = [], [], []
    for index, receipt in enumerate(receipts):
        key = receipt["id"]
        binding = business.binding(record, receipt)
        pending = jobs[key].copy()
        action = "start"
        if index < len(attempts):
            attempt = attempts[index]
            if (attempt.get("task") != key or attempt.get("binding") != binding
                    or type(attempt.get("pid")) is not int or attempt["pid"] <= 0
                    or type(attempt.get("committed")) is not bool or not isinstance(attempt.get("changes"), list)):
                raise ValueError(f"Task {key}: mismatched original attempt")
            if attempt["committed"]:
                expected_rows.append((key, binding, digest, attempt["pid"], attempt["changes"]))
                for name, before, after in attempt["changes"]:
                    if pending.pop(name, None) != {"before": before, "after": after}:
                        raise ValueError(f"Task {key}: conflicting or duplicate committed effect")
                    business.advance(state, {name: jobs[key][name]})
                if pending:
                    action = "resume"
                elif attempt.get("exit") != 0 or attempt.get("timeout"):
                    action = "confirm"
                else:
                    action = "skip"
            elif attempt["changes"]:
                raise ValueError(f"Task {key}: uncommitted changes")
            else:
                action = "retry"
            if index + 1 < len(attempts) and action != "skip":
                raise ValueError("Invalid original processing order")
        decisions.append(dict(task=key, action=action, pending=sorted(pending)))
        if pending:
            remaining.append(dict(receipt=receipt, binding=binding, action=action, expected=pending))
    if expected_rows != ledger:
        raise ValueError("Original committed receipts differ from processing attempts")
    final = state.copy()
    for item in remaining:
        business.advance(final, item["expected"])
    return state, final, remaining, decisions


def verify_recovered(root, record):
    """Read-only audit. The original receipts must still exist, unchanged."""
    proof = record["processing"]
    recovery = proof["recovery"]
    if (not isinstance(recovery, dict) or not proof.get("failure_sha256")
            or not evidence.text(recovery.get("source_sha256"))
            or recovery.get("previous") not in ("FAIL", "BLOCKED")):
        raise ValueError("Missing recovery provenance")
    path = business.database(root, record)
    actual, ledger = business.readback(path)
    _, final, remaining, decisions = reconcile(root, record, ledger)
    if decisions != recovery.get("decisions") or actual != final:
        raise ValueError("Recovered state or pending work does not match the contract")
    if not remaining:
        if proof["sha256"] != proof["failure_sha256"] or "pid" in recovery or recovery.get("repairs") != []:
            raise ValueError("Confirmed work must not have been rewritten")
        return
    if type(recovery.get("exit")) is not int:
        history = proof.get("interruptions")
        if (not history or not recovery.get("interrupted") or history[-1].get("phase") != "repair"
                or history[-1].get("pid") != recovery.get("pid") or history[-1].get("committed") is not True):
            raise ValueError("Missing recovery process outcome")
    actual, original, repairs = business.readback(path, recovered=True)
    if (actual != final or ledger != original or len(repairs) != len(remaining)
            or not isinstance(recovery.get("repairs"), list) or len(recovery["repairs"]) != len(repairs)):
        raise ValueError("Incomplete recovery ledger")
    digest = record["inputs"]["targets"][proof["handler"]]
    for item, observed, saved in zip(remaining, repairs, recovery["repairs"]):
        # A durable commit can outlive its process response. Check the transaction itself.
        key = item["receipt"]["id"]
        if saved != dict(task=key, binding=item["binding"], changes=observed[4]):
            raise ValueError(f"Task {key}: recovery evidence mismatch")
        actor = dict(pid=recovery.get("pid"), binding=item["binding"])
        business.check_commit(key, actor, item["expected"], observed, digest)


def describe(record, rows):
    proof = record["processing"]
    recovery = proof["recovery"]
    decisions = {d["task"]: d for d in recovery["decisions"]}
    original = {a["task"]: a for a in proof["attempts"]}
    repairs = {a["task"]: a for a in recovery["repairs"]}
    for row in rows:
        key = row["task"]
        before, repair = original.get(key, {}), repairs.get(key, {})
        changes = before.get("changes", []) + repair.get("changes", [])
        row["processing"] = dict(
            handler=proof["handler"], path=proof["path"], sha256=proof["sha256"],
            pid=recovery["pid"] if repair else before["pid"], original_pid=before.get("pid"),
            binding=(repair or before)["binding"], committed=True, recovery=decisions[key],
            changes=[dict(target=k, before=a, after=b) for k, a, b in changes])


def recover(root, record, row, args, journal):
    proof = record.get("processing")
    path = business.database(root, record)
    if (not isinstance(proof, dict) or "recovery" in proof or proof.get("handler") != args.handler
            or proof.get("path") != path.name or evidence.document(root, path.name) != path
            or evidence.file_digest(path) != proof.get("failure_sha256")):
        raise ValueError("Missing or stale failed database. Use the latest trusted result")
    state, ledger = business.readback(path)
    prior, final, remaining, decisions = reconcile(root, record, ledger)
    if state != prior:
        raise ValueError("Database state differs from the committed prefix")
    recovery = dict(source_sha256=args.trusted, previous=row["status"], reason=row["reason"],
                    decisions=decisions, repairs=[])
    if remaining:
        request = dict(base=proof["failure_sha256"], prior=prior, remaining=remaining, final=final)
        business.invoke(root, path, record, request, recovery, args.timeout, journal)
        if evidence.file_digest(path) == proof["failure_sha256"]:
            proof.setdefault("failed_recoveries", []).append(recovery)
            row.update(status="FAIL", reason="Recovery did not commit. Original state retained")
            return
        _, _, repairs = business.readback(path, recovered=True)
        recovery["repairs"] = [dict(task=k, binding=b, changes=c) for k, b, _, _, c in repairs]
    proof["recovery"] = recovery
    proof["sha256"] = evidence.file_digest(path)
    business.verify(root, record)
    row.update(status="PASS")
    row.pop("reason")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirements", type=Path)
    parser.add_argument("id")
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--trusted", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--checkpoint-log", type=Path, help="Flush checkpoint notices to a new trusted JSONL log")
    parser.add_argument("--handler", required=True)
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()
    try:
        root = args.requirements.resolve().parent
        specs, graph, order = evidence.requirements(args.requirements, [args.id])
        results = evidence.read(args.results, args.trusted)
        key = args.id
        spec, row = specs[key], results[key]
        gap = evidence.policy.control_gap(spec)
        if gap:
            raise ValueError(gap)
        if (spec.get("tasks", {}).get("processing", {}).get("handler") != args.handler
                or args.out.exists() or not args.out.parent.is_dir() or args.timeout < 1):
            raise ValueError("Supply the original handler, a new output path and a positive timeout")
        if row.get("status") not in ("PASS", "FAIL", "BLOCKED"):
            raise ValueError("Recovery requires a recorded processing outcome")
        record = row["execution"]
        versions = {p: evidence.fingerprint(results[p]["execution"]) for p in graph[key]}

        def validate():
            gate = evidence.readiness(root, specs, graph, order, results, key, trusted=True)
            if not gate["ready"] or evidence.requirements(args.requirements, [key])[0] != specs:
                raise ValueError("Unmet prerequisites or changed requirements")
            evidence.validate_execution(root, key, spec, versions, row)
            if "control" in spec:
                evidence.verify_control(spec, record["stdout"].strip(), row["observed"])
            elif record["stdout"].strip() != spec["expected"] or row["observed"] != spec["expected"]:
                raise ValueError("Unexpected original execution output")

        validate()
        if row["status"] in ("FAIL", "BLOCKED"):
            with checkpoint.exclusive(business.database(root, record)):
                if "checkpoint" in row:
                    checkpoint.restore(root, row, args.trusted)
                if row["status"] != "PASS":
                    journal = checkpoint.Journal(args.out, results, key, args.checkpoint_log)
                    recover(root, record, row, args, journal)
                validate()
        if row["status"] == "PASS":
            evidence.verify(root, key, spec, row, versions, False, True)
        raw = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode()
        checkpoint.publish(args.out, raw)
        print(json.dumps(dict(check=key, status=row["status"], run_id=record["id"],
                              sha256=hashlib.sha256(raw).hexdigest())))
        return int(row["status"] != "PASS")
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
