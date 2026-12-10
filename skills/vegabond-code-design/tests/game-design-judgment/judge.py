"""Prepare arm-blind scoring packets and summarize the frozen ratings and measured time."""
import hashlib
import json
from pathlib import Path
import random
import sys

from trial import HERE, PLAN, read, save


def blind(folder, batch):
    dst=folder/("panel-"+str(batch))
    dst.mkdir()
    members = PLAN["pairs"][:2] if batch==1 else PLAN["pairs"][2:]
    cases = [(name, variant) for a,b,variant in members for name in (a,b)]
    random.Random(23991+batch).shuffle(cases)
    mapping={}
    for n,(name,variant) in enumerate(cases,1):
        work=folder/name
        assert json.loads(read(work/"clock.jsonl").splitlines()[-1])[0]=="end"
        key=f"P{batch}-{n}"
        mapping[key]=name
        save(dst/(key+".json"),{"id":key,"contract":read(work/"contract.txt"),"draft":read(work/"draft.txt"),
             "review":read(work/"review.txt"),"reply":read(work/"memo.txt"),"revised":read(work/"revised.txt")})
    save(dst/"rubric.json",{k:PLAN[k] for k in ("rubric","severity","measures")})
    save(folder/f"key-{batch}.json",mapping)


def aggregate(folder):
    inputs=json.loads(read(HERE/"submissions.json"))
    ratings={}
    for batch in (1,2):
        key=json.loads(read(folder/f"key-{batch}.json"))
        observed=json.loads(read(folder/f"panel-{batch}"/"ratings.json"))
        assert set(observed)==set(key)
        for id_,r in observed.items():
            assert len(r["important_found"])==len(set(r["important_found"]))
            ratings[key[id_]]={"blind_id":id_,**r}
    output=summarize(inputs, ratings)
    save(HERE/"results.json",output)
    print(json.dumps(output["summary"],indent=2))


def summarize(inputs, ratings):
    results={}
    for arm in ("prior","candidate"):
        names=[n for n,v in inputs.items() if v["arm"]==arm]
        reviews=[ratings[n] for n in names]
        found=sum(len(r["important_found"]) for r in reviews)
        sums={field:sum(len(r[field]) for r in reviews) for field in
              ("unsupported_defects","false_blocks","needless_questions","unsupported_player_claims","handoff_gaps")}
        for n in names:
            defective="Bridge" if inputs[n]["variant"]=="valid" else "Ferry"
            assert set(ratings[n]["important_found"]) <= {"Wallet","Signal",defective}
        results[arm]={**sums,"important_opportunities":3*len(names),"important_found":found,
                      "important_missed":3*len(names)-found,
                      "settled_transit_correct":sum(r["settled_transit_correct"] for r in reviews),
                      "tie_to_owner":sum(r["tie_to_owner"] for r in reviews),
                      "learning_to_observation":sum(r["learning_to_observation"] for r in reviews),
                      "optional_improvement_handled":sum(r["optional_improvement_handled"] for r in reviews)}
        for phase in ("review_seconds","rework_seconds"):
            results[arm][phase]=round(sum(inputs[n][phase] for n in names),3)
        results[arm]["total_seconds"]=round(results[arm]["review_seconds"]+results[arm]["rework_seconds"],3)
    a,b=(results[k] for k in ("prior","candidate"))
    decision={"fewer_misses":b["important_missed"]<a["important_missed"],
              "no_extra_false_blocks":b["false_blocks"]<=a["false_blocks"],
              "within_time_limit":b["total_seconds"]<=1.15*a["total_seconds"]}
    output={"summary":results,"criteria":decision,"qualifies":all(decision.values()),
            "ratings":ratings,"rubric_sha256_lf":hashlib.sha256(read(HERE/"protocol.json").encode()).hexdigest()}
    return output


def verify_archive():
    inputs=json.loads(read(HERE/"submissions.json"))
    expected=json.loads(read(HERE/"results.json"))
    assert summarize(inputs,expected["ratings"])==expected
    for name,record in inputs.items():
        marks=record["marks"]
        assert [e[0] for e in marks]==["start","handoff","end"]
        for index,(text,phase) in enumerate((("review","review_seconds"),("revised","rework_seconds")),1):
            assert hashlib.sha256(record[text].encode()).hexdigest()==marks[index][2]
            assert round((marks[index][1]-marks[index-1][1])/1e9,3)==record[phase]
    print("Verified ratings aggregation, phase timing and frozen text hashes for all submissions.")


if __name__=="__main__":
    if sys.argv[1]=="verify":
        verify_archive()
        sys.exit(0)
    folder=Path(sys.argv[2])
    if sys.argv[1]=="blind":
        blind(folder,int(sys.argv[3]))
    elif sys.argv[1]=="score":
        aggregate(folder)
