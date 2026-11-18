"""Extrae las fechas de episodios AFRICANOS por zona de las tablas mensuales de los informes MITECO.
Uso: python3 -I parse_levante.py <pdf> <anio> <salida.csv>
Salida: zona,fecha (una fila por día de episodio africano).
"""
import re, sys, csv, datetime as dt
import pdfplumber

MESES = ['ENERO','FEBRERO','MARZO','ABRIL','MAYO','JUNIO','JULIO','AGOSTO','SEPTIEMBRE','OCTUBRE','NOVIEMBRE','DICIEMBRE']
ZONAS = ['CANARIAS','SUROESTE','SURESTE','LEVANTE','CENTRO','NOROESTE','NORTE','NORESTE','BALEARES']
TOK = re.compile(r'^(\d{1,2})(?:-(\d{1,2}))?$')

def parse(pdf_path, year):
    out = {}          # (mes, zona) -> set(dias)
    log = []
    with pdfplumber.open(pdf_path) as pdf:
        for pi, p in enumerate(pdf.pages):
            words = p.extract_words()
            heads = [w for w in words if w['text'] == 'CANARIAS']
            for h in heads:
                row = [w for w in words if abs(w['top'] - h['top']) < 3 and w['text'] in ZONAS]
                if len({w['text'] for w in row}) < 9:
                    continue
                cen = {w['text']: (w['x0'] + w['x1']) / 2 for w in row}
                # mes: palabra de mes seguida del año, por encima de la cabecera, la más cercana
                cand = []
                for i, w in enumerate(words[:-1]):
                    if w['text'] in MESES and words[i+1]['text'] == str(year) and w['top'] < h['top'] and h['top'] - w['top'] < 70:
                        cand.append((h['top'] - w['top'], w['text']))
                if not cand:
                    continue
                mes = MESES.index(min(cand)[1]) + 1
                # etiqueta AFRICANOS debajo de la cabecera
                af = [w for w in words if w['text'] == 'AFRICANOS' and 0 < w['top'] - h['top'] < 400 and w['x0'] < 150]
                if not af:
                    log.append(f'p{pi+1} {MESES[mes-1]}: sin AFRICANOS'); continue
                a = min(af, key=lambda w: w['top'] - h['top'])
                # celda de etiqueta: rect mayor que contiene la palabra en la columna izquierda
                cx, cy = (a['x0'] + a['x1']) / 2, (a['top'] + a['bottom']) / 2
                rs = [r for r in p.rects if r['x0'] - 3 <= cx <= r['x1'] + 3 + (60 if r['x1'] - r['x0'] < 2 else 0) and r['top'] <= cy <= r['bottom'] and r['x1'] < cen['CANARIAS'] - 5]
                if rs:
                    r = max(rs, key=lambda r: (r['bottom'] - r['top']))
                    y0, y1 = r['top'] - 1, r['bottom'] + 1
                    modo = 'rect'
                else:
                    y0, y1 = a['top'] - 40, a['bottom'] + 40
                    modo = 'aprox'
                tokens = [w for w in words if TOK.match(w['text']) and y0 <= (w['top'] + w['bottom']) / 2 <= y1
                          and w['x0'] > cen['CANARIAS'] - 25]
                for w in tokens:
                    xc = (w['x0'] + w['x1']) / 2
                    z, d = min(((z, abs(xc - c)) for z, c in cen.items()), key=lambda t: t[1])
                    if d > 22:
                        log.append(f'p{pi+1} {MESES[mes-1]}: token {w["text"]} lejos de columna ({d:.0f})'); continue
                    m = TOK.match(w['text']); d1 = int(m.group(1)); d2 = int(m.group(2) or d1)
                    for dd in range(d1, d2 + 1):
                        out.setdefault((mes, z), set()).add(dd)
                log.append(f'p{pi+1} {MESES[mes-1]} ok ({modo} y={y0:.0f}-{y1:.0f}, {len(tokens)} tokens)')
    return out, log

if __name__ == '__main__':
    pdf_path, year, outcsv = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    out, log = parse(pdf_path, year)
    with open(outcsv, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['zona', 'fecha'])
        for (m, z), days in sorted(out.items()):
            for d in sorted(days):
                try: w.writerow([z, dt.date(year, m, d).isoformat()])
                except ValueError: print('fecha invalida', year, m, d)
    meses_ok = sorted({int(l.split()[1].replace(MESES[i], str(i+1))) if False else 0 for i, l in enumerate([])})
    print('\n'.join(log))
    print('meses con tabla:', len({l.split()[1] for l in log if ' ok ' in l or l.endswith(')')}))
