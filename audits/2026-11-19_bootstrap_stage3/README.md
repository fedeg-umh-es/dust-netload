# Diagnóstico exploratorio del bootstrap — Etapa 3 (2026-11-19)

**Carácter:** diagnóstico *post hoc* y exploratorio, del 2026-11-19, posterior a los resultados congelados de la etapa 3 (modelos EMEP, CHIMERE, SILAM, LOTOS).
**No sustituye ni modifica** `results/stage3/results.json`, `analysis_modeled.py`, `analysis_real.py`, `modeled_tables27.py`, el protocolo ni las etiquetas.

## Qué se examinó
El bootstrap congelado remuestrea los **84 meses** (2018-01…2024-12) con reemplazo, incluidos meses sin observaciones útiles (ninguna fila alta/baja con `e` finita), que no aportan al contraste. Se hizo (1) un **inventario** de esos meses por soporte (7 y 27 estaciones), modelo y contraste, y (2) para los contrastes principal (`primary`) y abril–septiembre (`warm_season`) una variante exploratoria.

| Variante | Conjunto elegible | Sorteos por réplica | Réplicas | Semilla |
|---|---|---|---|---|
| Congelada | los 84 meses | 84 con reemplazo | 10 000 | 20261015 |
| `solo_meses_utiles_exploratorio` | los 84 meses menos los de «sin aporte» (p. ej. 83 en EMEP primary; 42 en warm_season) | tantos como meses elegibles | 10 000 | 20261015 (generador nuevo) |

El diagnóstico reproduce además el bootstrap congelado (`original_reproducido`) y lo compara con `results.json`. **Contrastes cubiertos: 16** = {primary, warm_season} × 4 modelos × {7, 27 estaciones}. Para el resto de contrastes del soporte de 7 estaciones (`month_adjusted`, `excl_dust_gt_pm10`, `q40`, `q30`, `window7`) **solo se hizo el inventario de meses; sus intervalos NO se recalcularon** (en la salida original aparecen con las columnas de bootstrap vacías).

Hallazgos del inventario (detalle por mes en `verification/detalle_meses.json`): meses sin aporte en 7 estaciones, `primary`: EMEP 1, CHIMERE 3, SILAM 1, LOTOS 1 (27 estaciones: 1, 2, 0, 1); en `warm_season`: 42 en todos los modelos (los meses fuera de abril–septiembre), de modo que ~42 de los 84 sorteos no aportan siempre (`replicas_alguna_sin_aporte` = 10 000). Las diferencias de intervalo de la variante frente a la congelada son pequeñas (p. ej. EMEP primary IC90 [−1.993, 0.355] → [−1.984, 0.322]); no se altera ninguna decisión congelada (las decisiones no se recalculan aquí).

## Archivos
- `original/` — **evidencia original, sin tocar**: `audit.py`, `salida.txt`, `inventario.csv`, `detalle_meses.json` (carpeta `stage3_bootstrap` del entorno previo).
- `audit_adapted.py` — versión ejecutable: localiza la raíz del repo (busca `PROTOCOLO_v1.0.md`), recibe `--scratch`, no escribe en `data/` ni `results/`. Lógica idéntica al original; solo cambian las líneas de rutas.
- `compare.py` — compara con `original/` y con `results/stage3/results.json`; tolerancia absoluta **1e-9** para decimales; listas de meses, recuentos y validez exactos.
- `verification/` — salidas de la reejecución (producidas durante la verificación) y `compare.txt` (PASS).
- `INPUTS.sha256`, `ARTIFACTS.sha256`.

## Entradas y huellas (ver `INPUTS.sha256`)
- Versionadas en Git: `results/stage3/results.json`, `analysis_modeled.py`, `analysis_real.py`, `modeled_tables27.py`, `modeled_points27.py`, `stations27.py`.
- **Datos locales ignorados por Git (`data/` en `.gitignore`)**: `data/derived/cams_points/day_table_{emep,chimere,silam,lotos}.parquet`, `data/derived/cams_points27/points27_*.parquet` y los dos JSON de procedencia. Son derivados de CAMS regional (ADS); se regeneran con `download_crop.py`, `modeled_points27.py`, `modeled_tables.py` según el protocolo (requiere credenciales ADS). Hay que contrastar sus SHA-256 con `INPUTS.sha256` y con `provenance.day_tables_provenance_sha256` / `points27_provenance_sha256` de `results.json`. No se incluyen datos en el commit.
- `build_tables27()` reconstruye en memoria las tablas de 27 estaciones.

## Código y entorno
- Código: etiqueta `analysis-modeled-v1.0` (commit `d91820a`, fecha del commit 2026-10-19); `code_sha256`, `analysis_real_sha256` y `tables27_sha256` de `results.json` coinciden con los ficheros actuales. Los resultados se añadieron en el commit `5933c67` (distinto del commit del código). Verificación ejecutada sobre HEAD `232fd16`.
- Python 3.12.3, numpy 2.5.4, pandas 3.0.6, pyarrow 26.0.0 (numpy/pandas coinciden con `provenance.versions`).
- `ar.SEED` = 20261015, `ar.N_BOOT` = 10 000.

## Reproducir
```bash
S=$(mktemp -d)
.venv/bin/python audits/2026-11-19_bootstrap_stage3/audit_adapted.py --scratch $S > $S/salida.txt
.venv/bin/python audits/2026-11-19_bootstrap_stage3/compare.py $S
```
Tarda del orden de varios minutos (36 inventarios, 16 con bootstrap doble).

## Resultado de la verificación
`compare.py`: **PASS** (ATOL = 1e-9): `inventario.csv`, `detalle_meses.json` y `salida.txt` coinciden con los originales; los 16 contrastes principal/abril–septiembre reproducen IC90/IC95 y réplicas válidas (10 000) de `results.json`. Sin discrepancias.

## Alcance y limitaciones
- Los intervalos de la variante exploratoria solo existen para `primary` y `warm_season`; **los contrastes secundarios no se recalcularon**.
- La variante usa otro generador con la misma semilla y otro número de sorteos: no es comparable réplica a réplica con el congelado (ruido de Monte Carlo ≈ 0.01–0.04).
- No se evaluó el efecto en decisiones ni se recalcularon estimaciones puntuales.
- Los datos derivados no están versionados: la reproducción requiere esta copia local con huellas coincidentes.
