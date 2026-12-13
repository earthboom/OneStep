"""Bind verified Windows deliveries to observable SQLite business changes."""
from contextlib import closing
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

import effect_evidence
from work_evidence import WorkMismatch, string


HOST = Path(__file__).with_name("process_delivery.py")
# A Windows venv launcher delegates to a different PID. Start the interpreter directly.
INTERPRETER = Path(getattr(sys, "_base_executable", None) or sys.executable).resolve()


def validate(spec):
    tasks = spec["tasks"]
    config = tasks["processing"]
    if ("receiver" not in tasks or not isinstance(config, dict) or set(config) != {"handler", "contract"}
            or not all(effect_evidence.name(v) and v in spec["targets"] for v in config.values())
            or not config["handler"].endswith(".py") or not config["contract"].endswith(".json")
            or config["handler"].casefold() == tasks["oracle"].casefold()
            or config["contract"].casefold() == tasks["receiver"].casefold()):
        raise ValueError("Processing requires a receiver, separate Python handler and JSON contract in targets")


def plan(root, inputs):
    import check_evidence as evidence
    tasks = inputs["tasks"]

    def load(name):
        return evidence.read(evidence.document(root, name), inputs["targets"][name])

    jobs = load(tasks["processing"]["contract"])
    if not jobs or jobs.keys() != load(tasks["receiver"]).keys():
        raise ValueError("Processing contract must cover exactly the receiver queue")
    initial, owned = {}, set()
    for key, effects in jobs.items():
        if not isinstance(effects, dict) or not effects:
            raise ValueError(f"Task {key}: missing business effects")
        for name, values in effects.items():
            if (not effect_evidence.name(name) or name in owned or not isinstance(values, dict)
                    or set(values) != {"before", "after"} or values["before"] == values["after"]
                    or not all(v is None or string(v) for v in values.values())):
                raise ValueError(f"Invalid, shared or unchanged business target: {name}")
            owned.add(name)
            if values["before"] is not None:
                initial[name] = values["before"]
    return jobs, initial


def database(root, record):
    delivery = effect_evidence.destination(record["trace_id"])
    return root / Path(delivery.replace("received-", "processed-")).with_suffix(".sqlite3")


def initialize(path, initial):
    with path.open("xb"):
        pass
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE state(name TEXT NOT NULL PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE applied(task TEXT NOT NULL PRIMARY KEY, binding TEXT NOT NULL UNIQUE,
                                 handler TEXT NOT NULL, pid INTEGER NOT NULL, changes TEXT NOT NULL);
        """)
        db.executemany("INSERT INTO state VALUES (?,?)", initial.items())
        db.commit()


def readback(path, *, recovered=False):
    """Never reuse the handler connection or take its return value as proof."""
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=2)) as db:
            db.execute("BEGIN")
            state = dict(db.execute("SELECT name,value FROM state"))
            applied = [(k, b, h, pid, json.loads(changes)) for k, b, h, pid, changes in db.execute(
                "SELECT task,binding,handler,pid,changes FROM applied ORDER BY rowid")]
            if recovered:
                repairs = [(k, b, h, pid, json.loads(changes)) for k, b, h, pid, changes in db.execute(
                    "SELECT task,binding,handler,pid,changes FROM recovered ORDER BY rowid")]
                return state, applied, repairs
            return state, applied
    except sqlite3.Error as exc:
        raise ValueError("Cannot reload business database") from exc


def binding(record, receipt):
    import check_evidence as evidence
    return evidence.fingerprint(dict(run=record["id"], receipt=receipt,
                                     delivery=record["observation"]["receiver"]["sha256"],
                                     inputs=record["inputs"], oracle=record["task_oracle"]))


def invoke(root, path, record, request, attempt, timeout, journal):
    import check_evidence as evidence
    source = record["inputs"]["tasks"]["processing"]["handler"]
    digest = record["inputs"]["targets"][source]
    request = dict(request, database=str(path), handler_sha256=digest)
    with tempfile.TemporaryDirectory() as tmp:
        host, handler = Path(tmp) / "apply.py", Path(tmp) / "handler.py"
        shutil.copyfile(HOST, host)
        shutil.copyfile(evidence.document(root, source), handler)
        versions = {host: record["inputs"]["processor_sha256"], handler: digest,
                    INTERPRETER: record["inputs"]["processor_python_sha256"]}

        def check_sources():
            if any(evidence.file_digest(p) != sha for p, sha in versions.items()):
                raise ValueError("Changed processing host or handler")

        check_sources()
        with subprocess.Popen([str(INTERPRETER), "-I", "-B", "-X", "utf8", str(host)], cwd=tmp,
                              stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) as proc:
            attempt["pid"] = proc.pid
            # The host cannot start work until communicate sends its stdin request.
            journal.save(request, attempt)
            try:
                _, error = proc.communicate(json.dumps(request).encode(), timeout=timeout)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                attempt["timeout"] = True
            else:
                if error:
                    attempt["stderr"] = error[-1024:].decode("utf-8", "replace")
            attempt["exit"] = proc.returncode
        check_sources()


def check_step(receipt, attempt, expected, observed, handler):
    key = receipt["id"]
    if attempt.get("timeout"):
        raise ValueError(f"Task {key}: handler timed out, completion uncertain")
    if type(attempt.get("exit")) is not int or attempt["exit"] != 0:
        raise WorkMismatch(f"Task {key}: business handler failed")
    check_commit(key, attempt, expected, observed, handler)


def check_commit(key, attempt, expected, observed, handler):
    if (type(attempt.get("pid")) is not int or attempt["pid"] <= 0 or observed is None
            or observed[:4] != (key, attempt["binding"], handler, attempt["pid"])):
        raise ValueError(f"Task {key}: missing or mismatched committed processing receipt")
    changes = observed[4]
    required = [[name, pair["before"], pair["after"]] for name, pair in expected.items()]
    if (not isinstance(changes, list) or len(changes) != len(required)
            or any(change not in changes for change in required)):
        raise WorkMismatch(f"Task {key}: committed business changes differ from contract")


def advance(state, effects):
    for name, pair in effects.items():
        if pair["after"] is None:
            state.pop(name)
        else:
            state[name] = pair["after"]


def process(root, record, timeout, journal):
    import check_evidence as evidence
    jobs, state = plan(root, record["inputs"])
    path = database(root, record)
    handler = record["inputs"]["tasks"]["processing"]["handler"]
    proof = record["processing"] = dict(path=path.name, handler=handler, attempts=[])
    try:
        initialize(path, state)
    except sqlite3.Error as exc:
        raise ValueError("Could not initialize business database") from exc
    if readback(path) != (state, []):
        raise ValueError("Incorrect initial business state")
    for receipt in record["observation"]["after"]["commits"]:
        key = receipt["id"]
        attempt = dict(task=key, binding=binding(record, receipt))
        proof["attempts"].append(attempt)
        request = dict(receipt=receipt, binding=attempt["binding"], base=evidence.file_digest(path))
        invoke(root, path, record, request, attempt, timeout, journal)
        actual, ledger = readback(path)
        latest = ledger[-1] if ledger and ledger[-1][0] == key else None
        attempt["committed"] = latest is not None
        attempt["changes"] = latest[4] if latest else []
        try:
            check_step(receipt, attempt, jobs[key], latest, record["inputs"]["targets"][handler])
        except ValueError:
            proof["failure_sha256"] = evidence.file_digest(path)
            raise
        advance(state, jobs[key])
        if actual != state or len(ledger) != len(proof["attempts"]):
            raise WorkMismatch(f"Task {key}: reloaded state differs after commit")
    proof["sha256"] = evidence.file_digest(path)
    verify(root, record)


def verify(root, record):
    import check_evidence as evidence
    inputs = record["inputs"]
    jobs, state = plan(root, inputs)
    path = database(root, record)
    proof = record.get("processing")
    handler = inputs["tasks"]["processing"]["handler"]
    if (not isinstance(proof, dict) or proof.get("path") != path.name or proof.get("handler") != handler
            or evidence.document(root, path.name) != path or evidence.file_digest(path) != proof.get("sha256")):
        raise ValueError("Missing or changed business processing evidence")
    if "recovery" in proof:
        import recover_evidence
        recover_evidence.verify_recovered(root, record)
        return
    actual, ledger = readback(path)
    receipts = record["observation"]["after"]["commits"]
    attempts = proof.get("attempts")
    if not isinstance(attempts, list) or len(attempts) != len(receipts) or len(ledger) != len(receipts):
        raise ValueError("Incomplete business processing")
    for receipt, attempt, observed in zip(receipts, attempts, ledger):
        key = receipt["id"]
        if (not isinstance(attempt, dict) or attempt.get("task") != key
                or attempt.get("binding") != binding(record, receipt) or attempt.get("committed") is not True
                or attempt.get("changes") != observed[4]):
            raise ValueError(f"Task {key}: stale or mixed business evidence")
        check_step(receipt, attempt, jobs[key], observed, inputs["targets"][handler])
        advance(state, jobs[key])
    if state != actual:
        raise WorkMismatch("Final business state differs from contract")


def describe(record, rows):
    proof = record["processing"]
    if "recovery" in proof:
        import recover_evidence
        recover_evidence.describe(record, rows)
        return
    attempts = {a["task"]: a for a in proof["attempts"]}
    for row in rows:
        attempt = attempts[row["task"]]
        row["processing"] = dict(handler=proof["handler"], pid=attempt["pid"], path=proof["path"],
                                 sha256=proof["sha256"], binding=attempt["binding"], committed=True,
                                 changes=[dict(target=k, before=a, after=b) for k, a, b in attempt["changes"]])
