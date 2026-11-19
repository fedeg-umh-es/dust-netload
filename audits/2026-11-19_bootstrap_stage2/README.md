# Diagnóstico exploratorio del bootstrap — Etapa 2 (2026-11-19)

**Carácter:** diagnóstico *post hoc* y exploratorio, hecho el 2026-11-19 tras ver los resultados congelados de la etapa 2.
**No sustituye ni modifica** `results/stage2/results.json`, `results/stage2/samples.csv`, el código `analysis_real.py`, el protocolo ni ninguna etiqueta. Los resultados oficiales siguen siendo los congelados.

## Qué se examinó
El bootstrap congelado del contraste principal (`e_q50_w31`, alto vs. bajo, efectos fijos de estación MSC/MSY) remuestrea **todos** los episodios de cada estación. Muchos episodios no tienen ninguna fila alta/baja con `e` disponible (no aportan nada al contraste), de modo que el número efectivo de episodios que aporta varía entre réplicas. Se comprobó si eso cambia los intervalos.

| Variante | Conjunto elegible (episodios MSC / MSY) | Sorteos por réplica | Réplicas | Semilla |
|---|---|---|---|---|
| Congelada (`actual`) | todos: 37 / 67 | 37 y 67 con reemplazo | 10 000 | 20261015 |
| `sin_tres` | quita MSC-58.0, MSC-60.0, MSC-138.0: 34 / 67 | 34 y 67 | 10 000 | 20261015 |
| `solo_contribuyentes` | solo episodios con ≥1 fila alta/baja con `e`: 15 / 42 | 15 y 42 | 10 000 | 20261015 |

Inventario: MSC 37 episodios (15 con aporte, 22 sin); MSY 67 (42 con, 25 sin). La estimación puntual (`delta` = −0.154) no cambia en las variantes (los episodios retirados no tienen filas utilizables); la decisión se recalcula con la `delta` guardada.

Resultados (IC90 / IC95; decisión `equivalencia` en los tres escenarios; 10 000 réplicas válidas, 0 inválidas):
- congelado/reproducido: [−2.632, 2.271] / [−3.109, 2.737] (coincide con el JSON a ~1e-15)
- `sin_tres`: [−2.630, 2.241] / [−3.101, 2.703]
- `solo_contribuyentes`: [−2.593, 2.290] / [−3.056, 2.758]

Además, `montsec_audit_adapted.py` revisa las **cuatro muestras de Montsec (MSC) de la categoría alta sin fondo** (`e_q50_w31` no finito): 2012-08-06 (MSC-58.0), 2012-08-10 (MSC-60.0), 2012-08-18 (MSC-64.0), 2016-06-26 (MSC-138.0). Para cada una imprime la ventana de ±15 días, días con PM válido, días con polvo y días con SIN_NAF no nulo. Resultado: MSC-58.0, MSC-60.0 y MSC-138.0 quedan **sin ninguna fila con `e`** (de 11 episodios MSC con muestra alta, 8 tienen alguna `e` finita alta); MSC-64.0 sí sigue representado por otra fila alta (2012-08-22, e = −4.867).

## Archivos
- `original/` — **evidencia original, sin tocar**: `audit.py`, `salida.txt`, `comparison.json` (carpeta `bootstrap_audit` del entorno de trabajo previo) y `dust_montsec_audit.py` (copiado de `/tmp`; seguía disponible). **No existe salida guardada del script de Montsec**; su salida solo existe en `verification/`.
- `audit_adapted.py`, `montsec_audit_adapted.py` — versiones ejecutables: localizan la raíz del repo buscando `PROTOCOLO_v1.0.md` (sin rutas absolutas) y escriben solo en `--scratch`. La lógica es idéntica; solo cambian las líneas de rutas/argumentos.
- `compare.py` — compara una ejecución en scratch con `original/` y con `results/stage2/results.json`. Tolerancia absoluta **1e-9** (solo coma flotante; recuentos y decisiones exactos).
- `verification/` — salidas de la reejecución del 2026-11-19 (producidas durante la verificación, no son evidencia original) y `compare.txt` (PASS).
- `INPUTS.sha256` (entradas), `ARTIFACTS.sha256` (originales, adaptados y verificación).

## Entradas y huellas (ver `INPUTS.sha256`)
- Versionadas en Git: `results/stage2/results.json`, `results/stage2/samples.csv`, `analysis_real.py`.
- **Ignoradas por Git (`data/` está en `.gitignore`)**: `data/raw/querol/Supplementary net dust contributions Spain.xlsx` (solo la usa el script de Montsec). Debe obtenerse del suplemento de Querol et al. («Data for African dust and air quality over Spain…», Zenodo) y su SHA-256 debe ser `45ec9178…535c` (el mismo que figura en `provenance.data_sha256` del JSON congelado).
- El bootstrap de `audit_adapted.py` solo necesita `samples.csv` y `results.json`; no hacen falta datos locales.

## Código y entorno
- Código analizado: `analysis_real.py`, etiqueta `analysis-real-v1.0` (commit `956b7ad`); su SHA-256 coincide con `code_sha256` del JSON. Los resultados se añadieron después en el commit `70b0f45` (no confundir con el commit del código). Las comprobaciones se ejecutaron sobre el HEAD `232fd16`, donde `analysis_real.py` es idéntico a la etiqueta.
- Python 3.12.3 (`.venv` del repo), numpy 2.5.4, pandas 3.0.6, openpyxl 3.1.5, pyarrow 26.0.0.

## Reproducir
```bash
S=$(mktemp -d)
.venv/bin/python audits/2026-11-19_bootstrap_stage2/audit_adapted.py --scratch $S > $S/salida.txt
.venv/bin/python audits/2026-11-19_bootstrap_stage2/montsec_audit_adapted.py > $S/montsec_salida.txt   # requiere el xlsx de Querol
.venv/bin/python audits/2026-11-19_bootstrap_stage2/compare.py $S
```
Tarda segundos.

## Resultado de la verificación
`compare.py`: **PASS** con ATOL = 1e-9. Recuentos de episodios, réplicas válidas (10 000/10 000), IC90/IC95 y decisiones coinciden con la salida original y con el JSON congelado; las diferencias frente al JSON son ~1e-15. No hay discrepancias.

## Alcance y limitaciones
- Solo el contraste principal (`e_q50_w31`, sin efectos de mes); no se evaluaron `warm_season`, `month_adjusted` ni otras sensibilidades con estas variantes.
- Las variantes cambian el número de sorteos, así que el flujo aleatorio con la misma semilla no es comparable réplica a réplica con el congelado: las diferencias entre variantes mezclan el cambio de conjunto con ruido de Monte Carlo (del orden de 0.03 en los extremos).
- La salida del script de Montsec no tiene original contra el que comparar; solo se verificó de forma estructural (las cuatro fechas, los episodios y el recuento 11/8) y contra `samples.csv`.
- No se contrastó la causa de fondo de la ausencia de `net` en esas cuatro muestras más allá de los recuentos de ventana impresos.
- Es un diagnóstico exploratorio: no modifica decisiones ni ha sido preespecificado.
