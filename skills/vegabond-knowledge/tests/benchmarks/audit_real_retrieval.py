"""Measure the real search CLI on a frozen corpus; never alter live stores.

Usage: python audit_real_retrieval.py CORPUS OUTPUT_DIRECTORY
Outputs retain complete search replies. Fresh probes and recovery are separate.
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
SCRIPT = ROOT / 'skills/vegabond-knowledge/scripts/search.py'
CORPUS, OUT = [Path(p).resolve() for p in sys.argv[1:]]
assert CORPUS.is_relative_to(ROOT / '.cache/onestep'), 'Use an isolated corpus under .cache/onestep'
OUT.mkdir(parents=True, exist_ok=True)
probes = json.loads((HERE / '2026-11-30-probes.json').read_text(encoding='utf-8'))['cases']
workload = json.loads((HERE / 'session-cases.json').read_text(encoding='utf-8'))['cases']

def invoke(command, *args):
    start = time.perf_counter()
    p = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(SCRIPT), command,
                        '--project', str(CORPUS), *args], capture_output=True, timeout=90)
    data = json.loads(p.stdout.decode('utf-8'))
    wall = (time.perf_counter() - start) * 1000
    return {'wall_ms': wall, 'exit_code': p.returncode, 'reply_bytes': len(p.stdout), 'data': data}

def options(case, query=None, scoped=True):
    args = ['--query', query or case['query'], '--limit', str(case.get('limit', 3))]
    if scoped:
        for domain in case.get('domains', [case['domain']] if 'domain' in case else []):
            args += ['--domain', domain]
        args += ['--store', case.get('store', 'both')]
    return args

def summary(rows):
    values = sorted(r['wall_ms'] for r in rows)
    return {'n': len(values), 'median_ms': statistics.median(values),
            'p95_ms': values[math.ceil(len(values) * .95) - 1] if len(values) >= 50 else None,
            'min_ms': min(values), 'max_ms': max(values),
            'canonical_reads': sum(r['data'].get('index', {}).get('read_files', 0) for r in rows),
            'helper_median_ms': statistics.median(r['data']['elapsed_ms'] for r in rows)}

result = {'python': sys.version, 'platform': platform.platform(),
          'script_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in SCRIPT.parent.iterdir() if p.suffix in ('.py', '.json')},
          'cold': invoke('search', *options(workload[0]))}
print('Cold first request ms', round(result['cold']['wall_ms'], 1), flush=True)
result['regressions'] = {}
for filename in ['retrieval_cases.json', 'plausibility_retrieval_cases.json']:
    result['regressions'][filename] = invoke('evaluate', '--cases', str(HERE.parent / filename))
    data = result['regressions'][filename]['data']
    print(filename, data.get('passed'), '/', data.get('total'), flush=True)

result['probes'] = []
for case in probes:
    row = {'case': case}
    for mode, query, scoped in [('raw', case['query'], False), ('scoped', case['query'], True),
                                ('focused', case['focused'], True)]:
        row[mode] = invoke('search', *options(case, query, scoped))
    result['probes'].append(row)
    print('Probe', case['name'], [h['id'] for h in row['raw']['data'].get('results', [])], flush=True)

result['no_cache'] = [invoke('search', *options(c), '--no-cache') for c in workload[:3]]
result['warm_cli'] = [invoke('search', *options(c)) for c in workload]
print('Warm CLI', summary(result['warm_cli']), flush=True)
result['sessions'] = []
for round_number in range(3):
    start = time.perf_counter()
    child = subprocess.Popen([sys.executable, '-B', '-X', 'utf8', str(SCRIPT), 'session',
                              '--project', str(CORPUS)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE)
    rows = []
    try:
        for index, case in enumerate(workload):
            if index:
                start = time.perf_counter()
            child.stdin.write((json.dumps(options(case), ensure_ascii=False) + '\n').encode('utf-8'))
            child.stdin.flush()
            raw = child.stdout.readline()
            data = json.loads(raw.decode('utf-8'))
            rows.append({'wall_ms': (time.perf_counter() - start) * 1000,
                         'reply_bytes': len(raw), 'data': data})
        child.stdin.close()
        child.wait(timeout=30)
        assert child.returncode == 0, child.stderr.read().decode('utf-8')
    finally:
        if child.poll() is None:
            child.terminate()
            child.wait(timeout=10)
    result['sessions'].append(rows)
    print('Session', round_number + 1, summary(rows), flush=True)
    assert [[h['id'] for h in r['data']['results']] for r in rows] == [
        [h['id'] for h in r['data']['results']] for r in result['warm_cli']]

# Change only an isolated copy and prove the next lookup refreshes its body.
target = CORPUS / 'records/code/R-CODE-PY-ISOLATED-STDOUT-ENCODING.md'
original = target.read_bytes()
try:
    target.write_bytes(original + b'\nretrievalauditfreshness20261130\n')
    result['freshness_changed'] = invoke('search', '--query', 'retrievalauditfreshness20261130', '--limit', '3')
finally:
    target.write_bytes(original)
result['freshness_restored'] = invoke('search', '--query', 'retrievalauditfreshness20261130', '--limit', '3')
assert result['freshness_changed']['data']['results'][0]['id'] == 'R-CODE-PY-ISOLATED-STDOUT-ENCODING'
assert not result['freshness_restored']['data']['results']
result['summaries'] = {'warm_cli': summary(result['warm_cli']),
                       'no_cache': summary(result['no_cache']),
                       'sessions': [summary(rows) for rows in result['sessions']]}
(OUT / 'measurements.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('Saved', OUT / 'measurements.json', flush=True)
