"""Compare a scratch re-run of audit_adapted.py with the original evidence and the frozen JSON.
usage: compare.py SCRATCH_DIR   (expects salida.txt, comparison.json, montsec_salida.txt there)
Numeric tolerance: ATOL=1e-9 absolute (floating-point only; counts must match exactly)."""
import json, re, sys
from pathlib import Path
ATOL = 1e-9
here = Path(__file__).resolve().parent
repo = next(p for p in here.parents if (p / 'PROTOCOLO_v1.0.md').exists())
scr = Path(sys.argv[1])
NUM = re.compile(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?')
fails = []

def cmp_text(a, b, name, skip=()):
    la, lb = a.splitlines(), b.splitlines()
    if len(la) != len(lb): fails.append(f'{name}: line count {len(la)} vs {len(lb)}'); return
    for i, (x, y) in enumerate(zip(la, lb), 1):
        if x.startswith(skip): continue
        if NUM.sub('#', x) != NUM.sub('#', y): fails.append(f'{name}:{i} text differs'); continue
        for u, v in zip(NUM.findall(x), NUM.findall(y)):
            if abs(float(u) - float(v)) > ATOL: fails.append(f'{name}:{i} {u} vs {v}')

def cmp_json(a, b, path, name):
    if isinstance(a, dict):
        if a.keys() != b.keys(): fails.append(f'{name}{path} keys differ'); return
        for k in a: cmp_json(a[k], b[k], f'{path}/{k}', name)
    elif isinstance(a, list):
        if len(a) != len(b): fails.append(f'{name}{path} len'); return
        for i, (x, y) in enumerate(zip(a, b)): cmp_json(x, y, f'{path}[{i}]', name)
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > ATOL: fails.append(f'{name}{path} {a} vs {b}')
    elif a != b: fails.append(f'{name}{path} {a!r} vs {b!r}')

orig = here / 'original'
# differences-vs-saved lines are float noise (~1e-15): compared with the same tolerance
cmp_text((orig / 'salida.txt').read_text(), (scr / 'salida.txt').read_text(), 'salida.txt')
new = json.loads((scr / 'comparison.json').read_text())
cmp_json(json.loads((orig / 'comparison.json').read_text()), new, '', 'comparison.json')
frozen = json.loads((repo / 'results/stage2/results.json').read_text())['primary']
cmp_json(frozen, new['guardado'], '', 'frozen results.json[primary] vs guardado')
cmp_json({k: frozen[k] for k in ('ci90', 'ci95', 'valid_boot', 'decision')},
         {k: new['actual'][k] for k in ('ci90', 'ci95', 'valid_boot', 'decision')}, '', 'frozen vs actual (reproduction of frozen bootstrap)')
if (scr / 'montsec_salida.txt').exists():
    # no original output exists for dust_montsec_audit.py: structural checks against samples.csv only
    t = (scr / 'montsec_salida.txt').read_text()
    for must in ('MSC-58.0', 'MSC-60.0', 'MSC-64.0', 'MSC-138.0', '11 8 [\'MSC-138.0\', \'MSC-58.0\', \'MSC-60.0\']'):
        if must not in t: fails.append(f'montsec_salida missing {must}')
print('FAIL' if fails else 'PASS', f'(ATOL={ATOL})')
for f in fails: print(' -', f)
sys.exit(1 if fails else 0)
