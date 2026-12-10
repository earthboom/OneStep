"""Stage the two policy arms and capture anonymized game-design review submissions."""
import hashlib
import json
from pathlib import Path
from io import BytesIO
import shutil
import subprocess
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PLAN = json.loads((HERE / "protocol.json").read_text(encoding="utf8"))
REVIEW = Path("skills/vegabond-code-design/references/review.md")


def read(p):
    return p.read_text(encoding="utf-8-sig")


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def common_guides():
    snapshot=json.loads(read(HERE/"guide-snapshot.json"))
    archive=subprocess.check_output(["git","archive","--format=zip",snapshot["revision"],"--",*snapshot["include"]],cwd=ROOT)
    guides={}
    with ZipFile(BytesIO(archive)) as zipped:
        for name in zipped.namelist():
            if name.endswith("/"):
                continue
            lines=zipped.read(name).decode().replace("\r\n","\n").splitlines(keepends=True)
            for i,j,text in reversed(snapshot["changes"].get(name, [])):
                lines[i:j]=text.splitlines(keepends=True)
            guides[name]="".join(lines)
    digests={name:hashlib.sha256(text.encode()).hexdigest() for name,text in guides.items()}
    assert hashlib.sha256(json.dumps(digests,sort_keys=True).encode()).hexdigest()==snapshot["normalized_manifest_sha256"]
    return guides


def stage(folder):
    guides=common_guides()
    for prior, candidate, variant in PLAN["pairs"]:
        for name in (prior, candidate):
            dest = folder / name
            dest.mkdir(parents=True)
            for rel,text in guides.items():
                target=dest/rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text,encoding="utf8")
            if name == candidate:
                path = dest / REVIEW
                path.write_text(read(path).rstrip()+"\n\n"+read(HERE/"proposal.txt").strip()+"\n",encoding="utf8")
            (dest/"contract.txt").write_text(read(HERE/"contract.txt").replace("@TRANSIT@",PLAN["variants"][variant]),encoding="utf8")
            for filename in ("draft.txt","memo.txt","meter.py"):
                shutil.copyfile(HERE/filename,dest/filename)


def capture(folder):
    result = {}
    for prior,candidate,variant in PLAN["pairs"]:
        for name in (prior,candidate):
            dest=folder/name
            times=[json.loads(line) for line in read(dest/"clock.jsonl").splitlines()]
            assert [e[0] for e in times]==["start","handoff","end"]
            review=read(dest/"review.txt")
            assert hashlib.sha256(review.encode()).hexdigest()==times[1][2]
            handoff=read(dest/"revised.txt")
            assert hashlib.sha256(handoff.encode()).hexdigest()==times[2][2]
            result[name]={"arm":"prior" if name==prior else "candidate","variant":variant,
                          "review_seconds":round((times[1][1]-times[0][1])/1e9,3),
                          "rework_seconds":round((times[2][1]-times[1][1])/1e9,3),
                          "marks":times,"guide_hash":hashlib.sha256(read(dest/REVIEW).encode()).hexdigest(),
                          "review":review,"revised":handoff}
    save(HERE/"submissions.json",result)


if __name__=="__main__":
    operation, folder=sys.argv[1:]
    {"stage":stage,"capture":capture}[operation](Path(folder))
