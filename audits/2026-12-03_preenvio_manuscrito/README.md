# Auditoría de preenvío del manuscrito (3-12-2026)

Auditoría de **solo lectura** del borrador `manuscript/drafts/2026-11-26/` antes de la preparación del envío
(`notas/PLAN_PREPARAR_ENVIO_2026-12-03.md`, fases 0, 1, 2 y 5). Generada con asistencia de IA y pendiente de revisión de Fede.
No modifica ningún archivo congelado ni el manuscrito. No es una decisión adoptada: mandan DECISIONES, `PROTOCOLO_v1.0.md` y los resultados congelados.

Estado del repositorio al auditar: HEAD `e0870c5` (main, 2 commits por delante de `origin/main` = `b854999`);
`04_discussion.tex` (EN y ES) con cambios sin commit ajenos a esta auditoría, que no se han tocado ni incluido.

## Contenido

| Archivo | Qué es |
|---|---|
| `preflight.txt` | Fase 0: HEAD, ramas, etiquetas, SHA-256 de la evidencia congelada, comprobación de que ningún archivo congelado está modificado ni borrado respecto a la etiqueta (los resultados de stage2 y stage3 son altas posteriores a ella; `analysis_real.py` no cambia). |
| `inventario_huecos.txt` | Fase 1: marcas abiertas (pendiente, pending, TODO, `\chk`) en EN y ES. Las de las tablas ES con "pendiente de una recta" son falsos positivos. |
| `audit_numbers.py` | Fase 2: trazabilidad numérica de EN (Resultados, Conclusiones, tablas y pies). Reejecutable. |
| `audit_numbers_output.txt` | Salida del script. |
| `numeric_trace_en.csv` | Cada número del texto con su primera fuente coincidente (comprobación laxa, ver límites). |
| `coherencia_metodos.md` | Fase 5: Métodos EN frente al código congelado y a DECISIONES, con cuatro puntos de redacción por corregir. |
| `inputs.sha256` | SHA-256 de las entradas leídas (el 04_discussion no se ha leído y no está incluido). |

## Resultado resumido

- **Preflight:** hashes de `stage2/results.json`, `stage2/samples.csv` y `stage3/results.json` coinciden con los congelados; etiquetas intactas.
- **Trazabilidad:** 985 números sin ningún hueco de fuente; 0 diferencias en las afirmaciones explícitas de Resultados (capa C del script).
  Los números que la capa B no empareja con su fuente propia son constantes del protocolo (0,4; 0,2; 20; 31; 90 %; 95 %), "SHA-256" leído como 256,
  los 2,35 y 0,23 de la nota de T1 (fuente real: `audits/2026-11-20_montseny_coordinate`, comprobada en la capa C) y el 14,4 % de Resultados
  (derivado de `stage3/results.json`, comprobado en la capa C).
- **Métodos:** coherente con el código y DECISIONES; cuatro puntos de redacción (`coherencia_metodos.md`): cuatro corregidos el 4-12, con la reproducción de Montseny en `validacion_montseny.txt`.
- **Compilación LaTeX:** comprobada el 4-12 con TinyTeX sobre `ecd517c` y la corrección de Métodos. EN y ES generan 28 páginas cada uno. Se verificaron los porcentajes en ambos PDF.

## Reproducir

    python3 audits/2026-12-03_preenvio_manuscrito/audit_numbers.py | tee audits/2026-12-03_preenvio_manuscrito/audit_numbers_output.txt

El script solo lee `results/`, `manuscript/` y `audits/2026-11-20_montseny_coordinate/`; solo escribe en esta carpeta.

## Límites

- Las capas A y B comprueban que un número **existe** en su fuente, no que esté en la celda correcta de la tabla. Solo las afirmaciones de Resultados (capa C) se verifican clave a clave.
- Sin auditar: Introducción, Discusión, declaraciones, versión ES (solo inventario de huecos) y el contenido de las figuras F1 a F5. La auditoría de F4 del 3-12 consta en `PENDIENTE.md`.
- Filas 67 a 85 de DECISIONES no leídas; fuentes primarias del procedimiento oficial no consultadas.
