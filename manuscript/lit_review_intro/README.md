# Revisión de literatura y arquitectura de la Introducción (25-nov-2026)

Material de trabajo para escribir la Introducción. **No es un borrador de la Introducción** ni modifica el protocolo, los análisis ni los resultados congelados. Es una propuesta de Claude; no es una decisión validada.

## Archivos

| Archivo | Contenido |
|---|---|
| `revision_literatura_intro_dust_netload.tex` | Documento principal (Overleaf, pdfLaTeX + BibTeX): estrategia de búsqueda, tabla de evidencia, fricción, veredicto del hueco, arquitectura P1–P7 con test SKIP, objeciones de revisor y control de calidad |
| `dust_netload_intro.bib` | Bibliografía unificada (54 entradas): 48 con DOI comprobado (31 de Claude, 17 de ChatGPT) y 6 documentos oficiales sin DOI con su identificador oficial (directivas, Decisión 2026/2488, SEC(2011) 208, procedimiento de 2013, ARPA Lazio). Claves alineadas con `refs.bib` del manuscrito v0.9 |
| `cribado_chatgpt.md` | Registro de cribado de la revisión paralela de ChatGPT (OpenAlex, Consensus, Europe PMC, web institucional), con la correspondencia de claves |
| `referencias_no_verificadas.md` | Referencias no verificadas, descartadas y herramientas que no se pudieron usar |
| `prompt_chatgpt_barnaba2017.md` | Orden para ChatGPT con la lectura de Barnaba et al. (2017) |
| `lectura_barnaba2017_chatgpt.md` | Informe de ChatGPT sobre Barnaba et al. (2017) y sus suplementos, con la segunda pasada de comprobación. No verificado por Claude |

## Estado

- **Veredicto del hueco: PARCIALMENTE CUBIERTO.** Querol et al. (2026), leído entero, evalúa el método frente a química en Montseny, pero no separa el error según *f* ni hace prueba de equivalencia.
- **Barnaba et al. (2017), cerrado (25-nov-2026).** Según la lectura de ChatGPT, no analiza el error según *f*: evalúa la longitud de la ventana en días sin polvo (fig. B3) y compara métodos con química y con métricas anuales (apéndice E). Su método CE usa P50, no P40. Corregido en el documento: el «2 %» que le atribuye Barnaba et al. (2022) no corresponde a la contribución del polvo. La segunda pasada de ChatGPT comprobó en el PDF la tabla E1, la fig. B3 y §2.4, y precisó que la fig. B3 no permite asumir *f* = 0 y que el adelanto de los máximos en 2013 no se atribuye a la ventana.
- **Fusión con la revisión de ChatGPT (25-nov-2026).** Las dos revisiones llegan por separado al mismo veredicto. Se incorporan 17 referencias con DOI y ARPA Lazio; Marécal (2015) pasa a Colette (2025), y Künsch (1989) y Politis y Romano (1994) pasan a Field y Welsh (2007). Escudero et al. (2007) y Pey (2008) quedan cerrados según la lectura de ChatGPT: ninguno separa el error por *f*.
- **Resueltos con fuentes:** efecto fijo por estación en el contraste químico (`analysis_real.py`, línea 145); en C4, escenario B con el IC del contraste P40/31 aplicado a la carga P40/30 (fila 68); convención de signo de Querol et al. (2026), MM − carga (§2.5); 45 µg/m³ en el anexo I de la Directiva 2024/2881, desde 2030; *f* de la ventana anclada de la fila 62 calculada en la ventana de 31 días del análisis principal (aclarado en Métodos v0.9).
- **Único pendiente que puede cambiar el veredicto:** el documento técnico de apoyo citado por la Decisión de Ejecución (UE) 2026/2488 (ISBN 978-92-68-44149-7), que no ha localizado ninguna de las dos revisiones.
- Comprobar a mano los artículos y páginas de EUR-Lex y del procedimiento de 2013: se leyeron mediante extracción automática.
