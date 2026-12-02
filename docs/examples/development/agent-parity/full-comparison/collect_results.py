"""Archive measured attempts and summarize the two registered comparison arms."""
import json
from pathlib import Path
import statistics
import sys

from evaluate import load, sources
from replay import HERE, assess


def collect(root):
    records=[]
    for wd in sorted((root/"mediated").iterdir()):
        arm=wd.name.split("-")[-1]
        if arm not in ("default","onestep"):
            continue
        for n in range(3):
            if not (wd/f"{n}-final.json").exists():
                break
            case,files,_=sources(wd,n,"final")
            phases={s:load(wd/f"{n}-{s}.json") for s in ("read","draft","probe","final")}
            records.append({"worker":wd.name,"attempt":n,"files":files,"checks":assess(case,files),
                            "feedback":load(wd/f"{n-1}-feedback.json") if n else [],"phases":phases})
    (HERE/"observations.json").write_text(json.dumps(records,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return records


def summarize(records):
    for arm in ("default","onestep"):
        selected=[r for r in records if r["worker"].endswith("-"+arm)]
        first=[r for r in selected if r["attempt"]==0]
        last={r["worker"]:r for r in selected}
        def counts(rows,prefix):
            return [sum(v for r in rows for k,v in r["checks"].items() if k.startswith(prefix)),
                    sum(1 for r in rows for k in r["checks"] if k.startswith(prefix))]
        seconds=[]
        tokens={k:0 for k in ("input_tokens","cached_input_tokens","output_tokens")}
        for r in selected:
            elapsed=0
            for stage in ("read","draft","final"):
                phase=r["phases"][stage]
                elapsed+=phase["seconds"]
                for k in tokens:
                    tokens[k]+=(phase.get("usage") or {}).get(k,0)
            if r["attempt"]==0:
                seconds.append(elapsed)
        print(arm,{"defective":sum(not all(r["checks"].values()) for r in first),
              "caller_clean":sum(all(v for k,v in r["checks"].items() if k.startswith("legacy.")) for r in first),
              "legacy_assertions":counts(first,"legacy."),"feature_assertions":counts(first,"feature."),
              "corrections":{k:v["attempt"] if all(v["checks"].values()) else None for k,v in last.items()},
              "median_first_seconds":round(statistics.median(seconds),1),"tokens":tokens})
        for r in selected:
            print(r["worker"],r["attempt"],[k for k,v in r["checks"].items() if not v])


if __name__=="__main__":
    summarize(collect(Path(sys.argv[1])) if len(sys.argv)>1 else load(HERE/"observations.json"))
