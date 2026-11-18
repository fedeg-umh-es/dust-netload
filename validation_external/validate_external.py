"""Verificación reproducible de la reconstrucción del descuento oficial (El Pinós, Montseny).

No calcula ningún error del método ni ningún estimando del protocolo.
Uso: python validate_external.py --querol <Supplementary net dust contributions Spain.xlsx> [--dir <carpeta con los CSV y pipeline.py>]
Sale con código 1 si alguna comprobación no coincide con lo registrado en DECISIONES, fila 63.
"""
import argparse, hashlib, os, sys
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--querol', required=True)
ap.add_argument('--dir', default=os.path.dirname(os.path.abspath(__file__)))
a = ap.parse_args()
sys.path.insert(0, a.dir)
from pipeline import perc40, netload  # noqa: E402

fails = []
def check(nombre, obtenido, esperado):
    ok = obtenido == esperado
    print(f"{'OK ' if ok else 'FALLO'} | {nombre}: obtenido {obtenido} | esperado {esperado}")
    if not ok:
        fails.append(nombre)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# --- 0. Integridad de los ficheros versionados
EXPECT = {
    'pipeline.py': 'b3c3ed4ef1ca849b1363b547f9c7c7245f36e3c9a5397735fb36df8717aa0324',
    'parse_levante.py': 'd03e1a95fe538c0222b73edb144a534c39b94902d7357652537d51093c20d6e1',
    'pm10_diario_el_pinos_2013_2025.csv': '9a82362058aa33bbc340d24656f1c7cc7aeafe2870e0da87acf1871ee194d4fb',
    'dias_africanos_levante_2015_2024.csv': 'd24edf2219e435c25c83ad3a734d8268a974c6055f468f89021b17cbbbf3c39e',
}
for f, h in EXPECT.items():
    check(f'sha256 {f}', sha(os.path.join(a.dir, f)), h)

# --- 1. Querol: El Pinós (E Iberia) y Montseny (NE Iberia)
def leer(hoja, cols):
    d = pd.read_excel(a.querol, sheet_name=hoja, header=None, skiprows=2).rename(columns=cols)[list(cols.values())]
    d['date'] = pd.to_datetime(d['date'], errors='coerce'); d = d[d.date.notna()]
    d = d.drop_duplicates('date').set_index('date').sort_index().asfreq('D')
    for c in d: d[c] = pd.to_numeric(d[c], errors='coerce')
    return d

pin = leer('E Iberia', {0: 'date', 4: 'pm10', 18: 'sin', 32: 'p', 47: 'ndl'})
dust_q = pin.pm10.notna() & pin.sin.isna()

# --- 2. PM10 de la EEA frente a Querol
eea = pd.read_csv(os.path.join(a.dir, 'pm10_diario_el_pinos_2013_2025.csv'), parse_dates=['fecha']).set_index('fecha').pm10_ugm3
m = pd.concat([eea.rename('eea'), pin.pm10.rename('q')], axis=1).dropna()
m = m[m.index.year <= 2016]
check('días comunes EEA-Querol 2013-2016', len(m), 1333)
check('diferencia máxima EEA-Querol (µg/m3)', float(np.abs(m.eea - m.q).max()), 0.0)

# --- 3. PERC 40 reproducido a partir de SIN NAF de Querol
p = perc40(pin.sin); ok = pin.p.notna() & p.notna()
check('PERC40 El Pinós: días comparables', int(ok.sum()), 2534)
check('PERC40 El Pinós: días idénticos', int((p[ok] == pin.p[ok]).sum()), 2534)

# --- 4. Cadena completa desde PM10 y calendario de Querol, 2013-2016
p2, nd = netload(pin.pm10, dust_q)
dd = dust_q & (pin.index >= '2013-01-01')
check('días con polvo 2013-2016 (PM10 sin valor SIN NAF)', int(dd.sum()), 298)
check('PERC40 idéntico en días con polvo', int((p2[dd] == pin.p[dd]).sum()), 298)
iguales = np.isclose(nd[dd], pin.ndl[dd].fillna(0), atol=1e-9)
check('polvo neto idéntico a Querol', int(iguales.sum()), 286)
dif = [d.strftime('%Y-%m-%d') for d in nd[dd].index[~iguales]]
check('días con diferencia', dif, ['2015-09-03', '2016-07-03', '2016-07-04', '2016-07-05', '2016-07-07', '2016-07-08',
                                    '2016-07-09', '2016-07-10', '2016-07-11', '2016-07-12', '2016-10-17', '2016-10-18'])
check('polvo neto de Querol > PM10 (imposible) en días con polvo', int(((pin.ndl > pin.pm10) & dust_q).sum()), 2)

# --- 5. Calendario de Levante (MITECO/CSIC) frente a Querol, 2015-2016
lev = pd.read_csv(os.path.join(a.dir, 'dias_africanos_levante_2015_2024.csv'), parse_dates=['fecha'])
check('días Levante 2015-2024', len(lev), 976)
check('días Levante por año', lev.fecha.dt.year.value_counts().sort_index().tolist(), [87, 91, 111, 103, 93, 94, 93, 129, 65, 110])
L = set(lev.fecha)
ev = (pin.index >= '2015-01-01') & (pin.index <= '2016-12-31')
dust_L = pd.Series(pin.index.isin(list(L)), index=pin.index)
cq = dust_q & ev; cL = dust_L & pin.pm10.notna() & ev
check('días con polvo y PM10 2015-2016: Querol', int(cq.sum()), 168)
check('días con polvo y PM10 2015-2016: Levante', int(cL.sum()), 168)
check('días en común', int((cq & cL).sum()), 168)
mix = dust_q.copy(); mix[ev] = dust_L[ev]
_, ndL = netload(pin.pm10, mix)
check('polvo neto con calendario Levante idéntico al de Querol (días comunes)', bool(np.isclose(ndL[cq & cL], nd[cq & cL]).all()), True)

# --- 6. Ventana en Montseny
mon = leer('NE Iberia', {0: 'date', 7: 'pm10', 18: 'sin', 29: 'p'})
for nombre, (wb, wa), esp in [('30 d (-14/+15)', (14, 15), 5336), ('31 d centrada', (15, 15), None)]:
    q = perc40(mon.sin, wb, wa); o = mon.p.notna() & q.notna()
    n_ok = int((q[o] == mon.p[o]).sum())
    print(f"INFO | Montseny {nombre}: idénticos {n_ok} de {int(o.sum())} ({100*n_ok/o.sum():.2f} %)")
    if esp is not None:
        check('Montseny 30 d (-14/+15): días idénticos', n_ok, esp)
        check('Montseny: días comparables', int(o.sum()), 5355)

print('\nRESULTADO:', 'TODO COINCIDE' if not fails else f'{len(fails)} FALLOS: {fails}')
sys.exit(1 if fails else 0)
