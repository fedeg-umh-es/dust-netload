"""Montsec no-background samples diagnostic (ADAPTED copy: repo root auto-located). Prints to stdout; writes nothing."""
import sys
import numpy as np
import pandas as pd
from pathlib import Path
import argparse
argparse.ArgumentParser(description=__doc__).parse_args()  # no args; prints to stdout
repo = next(p for p in Path(__file__).resolve().parents if (p / 'PROTOCOLO_v1.0.md').exists())
sys.path.insert(0, str(repo))
import analysis_real as ar
s = pd.read_csv(repo / 'results/stage2/samples.csv', parse_dates=['date'])
bad = s[(s.station == 'MSC') & (s.stratum == 'high') & ~np.isfinite(s.e_q50_w31)]
r = ar._read_region(repo / 'data/raw/querol/Supplementary net dust contributions Spain.xlsx', 'NE Iberia')
t = ar.station_series(r, 'Montsec PM10')
for _, row in bad.iterrows():
    date = row['date']
    w = t.loc[date - pd.Timedelta(days=15):date + pd.Timedelta(days=15)]
    peers = s[(s.station == 'MSC') & (s.episode == row.episode)]
    print('\nFECHA', date.date(), 'EPISODIO', row.episode, 'f', row.f)
    print('ventana', w.index.min().date(), w.index.max().date(), 'dias', len(w), 'pm_validos', int(w.valid.sum()), 'polvo', int(w.dust.sum()), 'SIN_NAF_no_nulos', int(w['sin'].notna().sum()))
    print('PM', t.loc[date, 'pm'], 'MM', row.MM, 'net', row.net_q50_w31, 'e', row.e_q50_w31)
    print(peers[['date','stratum','MM','net_q50_w31','e_q50_w31']].to_string(index=False))
print('\nEpisodios MSC alta: total, con alguna e finita alta, sin e finita alta')
h = s[(s.station == 'MSC') & (s.stratum == 'high')]
print(h.episode.nunique(), h.loc[np.isfinite(h.e_q50_w31), 'episode'].nunique(), sorted(set(h.episode) - set(h.loc[np.isfinite(h.e_q50_w31), 'episode'])))
print('\nEpisodios MSC de filas excluidas con alguna fila high/low y e finita')
for ep in bad.episode.unique():
    z = s[(s.station == 'MSC') & (s.episode == ep) & s.stratum.isin(['high','low']) & np.isfinite(s.e_q50_w31)]
    print(ep, len(z), ', '.join(z.date.dt.strftime('%Y-%m-%d') + ':' + z.stratum))
