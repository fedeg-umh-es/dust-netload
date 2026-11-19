"""Stage-2 bootstrap exploratory diagnostic (ADAPTED copy: repo root auto-located, outputs to --scratch).
Logic identical to original/audit.py; only the two path lines changed."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

import argparse
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--scratch', required=True, help='output directory (must not be inside results/ or data/)')
args = ap.parse_args()
repo = next(p for p in Path(__file__).resolve().parents if (p / 'PROTOCOLO_v1.0.md').exists())
out = Path(args.scratch)
out.mkdir(parents=True, exist_ok=True)
s = pd.read_csv(repo / 'results/stage2/samples.csv')
with (repo / 'results/stage2/results.json').open() as f:
    saved = json.load(f)['primary']
Y = 'e_q50_w31'
B, SEED = 10000, 20261015
remove_three = {'MSC-58.0', 'MSC-60.0', 'MSC-138.0'}

def groups(df):
    result = {}
    for station, d in df.groupby('station'):
        rows = []
        for episode, g in d.groupby('episode'):
            z = g[g.stratum.isin(['high', 'low'])].dropna(subset=[Y])
            hi, lo = z[z.stratum == 'high'][Y], z[z.stratum == 'low'][Y]
            rows.append((episode, len(hi), len(lo), hi.sum(), lo.sum()))
        result[station] = pd.DataFrame(rows, columns=['episode','nh','nl','sh','sl'])
    return result

all_groups = groups(s)
print('INVENTARIO DE EPISODIOS (sin contribución: ninguna fila high/low con e disponible)')
for station, g in all_groups.items():
    empty = g[(g.nh + g.nl) == 0]
    print(station, 'total=', len(g), 'con_contribucion=', len(g)-len(empty), 'sin_contribucion=', len(empty))
    print('sin_contribucion:', ', '.join(empty.episode))

def run(label, gr):
    rng = np.random.default_rng(SEED)
    vals = np.full(B, np.nan)
    zero = {k: np.zeros(B, dtype=int) for k in gr}
    for b in range(B):
        totals = []
        for st, g in gr.items():
            a = g[['nh','nl','sh','sl']].to_numpy()
            selected = a[rng.integers(0, len(a), len(a))]
            zero[st][b] = np.count_nonzero(selected[:,0] + selected[:,1] == 0)
            totals.append(selected.sum(axis=0))
        arr = np.asarray(totals)
        nh, nl, sh, sl = arr.T
        n = nh + nl
        denom = np.sum(np.divide(nh * nl, n, out=np.zeros_like(n), where=n != 0))
        numerator = np.sum(np.divide(nl * sh - nh * sl, n, out=np.zeros_like(n), where=n != 0))
        # OLS design also requires both stations to occur in the usable data and full rank.
        if denom > 0 and np.all(n > 0):
            vals[b] = numerator / denom
    finite = vals[np.isfinite(vals)]
    ci95 = np.percentile(finite, [2.5, 97.5]).tolist()
    ci90 = np.percentile(finite, [5, 95]).tolist()
    delta = saved['delta']
    decision = ('efecto_relevante' if (ci95[0] > 0 or ci95[1] < 0) and abs(delta) >= 5 else
                'efecto_pequeno' if (ci95[0] > 0 or ci95[1] < 0) and ci90[0] > -5 and ci90[1] < 5 else
                'equivalencia' if ci90[0] > -5 and ci90[1] < 5 else 'no_concluyente')
    print('\n', label)
    print('episodios_por_estacion:', {k:len(v) for k,v in gr.items()})
    print('bootstrap_validos:', len(finite), 'invalidos:', B-len(finite))
    print('ci90:', ci90, 'ci95:', ci95, 'decision:', decision)
    for st, counts in zero.items():
        print(st, 'selecciones_sin_contribucion_media:', counts.mean(), 'min:', counts.min(), 'max:', counts.max(), 'replicas_con_alguna:', int((counts > 0).sum()))
    return {'valid_boot':len(finite), 'ci90':ci90, 'ci95':ci95, 'decision':decision}

original = run('actual', all_groups)
without_three = {k: g[~g.episode.isin(remove_three)].reset_index(drop=True) for k,g in all_groups.items()}
three = run('sin los tres episodios MSC', without_three)
contributing = {k: g[(g.nh + g.nl) > 0].reset_index(drop=True) for k,g in all_groups.items()}
only = run('solo episodios con filas que aportan', contributing)
print('\nRESULTADO ORIGINAL GUARDADO EN JSON')
print(json.dumps(saved, ensure_ascii=False))
print('diferencias_actual_vs_guardado_ci90:', np.array(original['ci90']) - np.array(saved['ci90']))
print('diferencias_actual_vs_guardado_ci95:', np.array(original['ci95']) - np.array(saved['ci95']))
(out / 'comparison.json').write_text(json.dumps({'guardado':saved, 'actual':original, 'sin_tres':three, 'solo_contribuyentes':only}, indent=2, ensure_ascii=False)+'\n')
