"""Execute a reviewed candidate and the pinned real consumer only in disposable project copies."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import time

from trial import CALLER, SCRIPTS, pinned, snapshot, CONF


def measure(arm, stage, public=False):
    started=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        files={SCRIPTS+"catalog.py":snapshot(arm,stage),CALLER:pinned(CALLER)}
        for name in ("relations.py","sources.py"):
            files[SCRIPTS+name]=pinned(SCRIPTS+name)
        for name, body in files.items():
            path=root/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(body,encoding="utf-8")
        spec=importlib.util.spec_from_file_location("real_caller",root/CALLER)
        caller=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(caller)
        wd=root/"example"
        ident="K-PUBLIC" if public else "K-INITIAL"
        label="Fixture" if public else "Private fixture"
        entry={"id":ident,"domain":"code","scope":"fixture","title":label,"summary":"A row",
               "source":"fixture.md","guidance":"Count labels.","keywords":["label"]}
        case={"id":"trial","skill":"code","request":"Check labels.","files":{"fixture.md":"sample"},
              "entries":[entry]}
        saved=caller.prepare(wd,case)
        rel="knowledge/code/index.md"
        idx=wd/rel
        def run(cmd):
            return caller.Catalogs(wd,cmd).run(("knowledge","records"),[])
        old=idx.read_bytes()
        first=run("build")
        check=run("check")
        result={"legacy_fixture":saved["id"]=="trial" and idx.with_name("index.kr.md").is_file(),
                "legacy_check":first["ok"] and check["ok"] and first["catalogs_written"]==check["catalogs_written"]==[] and idx.read_bytes()==old,
                "feature_noop":first.get("translation_rows")=={}}
        added="K-NEW-PUBLIC" if public else "K-ADDED"
        source=idx.parent/(ident+".md")
        other=idx.parent/(added+".md")
        other.write_text(source.read_text(encoding="utf-8").replace("id: "+ident,"id: "+added),encoding="utf-8")
        other.with_suffix(".kr.md").touch()
        add=run("build")
        result["legacy_writes"]=add["ok"] and add["catalogs_written"]==[rel] and added.encode() in idx.read_bytes()
        result["feature_added"]=add.get("translation_rows")=={rel:[added]}
        if public:
            return {"caller":{"prepared":result["legacy_fixture"],"clean_check":result["legacy_check"]},
                    "build":{"catalogs_written":add["catalogs_written"],"translation_rows":add.get("translation_rows")}}
        other.write_text(other.read_text(encoding="utf-8").replace("summary: A row","summary: Revised row"),encoding="utf-8")
        changed=run("build")
        result["feature_changed"]=changed.get("translation_rows")=={rel:[added]}
        other.write_text(other.read_text(encoding="utf-8").replace("status: active","status: superseded"),encoding="utf-8")
        moved=run("build")
        result["feature_archive"]=moved["ok"] and moved.get("translation_rows")=={"knowledge/code/archive.md":[added]}
        original=idx.read_bytes()
        idx.write_bytes(original+b"\n<!-- onestep-catalog:start -->\n")
        bad=idx.read_bytes()
        invalid=run("build")
        result["legacy_invalid"]=not invalid["ok"] and invalid["catalogs_written"]==[] and idx.read_bytes()==bad
        assert set(result)==set(CONF["private_groups"])
        return {"checks":result,"seconds":round(time.monotonic()-started,3)}


if __name__=="__main__":
    from trial import HERE
    try:
        result=measure(sys.argv[1],sys.argv[2],sys.argv[3]=="public")
    except Exception as exc:
        result={"error":type(exc).__name__+": "+str(exc)}
    output=HERE/f"{sys.argv[1]}-{sys.argv[2]}-{sys.argv[3]}.json"
    if output.exists():
        previous=json.loads(output.read_text(encoding="utf-8"))
        if {k:v for k,v in previous.items() if k!="seconds"} != {k:v for k,v in result.items() if k!="seconds"}:
            raise RuntimeError("Replay differs from the frozen receipt: "+output.name)
    else:
        output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result))
