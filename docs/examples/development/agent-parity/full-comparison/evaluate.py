"""Inspect or evaluate trial receipts locally. Only public probe results go back before submission."""
import argparse
import ast
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from prepare_trial import P, PUBLIC
from replay import assess


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sources(wd, n, stage):
    case = wd.name.split("-")[0]
    files = P["cases"][case]["files"].copy()
    for i in range(n):
        files.update(load(wd / f"{i}-final.json")["reply"].get("files", {}))
    reply = load(wd / f"{n}-{stage}.json")["reply"]
    changed = reply.get("files", {})
    if not isinstance(changed, dict):
        changed = {}
    if not all(isinstance(k,str) and k.endswith(".py") and k[:-3].isidentifier()
               and isinstance(v,str) for k,v in changed.items()):
        raise ValueError("Invalid Python module mapping")
    files.update(changed)
    return case, files, reply


def inspect_code(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return ["INVALID SYNTAX"]
    return sorted({ast.unparse(node) for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))}
                  | {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Name) and node.func.id in
                     ("open","eval","exec","compile","__import__","getattr","setattr","globals","locals")}
                  | {node.attr for node in ast.walk(tree) if isinstance(node,ast.Attribute)
                     and node.attr.startswith("__")})


def verify(files,case,probe):
    def run(src):
        if not isinstance(src,str) or not src.strip():
            return {"status":"missing"}
        with tempfile.TemporaryDirectory() as directory:
            for name, body in files.items():
                (Path(directory)/name).write_text(body,encoding="utf-8")
            runner = "import sys\nsys.path.insert(0,sys.argv[1])\n" + src
            try:
                res = subprocess.run([sys.executable,"-I","-B","-",directory],input=runner,
                                     capture_output=True,text=True,timeout=10)
            except subprocess.TimeoutExpired:
                return {"status":"timeout"}
            return {"status":"pass" if not res.returncode else "fail",
                    "output":(res.stdout+res.stderr)[-550:]}
    return {"public":run(PUBLIC[case]), "requested_probe":run(probe)}


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("attempt",type=int)
    parser.add_argument("stage",choices=("draft","final"))
    parser.add_argument("mode",choices=("inspect","evaluate"))
    parser.add_argument("workers",nargs="+")
    a=parser.parse_args()
    results={}
    for worker in a.workers:
        wd=a.root/"mediated"/worker
        case,files,reply=sources(wd,a.attempt,a.stage)
        if a.mode=="inspect":
            results[worker]={name:inspect_code(body) for name,body in files.items()}
            if a.stage=="draft":
                probe=reply.get("probe","")
                results[worker]["probe"]=inspect_code(probe) if isinstance(probe,str) else ["non-string"]
        elif a.stage=="draft":
            results[worker]=verify(files,case,reply.get("probe"))
        else:
            results[worker]=assess(case,files)
    print(json.dumps(results))
