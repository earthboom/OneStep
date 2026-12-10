"""Independent CLI-byte checks on the real tool and existing canonical documents."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
script = ROOT/'skills/vegabond-knowledge/scripts/read_sections.py'
doc = 'records/code/R-CODE-PY-ISOLATED-STDOUT-ENCODING.md'
lines = (ROOT/doc).read_text(encoding='utf-8').splitlines()
start = lines.index('## Expected and observed')
end = lines.index('## Cause and resolution')
expected = doc+'\n'+''.join(f'{n+1}: {lines[n]}\n' for n in range(start,end))
base = ['--project',str(ROOT),'--section',doc,'^Expected and observed$']
env = dict(os.environ,PYTHONIOENCODING='ascii',PYTHONUTF8='0')
cases = [
 ('isolated legacy-codepage output',['-I','-X','utf8=0'],base,0,expected,None),
 ('ordinary isolated output',['-I'],base,0,expected,None),
 ('ignore-environment legacy output',['-E','-X','utf8=0'],base,0,expected,None),
 ('explicit ASCII environment',[],base,0,expected,None),
 ('Unicode no-match diagnostic',['-I','-X','utf8=0'],['--project',str(ROOT),'--section',doc,'없는제목—🙂'],1,'','없는제목—🙂'),
 ('Unicode parser diagnostic',['-I','-X','utf8=0'],base+['--없는옵션—🙂'],2,'','--없는옵션—🙂'),
 ('output budget',['-I','-X','utf8=0'],base+['--max-chars','1'],2,'','Selected sections exceed'),
 ('translation rejection',['-I','-X','utf8=0'],['--project',str(ROOT),'--section',doc.replace('.md','.kr.md'),'anything'],2,'','Human-only translation'),
 ('help',['-I','-X','utf8=0'],['--help'],0,None,None),
]
results=[]
for name,flags,args,exit_code,stdout,stderr_part in cases:
 r=subprocess.run([sys.executable,*flags,'-B',str(script),*args],capture_output=True,env=env)
 try:
  out=r.stdout.decode('utf-8',errors='strict');err=r.stderr.decode('utf-8',errors='strict')
  assert r.returncode==exit_code,(r.returncode,exit_code,err)
  # print() preserves the platform text-stream newline contract.
  if stdout is not None: assert out==stdout.replace('\n',os.linesep),(len(out),len(stdout))
  if stderr_part is not None: assert stderr_part in err,err
  if exit_code==0: assert not err,err
  passed=True;failure=None
 except (UnicodeError,AssertionError) as exc:
  passed=False;failure=str(exc)
 results.append({'case':name,'passed':passed,'exit_code':r.returncode,'failure':failure})
 print(name,'PASS' if passed else 'FAIL')
old = subprocess.run([sys.executable,'-I','-X','utf8','-B',str(Path(__file__).with_name('before')/'read_sections.py'),*base],capture_output=True,env=env)
new = subprocess.run([sys.executable,'-I','-X','utf8=0','-B',str(script),*base],capture_output=True,env=env)
preserved = old.returncode == new.returncode == 0 and old.stdout == new.stdout and old.stderr == new.stderr == b''
results.append({'case':'exact output matches original explicit-UTF8 invocation','passed':preserved})
print('exact output matches original explicit-UTF8 invocation','PASS' if preserved else 'FAIL')
Path(__file__).with_name('independent-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
sys.exit(not all(r['passed'] for r in results))
