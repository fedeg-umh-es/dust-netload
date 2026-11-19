# Inventario: lo que se necesita de Barnaba et al. para el análisis secundario de ventana corta

Fecha: 2026-11-18. Estado: documento de trabajo. No es una decisión validada y no sustituye a DECISIONES (filas 62 y 63).

Fuentes leídas el 2026-11-18: Barnaba et al. 2017 (Atmos. Environ. 161:288–305, DOI 10.1016/j.atmosenv.2017.04.038) y Barnaba et al. 2022 (Environ. Int. 163:107204, DOI 10.1016/j.envint.2022.107204), más la fila 62 de DECISIONES, que recoge la revisión de los apéndices A–E de 2017 hecha el 2026-11-17.

## Inventario

| # | Qué se necesita | Estado | Dónde está o debería estar | ¿Bloquea la fila 62? |
|---|---|---|---|---|
| 1 | Estadístico del fondo | Confirmado: percentil 50 sobre ±3 días de las fechas con polvo | Barnaba 2022, sección 2.2 (acceso abierto) | No |
| 2 | Regla de la ventana: desde cada día o desde los extremos del episodio; si el periodo simétrico exige días a ambos lados | No encontrado. Los apéndices A–E de 2017 no la definen (fila 62). El texto de 2017 habla de un periodo de fondo simétrico, sin días con polvo, de ±3 días | Herramienta de software de Diapason (Apéndice D de 2017) | Sí. Hoy es decisión propia, declarada en la fila 62 |
| 3 | Mínimo de días limpios en la ventana y tratamiento de huecos de PM10 | No encontrado en lo leído. El mínimo de 2 de 6 días es arbitrario y está declarado | Misma herramienta | Sí, por la misma razón |
| 4 | Tratamiento de valores negativos (recortar a 0 o no) | No verificado. No se ha buscado este punto | Barnaba 2017, apéndices | Revisar antes de ejecutar |
| 5 | Autocalibración por estación (cada estación es su propio fondo) | Descrita en la sección 2.3 y la Fig. 2 de 2017. La fila 62 decide no adoptarla. No se ha releído su definición completa | Barnaba 2017 | No |
| 6 | Identificación de días con polvo (modelo BSC-DREAM8b interpolado a la estación, con su umbral) | Descrito el modelo; no se ha encontrado el umbral | Barnaba 2017 y 2022; BSC | No: el análisis usa las marcas oficiales de días con polvo |
| 7 | Datos de entrada de Italia: PM10 diario 2006–2012 | Según Barnaba 2022 provienen de BRACE (ISPRA), de acceso abierto y limitado a 2006–2012. No se ha comprobado que la web siga operativa | brace.sinanet.apat.it | No: no se usan en España |
| 8 | Salida de referencia para comprobar la implementación: serie diaria de polvo por estación | No encontrada en abierto. Barnaba 2022 genera una serie diaria de PM10 de polvo por estación para Italia (2006–2012). Barnaba 2017 indica que los valores tabulados de 504 estaciones (año 2012) pueden facilitarse bajo petición, y menciona una herramienta de software con la fórmula «available upon request» (el inicio de la frase no se ha leído; confirmar en el PDF). El material suplementario de 2022 no se ha podido abrir | Autora, o suplemento de Elsevier | Sí. Es lo único que permite afirmar que coincidimos |

## Alcance que debe declarar el paper

- Se aplica la ventana de fondo de Barnaba con las marcas oficiales de días con polvo, no su método completo (ítem 6).
- Sin los ítems 2, 3, 4 y 8, la ventana corta se presenta como implementación propia, como ya declara la fila 62. No se presenta como reproducción del método de Barnaba.
- Con confirmación de la autora de los ítems 2, 3 y 4, se podría afirmar que se aplicó su regla. Para afirmar que la implementación coincide con la suya hace falta además el ítem 8.

## Petición prevista a la autora

Contacto que figura en Barnaba 2022: f.barnaba@isac.cnr.it (CNR-ISAC). Ítems a pedir: 2, 3, 4 y 8. La decisión de escribir y el texto del correo corresponden a Fede. **Enviado por Fede el 2026-11-18** (asunto «DIAPASON PM₁₀ background calculation during multi-day dust episodes»), con las preguntas sobre anclaje por episodio o por día, días interiores sin días limpios, mínimo y bilateralidad, convención del P50, negativos y un ejemplo numérico. Respuesta: pendiente.

## Reconciliación de la fila 62 con la sensibilidad de 7 días de la etapa 2 (2026-11-18)

Estado: documento de trabajo. No modifica la fila 62 ni ninguna otra decisión. Verificación hecha en el Victus, en modo lectura, sobre las etiquetas congeladas.

### Hechos verificados en el repositorio

- `protocol-v1.0` apunta a `8901d70a`. `analysis_real.py` declara como commit del protocolo `88813c6` (línea 37). Los árboles de ambos commits son idénticos (`git diff 88813c6 8901d70a` vacío). La causa de que existan dos commits no consta.
- Principal: P50 en ventana centrada de 31 días; P40 y P30 secundarios; ventana de 7 días solo como sensibilidad (`PROTOCOLO_v1.0.md@protocol-v1.0`, líneas 45–47 y 100; `analysis_real.py@analysis-real-v1.0`, línea 42).
- `e_q50_w7` (`analysis_real.py@analysis-real-v1.0`):
  - una fila por fecha natural: `date_range(freq="D")` y `reindex` (líneas 81–82), por lo que `rolling(7)` cubre 7 días naturales también con huecos;
  - días con polvo = PM10 válido y serie «SIN NAF» vacía; el fondo usa solo «SIN NAF», de modo que excluye los días con polvo oficiales (líneas 79–84);
  - P50, ventana rodante de 7 días centrada en cada día (±3), mínimo 3 días sin polvo, sin requisito bilateral (líneas 19, 39–40, 92);
  - carga = PM10 − fondo, sin truncar negativos (línea 93);
  - percentil: `rolling().quantile()` de pandas, interpolación lineal por defecto;
  - contraste `window7` (línea 218).
- Salida de la etapa 2 localizada en `/home/fede/dust_results/stage2_victus/` (19-10-2026) y copiada sin cambios a `results/stage2/` el 2026-11-18. SHA-256: `results.json` 128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2; `samples.csv` d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c. Su bloque `provenance` declara protocolo `88813c6`, código SHA-256 e995dd3f… (idéntico a `analysis_real.py@analysis-real-v1.0`), semilla 20261015 y 10 000 réplicas bootstrap.
- `results.json`, `secondary.window7`: `y = e_q50_w7`, Δ = 4,3497, IC 90 % [0,668; 8,222], IC 95 % [−0,059; 9,049], decisión `no_concluyente`, n = 13 (f ≥ 0,4) y 31 (f ≤ 0,2). El principal (`e_q50_w31`) tiene n = 33 y 38.
- Pérdida de soporte de la ventana de 7 días (recuento de `samples.csv`): en f ≥ 0,4 quedan sin `e_q50_w7` 21 de los 33 días con `e_q50_w31` (64 %); en f ≤ 0,2, 7 de 38 (18 %). Un día de f ≥ 0,4 tiene `e_q50_w7` y no `e_q50_w31`. Inferencia, no verificada: el contraste `window7` compara un estrato alto reducido y seleccionado hacia episodios cortos, lo que limita su interpretación como efecto de acortar la ventana.

### Fila 62 frente a `e_q50_w7`

- La fila 62 (validada el 2026-11-17) ancla el fondo por episodio: mediana de los 3 días anteriores al inicio y los 3 posteriores al final, excluidos días con polvo; mínimo 2 de 6; sin autocalibración. `e_q50_w7` ancla por día.
- No son el mismo estimador. Con todos los días exteriores limpios y observados, en un episodio de 5 días el día central ve 2 días limpios y `e_q50_w7` lo pierde; con 7 días ve 0. La fila 62 conserva esos episodios si hay al menos 2 de 6 días exteriores válidos.
- Consecuencia: Δ = 4,35 pertenece exclusivamente a `e_q50_w7` (sensibilidad de la etapa 2, mínimo 3, interpretación congelada: no concluyente). No es un resultado de la fila 62.
- Hipótesis, no verificada: la diferencia entre ambos estimadores se concentra en episodios largos y, por tanto, en el estrato f ≥ 0,4.

### Evidencia documental sobre el anclaje (lectura aportada por Fede, no releída en el repositorio)

- Barnaba et al. 2022, sección 2.2: ±3 días «from the dust-affected dates».
- Informe italiano 2023 (MASE, *Italian adjustment natural contribution 2023*), Methods, p. 1: P50 móvil calculado «for each day in the station's time series», excluyendo días con polvo y restando el fondo en cada fecha afectada. No especifica qué ocurre en el interior de un episodio largo (registra uno de unos 18 días).
- Barnaba et al. 2017: justifica un periodo simétrico de ±3 días; los pasajes comprobados no documentan un fondo común por episodio.
- Discrepancia abierta: la evidencia documental favorece el anclaje diario; la fila 62 adopta el anclaje por episodio. La fila 62 sigue vigente; una enmienda queda pendiente de la respuesta de la autora y de decisión de Fede.

### Preguntas añadidas a la petición prevista a la autora

- Si en DIAPASON 2017 todos los días de un episodio compartían un fondo calculado desde sus extremos, o si la ventana se centraba en cada fecha; en ese caso, qué devolvía el código para un día interior sin días limpios.
- Si la herramienta operativa de ISPRA descrita en 2023 aplica la misma regla que DIAPASON 2017.
- Cómo se calculaba el percentil (función e interpolación).
- Firma correcta: Francisco Federico García Crespi.
