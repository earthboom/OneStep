"""Compare two helper versions on isolated copies of one real corpus.

Usage: python compare_retrieval_repair.py FROZEN_CORPUS BEFORE_SCRIPTS OUTPUT
Never reads translations. Copies only their existence as empty test stubs.
Measures caller wall time through JSON decoding; alternates version order.
"""
import hashlib
import json
import math
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
source, before, out = [Path(p).resolve() for p in sys.argv[1:]]
assert out.is_relative_to(ROOT / '.cache/onestep')
out.mkdir(parents=True, exist_ok=True)
versions = {'before': before / 'search.py', 'after': ROOT / 'skills/vegabond-knowledge/scripts/search.py'}
corpora = {}
for name in versions:
    target = out / (name + '-corpus')
    assert not target.exists(), 'Use a new output directory for a cold comparison'
    for store in ('knowledge', 'records'):
        for path in (source / store).rglob('*.md'):
            dest = target / path.relative_to(source)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(b'' if path.name.endswith('.kr.md') else path.read_bytes())
    corpora[name] = target
workload = json.loads((HERE / 'session-cases.json').read_text(encoding='utf-8'))['cases']
fresh = json.loads((HERE / '2026-11-30-final-probes.json').read_text(encoding='utf-8'))['cases']
cases = workload + fresh

def options(case):
    args = ['--query', case['query'], '--limit', str(case.get('limit', 3))]
    for domain in case.get('domains', [case['domain']] if 'domain' in case else []):
        args += ['--domain', domain]
    return args + ['--store', case.get('store', 'both')]

def invoke(name, command, args):
    start = time.perf_counter()
    proc = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(versions[name]), command,
                           '--project', str(corpora[name]), *args], capture_output=True, timeout=90)
    data = json.loads(proc.stdout.decode('utf-8'))
    wall = (time.perf_counter() - start) * 1000
    assert proc.returncode == 0, (name, data, proc.stderr)
    return {'wall_ms': wall, 'data': data}

def summary(rows):
    values = sorted(row['wall_ms'] for row in rows)
    return dict(n=len(values), median_ms=statistics.median(values),
                p95_ms=values[math.ceil(len(values)*.95)-1], max_ms=max(values),
                canonical_reads=sum(row['data'].get('index', {}).get('read_files', 0) for row in rows))

result = {'environment': {'python': sys.version, 'platform': platform.platform()},
          'corpus_hashes': {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in source.rglob('*.md') if not p.name.endswith('.kr.md') and '.cache' not in p.relative_to(source).parts},
          'versions': {name: {'hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in script.parent.iterdir() if p.suffix in ('.py', '.json')}}
                       for name, script in versions.items()}, 'cases': cases}
for name in versions:
    result['versions'][name]['cold'] = invoke(name, 'search', options(cases[0]))
    result['versions'][name]['warm_cli'] = []
    result['versions'][name]['sessions'] = []
for index, case in enumerate(cases):
    for name in (list(versions) if index % 2 == 0 else list(reversed(versions))):
        result['versions'][name]['warm_cli'].append(invoke(name, 'search', options(case)))
print('Fresh processes complete', flush=True)
for round_number in range(3):
    children = {}
    rows = {name: [] for name in versions}
    try:
        for index, case in enumerate(cases):
            for name in (list(versions) if index % 2 == 0 else list(reversed(versions))):
                start = time.perf_counter()
                if name not in children:
                    children[name] = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(versions[name]),
                        'session', '--project', str(corpora[name])], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE)
                child = children[name]
                child.stdin.write((json.dumps(options(case), ensure_ascii=False) + '\n').encode('utf-8'))
                child.stdin.flush()
                data = json.loads(child.stdout.readline().decode('utf-8'))
                rows[name].append({'wall_ms': (time.perf_counter()-start)*1000, 'data': data})
                assert data['ok'], data
        for name, child in children.items():
            child.stdin.close()
            child.wait(timeout=30)
            assert child.returncode == 0, child.stderr.read()
            assert [[h['id'] for h in row['data']['results']] for row in rows[name]] == [
                [h['id'] for h in row['data']['results']] for row in result['versions'][name]['warm_cli']]
            result['versions'][name]['sessions'].append(rows[name])
    finally:
        for child in children.values():
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)
    print('Session round', round_number + 1, flush=True)
for name in versions:
    version = result['versions'][name]
    version['natural_probes'] = invoke(name, 'search', [arg for case in json.loads(
        (HERE.parent / 'natural_language_cases.json').read_text(encoding='utf-8'))['cases']
        for arg in ['--query', case['query']]] + ['--limit', '3'])
    version['summaries'] = {'cold_ms': version['cold']['wall_ms'],
        'warm_cli': summary(version['warm_cli']), 'fresh_question_cli': summary(version['warm_cli'][len(workload):]),
        'sessions': [summary(rows) for rows in version['sessions']],
        'fresh_question_sessions': [summary(rows[len(workload):]) for rows in version['sessions']]}
    print(name, json.dumps(version['summaries']), flush=True)
(out / 'measurements.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('Saved', out / 'measurements.json', flush=True)
