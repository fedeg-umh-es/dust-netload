"""Compare a scratch re-run of audit_adapted.py (stage 3) with the original evidence and the frozen results.json.
usage: compare.py SCRATCH_DIR   (expects salida.txt, inventario.csv, detalle_meses.json)
ATOL=1e-9 absolute for floats; counts, month lists and validity counts must match exactly."""
import ast, json, sys
import pandas as pd
from pathlib import Path
ATOL = 1e-9
here = Path(__file__).resolve().parent
repo = next(p for p in here.parents if (p / 'PROTOCOLO_v1.0.md').exists())
scr = Path(sys.argv[1]); orig = here / 'original'
fails = []

def cj(a, b, path, name):
    if isinstance(a, dict):
        if a.keys() != b.keys(): fails.append(f'{name}{path} keys'); return
        for k in a: cj(a[k], b[k], f'{path}/{k}', name)
    elif isinstance(a, list):
        if len(a) != len(b): fails.append(f'{name}{path} len'); return
        for i, (x, y) in enumerate(zip(a, b)): cj(x, y, f'{path}[{i}]', name)
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > ATOL: fails.append(f'{name}{path} {a} vs {b}')
    elif a != b: fails.append(f'{name}{path} {a!r} vs {b!r}')

# 1. detalle_meses.json (month lists + all counts, incl. bootstrap CIs) vs original
cj(json.loads((orig / 'detalle_meses.json').read_text()), json.loads((scr / 'detalle_meses.json').read_text()), '', 'detalle_meses.json')
# 2. inventario.csv vs original
a = pd.read_csv(orig / 'inventario.csv'); b = pd.read_csv(scr / 'inventario.csv')
if list(a.columns) != list(b.columns) or len(a) != len(b): fails.append('inventario.csv shape/columns')
else:
    for c in a.columns:
        for i in range(len(a)):
            x, y = a.at[i, c], b.at[i, c]
            if isinstance(x, str) and x.startswith(('{', '[')): cj(ast.literal_eval(x), ast.literal_eval(y), '', f'inventario.csv[{i}].{c}')
            elif pd.isna(x) != pd.isna(y): fails.append(f'inventario.csv[{i}].{c} NaN mismatch')
            elif not pd.isna(x) and (abs(x - y) > ATOL if isinstance(x, (int, float)) or hasattr(x, 'dtype') and x.dtype.kind in 'if' else x != y):
                fails.append(f'inventario.csv[{i}].{c} {x} vs {y}')
# 3. salida.txt (line-level, ignoring the final hash line which is checked below)
oa, ob = (orig / 'salida.txt').read_text().splitlines(), (scr / 'salida.txt').read_text().splitlines()
if len(oa) != len(ob): fails.append(f'salida.txt line count {len(oa)} vs {len(ob)}')
else:
    for i, (x, y) in enumerate(zip(oa, ob), 1):
        if x.startswith('  bootstrap'):
            cj(json.loads(x.split('bootstrap ', 1)[1]), json.loads(y.split('bootstrap ', 1)[1]), '', f'salida.txt:{i}')
        elif x != y: fails.append(f'salida.txt:{i} differs')
# 4. frozen results.json: reproduced bootstrap vs saved, for the 16 main+warm contrasts
saved = json.loads((repo / 'results/stage3/results.json').read_text())
det = json.loads((scr / 'detalle_meses.json').read_text()); inv = pd.read_csv(scr / 'inventario.csv')
n16 = 0
for r in json.loads(inv.to_json(orient='records')):
    if r['contraste'] not in ('primary', 'warm_season'): continue
    r['soporte'] = str(r['soporte'])
    s = saved['models'][r['modelo']][r['contraste']] if r['soporte'] == '7' else saved['sensitivity_27']['models'][r['modelo']][r['contraste']]
    o = ast.literal_eval(r['original_reproducido'])
    n16 += 1
    if o['valid'] != s['valid_boot']: fails.append(f"valid {r['soporte']}/{r['modelo']}/{r['contraste']}")
    for k in ('ci90', 'ci95'):
        for u, v in zip(o[k], s[k]):
            if abs(u - v) > ATOL: fails.append(f"{k} {r['soporte']}/{r['modelo']}/{r['contraste']} {u} vs {v}")
if n16 != 16: fails.append(f'expected 16 contrasts, found {n16}')
print('FAIL' if fails else 'PASS', f'(ATOL={ATOL}; {n16} primary/warm contrasts checked against frozen results.json)')
for f in fails[:40]: print(' -', f)
sys.exit(1 if fails else 0)
