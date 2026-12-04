# Estado del preenvío del manuscrito (versión EN), 4 de diciembre de 2026

Registro de estado para retomar el trabajo otro día. No sustituye a la hoja DECISIONES ni al plan `notas/PLAN_PREPARAR_ENVIO_2026-12-03.md`. Lo marcado como "acordado" se habló en conversación y no consta aún en DECISIONES.

Punto de partida de este registro: commit `a2d5c7c` (local, sin push). Etiquetas intactas: `protocol-v1.0`, `analysis-real-v1.0`, `analysis-modeled-v1.0`. No hay archivos congelados modificados ni borrados.

## Hecho y verificado

- **Auditoría numérica del borrador EN:** `audits/2026-12-03_preenvio_manuscrito/` (commit `942ae02`). 985 números rastreados, 0 sin correspondencia; 0 diferencias en las afirmaciones explícitas.
- **Métodos EN y ES alineados con el código congelado y con DECISIONES:** commit `ecd517c`. Tres enmiendas y cuatro desviaciones; regla del 90 % de réplicas válidas acotada a los análisis modelizado y de ventana corta; dependencia de f anclada a la tabla de decisión del protocolo.
- **Ventana corta por episodio (±3 días):**
  - Ejecución canónica: `results/short_window/` (commit `b854999`), citada en el manuscrito.
  - Comprobación de reproducción: `results/sens_pm3_episode/` (commit `b3493120`), mismas cifras con todos los decimales. Comparte `station_series()` y `ar.contrast` con la canónica, así que no es una réplica independiente de la marca de polvo ni de los episodios.
  - Estado anotado en el README de cada carpeta (commit `a2d5c7c`).
- **EN compila en Overleaf** (proyecto `6b12feeb6791b95181ee1549`, pdfLaTeX, TeX Live 2026): 0 errores, 28 páginas, sin referencias ni citas sin resolver, BibTeX con 0 avisos. Tres avisos cosméticos de `hyperref` en `01_introduction.tex` (línea 22) y 12 avisos tipográficos, todos en `tables/S5.tex` (cuatro alineaciones desbordan unos 11,6 pt).

## Decisión de alcance

- **ES queda fuera por ahora.** Se preparó `DUST-NETLOAD_overleaf_ES_2026-12-04.zip` (sin rutas rotas), pero su compilación no está verificada. Se trabaja solo con EN.

## Chipre (acordado, no registrado en DECISIONES)

- Corte el **7 de diciembre de 2026**, a la espera de Bimenyimana (calcio elemental).
- Si no hay respuesta: se declara el análisis como preespecificado pero no ejecutado, con la limitación de que la extrapolación a f alta queda sin contrastar.
- No se busca estación sustituta antes del corte. Una enmienda nueva se decidiría después y con regla de elegibilidad registrada antes de mirar datos.
- Las comprobaciones previas de la enmienda (kappa media ≥ 0,6, indicadores de calidad, ventana de muestreo, recuentos por estrato) no están hechas.

## Pendiente

- **Tuyo:** Introducción, Discusión, Resumen y sección de datos del EN; decisiones de revista, repositorio público o Zenodo, CRediT y declaración de IA; fases 6, 8, 9 y 10 del plan.
- **Maquetación:** revisar el desbordamiento de `tables/S5.tex`.
- **Redacción dependiente del corte del 7-12:** Métodos, Discusión y pie de F1 sobre Chipre.
- **Huecos abiertos de la auditoría:**
  - 99,65 % y 79 %: sin salida versionada que los respalde (fuente: fila 63(c) y `validation_external/data_availability_dust_netload.md`).
  - Filas 70–85 de DECISIONES: no leídas enteras.
  - Fuentes primarias del procedimiento oficial: no consultadas.
  - Frase "private Git repository" en Métodos: depende de la decisión sobre el repositorio.
  - Tests y `counts.csv` de la especificación original: implementados en `sens_pm3_episode`, no en `short_window`.

## Árbol de trabajo en el momento de este registro

Cambios sin commit y archivos sin versionar que no son de esta nota (incluye tus ediciones del manuscrito, los zip de Overleaf y los `PENDIENTE*.md`):

```
 M manuscript/drafts/2026-11-26/source/README.md
 M manuscript/drafts/2026-11-26/source/en/figures/F1.tex
 M manuscript/drafts/2026-11-26/source/en/main.tex
 M manuscript/drafts/2026-11-26/source/en/sections/01_introduction.tex
 M manuscript/drafts/2026-11-26/source/en/sections/02_methods.tex
 M manuscript/drafts/2026-11-26/source/en/sections/04_discussion.tex
 M manuscript/drafts/2026-11-26/source/en/sections/06_declarations.tex
 M manuscript/drafts/2026-11-26/source/es/figures/F1.tex
 M manuscript/drafts/2026-11-26/source/es/main.tex
 M manuscript/drafts/2026-11-26/source/es/sections/01_introduction.tex
 M manuscript/drafts/2026-11-26/source/es/sections/02_methods.tex
 M manuscript/drafts/2026-11-26/source/es/sections/04_discussion.tex
 M manuscript/drafts/2026-11-26/source/es/sections/06_declarations.tex
?? PENDIENTE.md
?? PENDIENTE_2026-11-25.bak.md
?? PENDIENTE_2026-12-03.bak.md
?? manuscript/drafts/2026-11-26/DUST-NETLOAD_overleaf_EN_2026-12-04.zip
?? manuscript/drafts/2026-11-26/DUST-NETLOAD_overleaf_ES_2026-12-04.zip
?? manuscript/drafts/2026-11-26/source/en/sections/08_ai_declaration.tex
?? manuscript/drafts/2026-11-26/source/es/sections/08_ai_declaration.tex
?? notas/PLAN_PREPARAR_ENVIO_2026-12-03.md
```
