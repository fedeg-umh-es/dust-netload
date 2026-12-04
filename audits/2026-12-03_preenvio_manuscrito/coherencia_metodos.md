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

Estado (4-12-2026): los puntos 1 a 3 están corregidos en `02_methods.tex` EN y ES (commit local posterior a `942ae02`); el punto 4 queda documentado en la reproducción adjunta.


1. **Reproducibilidad dice "una desviación" y "dos enmiendas".** Tras leer las filas 61 a 69 de DECISIONES el recuento por título es de tres enmiendas (61 validación externa, 62 ventana corta, 69 alcance temporal de C4-B) y cuatro desviaciones (la 4 de la fila 46, ensemble y MONARCH; la 64, ventana, redondeo y truncamiento, registrada el 18-11 tras ejecutar la etapa 2; la 65, dispersión de Q_q no ejecutada; la 68, alcance de C4, definido con los resultados principales ya conocidos y antes de calcular C4). La primera versión de esta nota decía tres desviaciones por no haber leído las filas 67 a 69. El recuento depende de los títulos de la hoja.
2. **Salvaguarda del 90 % de réplicas válidas.** Métodos la aplica a "todos los análisis". Está en el código de CAMS (fila 46, aclaración 2) y en `analysis/short_window.py`; `analysis_real.py` no la contiene. No afecta a los resultados: mínimo de réplicas válidas, 9 999 en los 8 contrastes de la etapa 2 y 10 000 en los 48 de la etapa 3.
3. **Regla de dependencia de f.** El protocolo (línea 86) dice "misma categoría de decisión"; Métodos dice "ambos efecto relevante o ambos efecto pequeño". La tabla del protocolo (líneas 90 y 91) sostiene esa lectura, y la fila 42 registra que ambos contrastes cayeron en equivalencia sin afirmar dependencia. Conviene anclar la frase a esa tabla.
4. **Coincidencia exacta del PERC 40 en Montseny.** Con el fondo redondeado a entero en ambas ventanas, coinciden 5 336 de 5 355 valores publicados para 30 días y 4 233 de 5 355 para 31 días. El validador comprueba automáticamente el primer recuento e imprime el segundo. Véase [la salida completa](validacion_montseny.txt). Se obtiene con `python validation_external/validate_external.py --querol "data/raw/querol/Supplementary net dust contributions Spain.xlsx"` desde la raíz, con el validador de `ecd517c` y el Excel SHA-256 `45ec917871e1ba046cce141c123d1d325c2474a154ac8afbcc0a0bdf22fe74eb`.

## NO COMPROBADO

- Fuentes primarias del procedimiento oficial (30 días, redondeo a entero, mínimo 0): se apoya en las filas 63 y 64, no en la Comisión Europea 2011 ni en Querol 2013.
- Filas 70 a 85 de DECISIONES (se leyeron los títulos de la 67 a la 90 y el contenido de las filas 68 y 69).
- `analysis_modeled.py` (bootstrap por meses y "mismas extracciones").
- Versión ES, Introducción, Discusión y declaraciones.
- "Private Git repository" en Reproducibilidad: depende de la decisión sobre repositorio público (`PENDIENTE.md`, punto 6) y de que `b854999` conste en `origin/main`.
