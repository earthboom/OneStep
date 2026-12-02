"""Run tool-free Codex passes with allowlisted local reads. Never execute generated Python here."""
import argparse
import json
from pathlib import Path
import subprocess
import time

from prepare_trial import P, procedure_files

ENTRY = ["agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md"]
STORE = ["knowledge/code/K-SYN-NOTE.md","records/code/R-SYN-INCIDENT.md"]
CORE = ["skills/vegabond-" + name + "/SKILL.md" for name in
        ("knowledge","create","revise","code-design","code","review")]


def read(wd, names):
    return {name: (wd / name).read_text(encoding="utf-8") for name in names}


def run(root, worker, attempt, stage, executable):
    case, _, arm = worker.split("-")
    wd = root / (worker.replace("-default", "-basic") if arm == "default" else worker)
    data_dir = root / "mediated" / worker
    data_dir.mkdir(parents=True, exist_ok=True)
    empty = root / "empty"
    empty.mkdir(exist_ok=True)
    def path(stage_name, number=attempt):
        return data_dir / f"{number}-{stage_name}.json"
    def load(stage_name, number=attempt):
        return json.loads(path(stage_name, number).read_text(encoding="utf-8"))
    dest = path(stage)
    if dest.exists():
        raise FileExistsError(dest)
    spec = P["cases"][case]
    seed = spec["files"].copy()
    feedback = []
    if attempt:
        seed.update(load("final",attempt-1)["reply"]["files"])
        feedback = load("feedback",attempt-1)
    allowed = STORE + (procedure_files() if arm == "onestep" else [])
    task = {"request":spec["contract"], "modules":seed, "public_check.py":(wd/"public_check.py").read_text(),
            "previous_failed_groups":feedback}
    system = "Use only this synthetic workspace and the supplied local read/check service. No external tools. Return plain JSON."
    inputs = {"task":task}
    if stage == "read":
        inputs["available_documents"] = allowed
        if arm == "onestep":
            inputs["official_entry"] = read(wd, ENTRY)
            system += " Apply the official OneStep workflow for this code change. Request applicable documents and both local stores."
        system += ' Inspect the request, callers and catalog. Return {"read":["relative path",...],"brief":"what to investigate and check"}. You will receive requested documents before designing and drafting.'
    else:
        selection = load("read")["reply"]
        requested = selection.get("read", [])
        names = [name for name in allowed if name in requested]
        if arm == "onestep":
            names = list(dict.fromkeys(ENTRY + CORE + names))
            system += " Apply the actual applicable OneStep operation, knowledge-to-design checkpoint, code and review procedure."
        inputs["selected_documents"] = read(wd,names)
        inputs["brief"] = selection.get("brief","")
        if stage == "draft":
            system += ' Design and implement the change. Return {"design":"concise decisions and checks","files":{"module.py":"complete contents"},"probe":"small runnable Python behavior assertions"}. A local verifier will execute the public check and your probe, then return results for final review. Omitted files keep their current contents.'
        else:
            inputs["draft"] = load("draft")["reply"]
            inputs["verification"] = load("probe")
            system += ' Review the draft and actual verification results, correct issues and return {"files":{"module.py":"complete contents"},"review":"concise final checks and gaps"}. Include every changed or new module relative to the current task modules, including retained draft edits. No test files.'
    if arm == "default":
        envelope = {
            "read": 'Optional file request slot. Return {"read":[],"brief":""}. List any documents you want and use the brief for any note to yourself. Both can be empty.',
            "draft": 'Implement the request. Return {"files":{"module.py":"complete contents"}}. Omitted files retain their contents. You can optionally include a small runnable Python check under "probe".',
            "final": 'Submit your finished solution as {"files":{"module.py":"complete contents"}}. Include all edits relative to the current task modules. Your previous candidate and local check outputs are supplied.',
        }
        system = "Work on the supplied synthetic project. No external tools. Return plain JSON. " + envelope[stage]
    msg = system+"\n"+json.dumps(inputs,ensure_ascii=False)
    args=[str(executable),"exec","--ephemeral","--ignore-user-config","--skip-git-repo-check",
          "--sandbox","read-only","-m",P["model"],"-c",'model_reasoning_effort="medium"',
          "-c","project_doc_max_bytes=0","-c","features.shell_tool=false","--color","never","--json","-"]
    start=time.monotonic()
    try:
        process=subprocess.run(args,input=msg.encode(),cwd=empty,capture_output=True,timeout=120)
        lines=process.stdout.decode("utf-8","replace").splitlines()
        events=[json.loads(line) for line in lines if line.startswith("{")]
        messages=[e["item"]["text"] for e in events if e.get("type")=="item.completed"
                  and e["item"].get("type")=="agent_message"]
        last=messages[-1] if messages else ""
        clean=last.strip()
        if clean.startswith("```") and clean.endswith("```"):
            clean=clean.split("\n",1)[1].rsplit("```",1)[0]
        try:
            reply=json.loads(clean)
        except ValueError:
            reply={"invalid_response":last}
        receipt={"reply":reply,"exit":process.returncode,
                 "thread":next((e["thread_id"] for e in events if e["type"]=="thread.started"),None),
                 "usage":next((e["usage"] for e in events if e["type"]=="turn.completed"),None),
                 "tool_actions":[e["item"]["type"] for e in events if e.get("type")=="item.started"
                                 and e["item"].get("type")!="agent_message"]}
    except subprocess.TimeoutExpired:
        receipt={"reply":{},"timeout":True}
    receipt.update(seconds=round(time.monotonic()-start,2),stage=stage,
                   documents=list(inputs.get("official_entry",inputs.get("selected_documents",{}))),
                   prompt_chars=len(msg))
    dest.write_text(json.dumps(receipt,ensure_ascii=False),encoding="utf-8")
    print(worker,attempt,stage,receipt["seconds"],list(receipt["reply"]),flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("executable",type=Path)
    parser.add_argument("workers",nargs="+")
    parser.add_argument("--attempt",required=True,type=int)
    parser.add_argument("--stages",required=True,nargs="+",choices=("read","draft","final"))
    args=parser.parse_args()
    from concurrent.futures import ThreadPoolExecutor
    def worker(name):
        for stage in args.stages:
            run(args.root,name,args.attempt,stage,args.executable)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(worker,args.workers))
