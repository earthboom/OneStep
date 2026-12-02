"""Send only the approved catalog source, caller excerpt, English rules and synthetic observations."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from trial import CALLER, CONF, HERE, RULES, SCRIPTS, pinned, receipt

def task():
    caller=pinned(CALLER)
    start=caller.index('    checker = Catalogs(root, "build")')
    return {"request":CONF["request"],"catalog.py":pinned(SCRIPTS+"catalog.py"),
            "real_consumer.py (excerpt)":caller[start:caller.index("    return dict(id=case",start)]}


def rules(arm):
    result={name:pinned(name) for name in RULES}
    extra=json.loads((HERE/"intervention.json").read_text(encoding="utf-8"))
    if arm=="new":
        for filename,addition in extra.items():
            anchor="For a shared rule, public contract, or dependency"
            begin=result[filename].index(anchor)
            end=result[filename].index("\n\n",begin)
            result[filename]=result[filename][:end]+"\n\n"+addition+result[filename][end:]
    return result


def invoke(arm, stage):
    dest=HERE/f"{arm}-{stage}.json"
    if dest.exists():
        raise FileExistsError(dest)
    payload=task()
    payload["rules"]=rules(arm)
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
    template='Edits are an ordered list of {"before":"exact unique nonempty substring","after":"replacement"} applied to the original catalog.py, including any retained edits. No changes to other modules.'
    msg="Follow the supplied OneStep coding workflow. No external tools or file access. Return plain JSON. "+template
    if stage=="draft":
        msg+=' Produce a design handoff and candidate. Return {"design":"...","edits":[...],"probe_requests":[...]}. Available local public checks: caller (unmodified fixture builder and clean check), build (add one synthetic English entry and show result). Select any you need before first delivery.'
    elif stage in ("first","review_retry"):
        payload["draft"]=receipt(arm,"draft")["reply"]
        selection=payload["draft"].get("probe_requests",[])
        public=json.loads((HERE/f"{arm}-draft-public.json").read_text(encoding="utf-8"))
        payload["verification"]={k:v for k,v in public.items() if k in selection or k=="error"}
        msg+=' Review the draft with the supplied local results. Return {"keep":true,"review":"..."} to submit the draft unchanged, or {"edits":[...],"review":"..."} with all replacements for a revised first submission.'
    else:
        previous="first" if stage=="repair1" else "repair1"
        candidate=receipt(arm,previous)["reply"]
        if candidate.get("keep"): candidate=receipt(arm,"draft")["reply"]
        payload["previous_edits"]=candidate.get("edits",[])
        grade=json.loads((HERE/f"{arm}-{previous}-hidden.json").read_text(encoding="utf-8"))
        payload["failed_groups"]=[k for k,v in grade.get("checks",{}).items() if not v] or ["unexecutable"]
        msg+=' Repair the previous submission. Return {"edits":[...],"review":"..."} with all replacements.'
    exe=next((Path(os.environ["APPDATA"])/"npm/node_modules/@openai/codex/node_modules/@openai/codex-win32-x64/vendor").glob("*/bin/codex.exe"))
    args=[str(exe),"exec","--ephemeral","--ignore-user-config","--skip-git-repo-check","--sandbox","read-only",
          "-m",CONF["model"],"-c",'model_reasoning_effort="medium"',"-c","project_doc_max_bytes=0","-c","features.shell_tool=false","--color","never","--json","-"]
    with tempfile.TemporaryDirectory() as empty:
        start=time.monotonic()
        try:
            cp=subprocess.run(args,cwd=empty,input=(msg+"\n"+json.dumps(payload,ensure_ascii=False)).encode(),
                              capture_output=True,timeout=CONF["seconds_per_turn"])
        except subprocess.TimeoutExpired:
            dest.write_text(json.dumps({"timeout":True,"seconds":CONF["seconds_per_turn"],"input_hash":digest}),encoding="utf-8")
            print(arm,stage,"timed out",flush=True)
            return
        elapsed=round(time.monotonic()-start,2)
    events=[json.loads(x) for x in cp.stdout.decode("utf-8").splitlines() if x.startswith("{")]
    msgs=[x["item"]["text"] for x in events if x["type"]=="item.completed" and x["item"].get("type")=="agent_message"]
    if cp.returncode or not msgs:
        raise RuntimeError("No completed model response")
    raw=msgs[-1].strip()
    if raw.startswith("```"): raw=raw.split("\n",1)[1].rsplit("```",1)[0]
    try: reply=json.loads(raw)
    except ValueError: reply={"invalid_submission":raw}
    data={"reply":reply,"seconds":elapsed,"input_hash":digest,
          "thread":next(x["thread_id"] for x in events if x["type"]=="thread.started"),
          "usage":next(x["usage"] for x in events if x["type"]=="turn.completed")}
    dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(arm,stage,elapsed,list(reply),flush=True)


if __name__=="__main__":
    for arm in CONF["order"]:
        if arm in sys.argv[2:]:
            invoke(arm,sys.argv[1])
