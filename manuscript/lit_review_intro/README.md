# Revisión de literatura y arquitectura de la Introducción (25-nov-2026)

Material de trabajo para escribir la Introducción. **No es un borrador de la Introducción** ni modifica el protocolo, los análisis ni los resultados congelados. Es una propuesta de Claude; no es una decisión validada.

## Archivos

| Archivo | Contenido |
|---|---|
| `revision_literatura_intro_dust_netload.tex` | Documento principal (Overleaf, pdfLaTeX + BibTeX): estrategia de búsqueda, tabla de evidencia, fricción, veredicto del hueco, arquitectura P1–P7 con test SKIP, objeciones de revisor y control de calidad |
| `dust_netload_intro.bib` | 34 referencias con DOI comprobado en Crossref/DataCite. Volumen, número, páginas y año cotejados con Crossref |
| `normativa.bib` | 5 documentos oficiales sin DOI (Directivas 2008/50/CE y 2024/2881, Decisión de Ejecución 2026/2488, SEC(2011) 208, procedimiento de 2013), con su identificador oficial |
| `referencias_no_verificadas.md` | Referencias no verificadas, descartadas y herramientas que no se pudieron usar |
| `prompt_chatgpt_barnaba2017.md` | Orden para ChatGPT con la lectura de Barnaba et al. (2017) |
| `lectura_barnaba2017_chatgpt.md` | Informe de ChatGPT sobre Barnaba et al. (2017) y sus suplementos, con la segunda pasada de comprobación. No verificado por Claude |

## Estado

- **Veredicto del hueco: PARCIALMENTE CUBIERTO.** Querol et al. (2026), leído entero, evalúa el método frente a química en Montseny, pero no separa el error según *f* ni hace prueba de equivalencia.
- **Barnaba et al. (2017), cerrado (25-nov-2026).** Según la lectura de ChatGPT, no analiza el error según *f*: evalúa la longitud de la ventana en días sin polvo (fig. B3) y compara métodos con química y con métricas anuales (apéndice E). Su método CE usa P50, no P40. Corregido en el documento: el «2 %» que le atribuye Barnaba et al. (2022) no corresponde a la contribución del polvo. La segunda pasada de ChatGPT comprobó en el PDF la tabla E1, la fig. B3 y §2.4, y precisó que la fig. B3 no permite asumir *f* = 0 y que el adelanto de los máximos en 2013 no se atribuye a la ventana.
- **Pendientes que pueden cambiar el veredicto:**
  1. Texto completo de Escudero et al. (2007).
  2. Documento técnico de apoyo citado por la Decisión de Ejecución (UE) 2026/2488 (ISBN 978-92-68-44149-7), que no se ha localizado.
- **Pendiente de aclarar en DECISIONES:** si la ventana de 7 días «centrada en cada día con polvo» se refiere a la definición de *f* o al cálculo del fondo.
- Comprobar a mano los artículos y páginas de EUR-Lex y del procedimiento de 2013: se leyeron mediante extracción automática.
