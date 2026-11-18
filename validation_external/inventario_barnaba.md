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

Contacto que figura en Barnaba 2022: f.barnaba@isac.cnr.it (CNR-ISAC). Ítems a pedir: 2, 3, 4 y 8. La decisión de escribir y el texto del correo corresponden a Fede; no se ha enviado nada.
