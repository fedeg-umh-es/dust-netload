# Inventario: datos pendientes para la validación de Chipre (fila 61) y estado de MERRA-2

Fecha: 2026-11-18. Estado: documento de trabajo. No es una decisión validada y no sustituye a DECISIONES (fila 61). La aprobación de la enmienda no implica que Chipre haya superado ninguna comprobación.

## Estado de la descarga de MERRA-2 (comprobado el 2026-11-18 en el Victus)

- Carpeta: `/home/fede/dust_results/merra2_raw/spain`. Colección y variable según la fila 61: M2T1NXAER 5.12.4, DUSMASS. Periodo previsto 2001–2016, 192 meses.
- Hay 190 ficheros. Faltan 2012-09 y 2015-10. Ninguno de los dos aparece en ningún log, así que la causa no consta.
- Los meses 2007-12 y 2016-06 constan como fallidos en los logs (error 502 y respuesta HTML) y tienen fichero con tamaño normal (rango de todos los ficheros: 310–381 KB). Los logs no muestran una línea de escritura para ellos. No se ha verificado su contenido.
- 2010-02 falló (502) y el log lo muestra escrito después con 672 pasos horarios.
- 2026-11-18 (después): Fede descargó de nuevo 2012-09 y 2015-10 con `download_merra2_box.py --region spain`. Según el log `/home/fede/dust_results/logs/merra2_spain_retry_20261118.log`: 2012-09 escrito con 720 pasos horarios y 2015-10 con 744, sin meses fallidos. 720 = 24 × 30 y 744 = 24 × 31: coinciden con los días de cada mes. Fuente: el log; los ficheros no se han inspeccionado desde el repositorio. Con ello constan 192 de 192 meses.
- Comprobado el 2026-11-18 (lectura con h5py de los 192 ficheros `dusmass_spain_YYYYMM.nc`): los 192 tienen exactamente 24 × días del mes pasos horarios, tiempo estrictamente creciente, ningún NaN ni valor de relleno en `DUSMASS` (malla 15 × 16). La unidad de tiempo de cada fichero empieza en su propio mes (`minutes since YYYY-MM-01T00:30:00`, 192 distintas) y ningún par de ficheros tiene el mismo contenido de `DUSMASS`, lo que descarta meses duplicados. 2007-12 (744 pasos) y 2016-06 (720) están completos pese a constar como fallidos en los logs. No se ha validado el contenido frente a GES DISC.

## Inventario de lo que falta para Chipre

| Pieza | Estado | Qué falta |
|---|---|---|
| MERRA-2, DUSMASS en las 7 estaciones españolas (2001–2016) | 192 de 192 meses, completos y sin duplicados; ver arriba | Nada para la descarga; calibración en pausa (fila 61) |
| MERRA-2 en Chipre | Sin descargar en el repositorio ni en `dust_results/merra2_raw/spain` | Descargar para el periodo de los datos de EBAS |
| Qué suma DUSMASS | Sin verificar (la fila 61 lo apunta de memoria) | Comprobar si incluye todos los tamaños de polvo o solo la fracción PM10 |
| Cuenta de Earthdata | La fila 61 lo apunta de memoria como requisito | Confirmar |
| Marcas oficiales de las 7 estaciones españolas | Disponibles en el conjunto de Querol (DOI 10.17632/ndhh3zfkxk.1), con coordenadas en su hoja Legend | Nada |
| Calibración del umbral (media de las siete kappas ≥ 0,6) | Pendiente | Hacerla con MERRA-2 completo; si no llega a 0,6, Chipre se descarta |
| EBAS CY0002R: PM10 diario 2007–2024 y aluminio diario 2009–2024 (5174 días con ambos) | Identificados en la fila 61; no hay ficheros en el repositorio | Descargar; aplicar los indicadores de calidad, aún no aplicados |
| Calcio de EBAS | Pendiente | Saber si es total o soluble |
| Hora de inicio de la muestra diaria | Pendiente | Si no va de medianoche a medianoche UTC, alinear el día de MERRA-2 y registrarlo antes |
| Recuentos por estrato (f ≥ 0,4 y f ≤ 0,2) en Chipre | Pendiente | Calcularlos tras superar la puerta |
| Elementos de EBAS para la materia mineral de referencia | No verificado | Comprobar qué elementos publica la estación. Las ecuaciones de Querol usan Al, Si, Ca, Fe, K, Mg, Ti, Mn y otros. La fila 61 solo confirma aluminio y calcio. Si faltan varios, la referencia química no sería equivalente a la de Montseny y Montsec |

## Fracción de Ca disponible para CY0002R (comprobado 2026-11-18/19)

- EBAS, fichero CY0002R 2015 (`...high_vol_sampler..pm10.1y.1d.CY01L_hvs_pm10_02..lev2.nc`): Ca, Mg, Na, K y fosfato con `ebas_method_ref` `GR03L_IC`; Al, Fe, Mn por `GR03L_ICP_MS`; Ti no aparece en los conjuntos localizados. El fichero no documenta la extracción.
- Bimenyimana et al. 2026 (ACP 26:1605), sección 2.3: los iones se extrajeron con agua ultrapura y 45 min de sonicación (Ca²⁺ soluble); 14 elementos, incluido Ca, se analizaron por ICP-MS tras digestión ácida; sección 2.6: metales en PM10 en AMX y NICTRA, 2015–2023.
- Depósito Zenodo 10.5281/zenodo.18305165 (CC BY 4.0), `AMX_PM10_chemical composition.xlsx` (md5 6f4ab7b58e68fe89c13db3d2612a9356; SHA-256 43749aa931430dba0579c04346b17f1f7e3ac25cf5820a6697e61a4721bbc292), descargado y leído fuera del Victus: hoja «PM10 composition», diaria 2015-01-01 a 2023-12-31; columnas OC, EC, Cl⁻, NO₃⁻, SO₄²⁻, Na⁺, NH₄⁺, K⁺, Mg²⁺, Ca²⁺, Al, Ti, V, Cr, Mn, Fe, Ni, Cu, Zn, As, Cd, Pb. **No contiene Ca elemental, Si ni P.** 3006 días con Al, Fe, Ca²⁺, Na⁺ y Mg²⁺ a la vez (305–356 por año). Valores bajo el límite de detección como `<IDL` (Al 13, Fe 12, Ti 3).
- Referencia española: `analysis_real.py@analysis-real-v1.0`, `mineral_matter()` (líneas 97–107), usa la columna `Ca` de la hoja PM10 de Querol; el fichero MSY (SHA-256 f02b5213…) tiene una sola columna `Ca`, agrupada con los elementos, sin `Ca2+`. Atribución a Ca elemental tras digestión ácida (HF, HNO₃, HClO₄): Querol et al., sección 2.2.3, y trabajos del grupo; el fichero no indica el método.
- Consecuencia: con el depósito público, la referencia química de Chipre no es equivalente a la española en el término de Ca; la condición de la fila 61 no se cumple. Chipre pendiente; calibración de MERRA-2 en pausa. Petición a los autores de correspondencia **enviada por Fede el 2026-11-19** a E. Bimenyimana (asunto «Daily elemental Ca in PM₁₀ at Agia Marina Xyliatou, 2015–2023»): Ca elemental diario en PM10 de AMX 2015–2023, con unidades y marcas bajo detección, y referencia del protocolo de digestión. Respuesta: pendiente. Al recibirla: comprobar si la digestión incluye HF y contar los días con Ca elemental, Al y Fe válidos en el mismo filtro.
- Inferencia, no verificada: el Ti del depósito cubre un término que EBAS no publica.

## Otros datos mencionados (sin decisión)

- Elche: Excel de Marina con química de Elche Centro (2015–2025) recibidos el 2026-11-17. Faltan una regla de análisis redactada y validada y una decisión registrada que reconcilie su estado (12-11 «fuera del plan»; 17-11 «usar los datos antes de pedir más»). El proyecto lo trata como respaldo no incorporado.
- Segunda estación de f alta: no se ha verificado ninguna. Solo tendría sentido tras una enmienda si Chipre no supera la puerta.
- Calendario 2025 y El Pinós 2017–2024: no hacen falta para el paper actual, porque no hay química en esos años.
