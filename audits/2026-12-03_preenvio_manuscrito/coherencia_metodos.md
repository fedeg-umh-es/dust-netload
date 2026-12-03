# Coherencia de Métodos EN con el código congelado y las decisiones (fase 5, solo lectura)

Fecha: 2026-12-03. Borrador auditado: `manuscript/drafts/2026-11-26/source/en/sections/02_methods.tex`.
Fuentes: `analysis_real.py` (idéntico a `analysis-real-v1.0`), `PROTOCOLO_v1.0.md`, `results/stage2` y `results/stage3`,
hoja DECISIONES de Sistema_Investigacion_2026_v2 (leída en vivo el 3-12-2026, filas 30 a 66).
No es una decisión adoptada: mandan DECISIONES, el protocolo y los resultados congelados.

## HECHO: coincide

| Afirmación de Métodos | Fuente |
|---|---|
| Ventana centrada de 31 días; mínimo de 10 días sin polvo (3 en la ventana de 7 días) | `analysis_real.py` (`WINDOW`, `MIN_ND`, `MIN_ND_SENS`) |
| f solo con al menos 20 días válidos; estratos f ≥ 0,4 y f ≤ 0,2 | `analysis_real.py` (`MIN_VALID_F`, `F_HIGH`, `F_LOW`) |
| 10 000 réplicas, intervalos por percentiles, semilla 20261015 | `analysis_real.py` (`N_BOOT`, `SEED`, `np.percentile`) |
| Bootstrap por episodios, dentro de cada estación, antes de seleccionar las observaciones utilizables | `cluster_bootstrap` (`groupby("station")` y `groupby("episode")` sobre el marco completo) |
| Reglas de decisión y márgenes ±5 µg/m³ | `decide()` y tabla del protocolo (líneas 90 a 93) |
| 29 de 37 muestras de alta f en junio–agosto; 12 de 38 de baja f | `results/stage2/samples.csv` (recuento) |
| Ventana de 30 días, redondeo a entero y mínimo 0 como diferencias con el procedimiento oficial; error medio de 0,2–0,3 | DECISIONES fila 64; protocolo línea 46 |
| 84 meses como bloques en CAMS, mismas extracciones para todos los modelos | DECISIONES fila 45; `results/stage3/results.json` (`n_blocks`) |
| Ensemble y MONARCH no usados; dispersión de Q_q no ejecutada | DECISIONES filas 46 y 65 |

## A corregir en la redacción (ninguno cambia un resultado)

1. **Reproducibilidad dice "una desviación".** DECISIONES registra tres: ventana, redondeo y truncamiento (fila 64); ensemble y MONARCH no usados (desviación 4, fila 46); dispersión de Q_q no ejecutada (fila 65). Las tres aparecen en el texto, pero el párrafo de reproducibilidad solo cuenta una.
2. **Salvaguarda del 90 % de réplicas válidas.** Métodos la aplica a "todos los análisis". Está en el código de CAMS (fila 46, aclaración 2) y en `analysis/short_window.py`; `analysis_real.py` no la contiene. No afecta a los resultados: mínimo de réplicas válidas, 9 999 en los 8 contrastes de la etapa 2 y 10 000 en los 48 de la etapa 3.
3. **Regla de dependencia de f.** El protocolo (línea 86) dice "misma categoría de decisión"; Métodos dice "ambos efecto relevante o ambos efecto pequeño". La tabla del protocolo (líneas 90 y 91) sostiene esa lectura, y la fila 42 registra que ambos contrastes cayeron en equivalencia sin afirmar dependencia. Conviene anclar la frase a esa tabla.
4. **99,65 % y 79 % de reproducción del fondo oficial en Montseny.** Constan en la fila 63 (c) y en `validation_external/data_availability_dust_netload.md`, no en un script ni en una salida versionada del repositorio.

## NO COMPROBADO

- Fuentes primarias del procedimiento oficial (30 días, redondeo a entero, mínimo 0): se apoya en las filas 63 y 64, no en la Comisión Europea 2011 ni en Querol 2013.
- Filas 67 a 85 de DECISIONES (incluido el recuento de "dos enmiendas" que da Métodos).
- `analysis_modeled.py` (bootstrap por meses y "mismas extracciones").
- Versión ES, Introducción, Discusión y declaraciones.
- "Private Git repository" en Reproducibilidad: depende de la decisión sobre repositorio público (`PENDIENTE.md`, punto 6) y de que `b854999` conste en `origin/main`.
