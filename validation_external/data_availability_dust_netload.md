# Disponibilidad de datos — DUST-NETLOAD (validación externa en Levante / Elche)

Estado a 18-11-2026. Registro de datos generados y derivados. No contiene ningún resultado del paper. Registro de decisiones: DECISIONES, fila 63 de Sistema_Investigacion_2026_v2.

## Ficheros generados (en este proyecto)

| Fichero | Contenido | Filas | SHA-256 |
| --- | --- | --- | --- |
| dias_africanos_levante_2015_2024.csv | Días con episodio africano en la zona Levante (fecha, zona, fuente) | 976 | d24edf2219e435c25c83ad3a734d8268a974c6055f468f89021b17cbbbf3c39e |
| pm10_diario_el_pinos_2013_2025.csv | PM10 diario (µg/m³) de El Pinós (03105001), solo datos válidos | 4338 | 9a82362058aa33bbc340d24656f1c7cc7aeafe2870e0da87acf1871ee194d4fb |
| pipeline.py | Descuento oficial reconstruido (ventana 30 d, percentil 40, entero) | — | b3c3ed4ef1ca849b1363b547f9c7c7245f36e3c9a5397735fb36df8717aa0324 |
| parse_levante.py | Lector de las tablas mensuales por zona de los informes MITECO/CSIC | — | d03e1a95fe538c0222b73edb144a534c39b94902d7357652537d51093c20d6e1 |

## Fuentes y cómo se obtuvieron

**Calendario de días con polvo (zona Levante).** Informes anuales «Episodios naturales de partículas» del Ministerio y el CSIC, fila AFRICANOS, columna LEVANTE de cada tabla mensual. Página: https://www.miteco.gob.es/es/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/evaluacion-y-datos-de-calidad-del-aire/fuentes-naturales.html

| Año | Documento | SHA-256 |
| --- | --- | --- |
| 2015 | informe completo (episodiosnaturales2015_tcm30-186589.pdf) | 33664e47a2d5ed8ea30be560253aaaffc28fedc48cb0f2c615ebff7387b47b3c |
| 2016 | informe completo (episodiosnaturales2016_tcm30-379284.pdf) | 45c85683f4809a97e3532b9b54550c9a5cb385cc1c3384929147ac30a380a899 |
| 2017 | informe completo (episodiosnaturales2017_tcm30-482151.pdf) | bddc0d30736b0f5821c394352c4a3b6e15fce7adce4f267fab10e4f2d3123513 |
| 2018 | informe completo (episodiosnaturales2018_tcm30-497537.pdf) | 5abd7cc20e17f6139c82eb9270e47627f82033cb6b764d792e61a8dbdde6d901 |
| 2019 | informe completo (episodiosnaturales2019_tcm30-509077.pdf) | 63ad7d3c9ad48d7b3e723fd2eec84332b0372c4a5e7e651ace2b34c8b64544e4 |
| 2020 | resumen «Episodios actualizados hasta el 29 de diciembre de 2020» (tcm30-520542) | 6567668c7d4f3bd34bee00d018a3e7b5a948674547fc6844d1d95e14c5b20f3f |
| 2021 | resumen «hasta el 31 de diciembre de 2021» (tcm30-540512) | 6085aef794730ecc16b29d7499efcfa3f7ab263e43c2ad18fa300458766a5311 |
| 2022 | resumen «hasta el 31 de diciembre de 2022» (tcm30-550131) | 9c088adb6cb41d34376616fbe962367452e23a059daed4884fb8808bde123360 |
| 2023 | informe completo (Episodios Naturales 2023.pdf) | 3c2b11535db45897df6fc38b198d3fd4aa88c903a6be1e63fa6d05233e55ef8e |
| 2024 | informe completo (Episodios Naturales 2024.pdf) | 4f5834b59443c27c8fc91e024bae7c11503919598e67cfc22cf6c0e701c1a9a4 |

2025: sin calendario. El enlace del informe anual de 2025 en la web del Ministerio devuelve una página de error.

**PM10 diario de El Pinós.** Agencia Europea de Medio Ambiente, servicio de descarga de datos de calidad del aire, e-Reporting E1a (verificados), estación 03105001 (sampling point ES/SP_03105001_10_M), 2013–2025, agregado diario, unidad µg/m³. Se conservan solo los días con indicador de validez positivo y valor no negativo (se descartan 194 días). Fichero original: SP_03105001_10_M.parquet, SHA-256 0a2078229edf6cfd3db9ee563cbe1cb0230da700ed27e341abf8bcdd11132682. Cómo repetirlo: POST a /ParquetFile/urls de eeadmz1-downloads-api-appservice.azurewebsites.net con countries ES, pollutants PM10, dataset 2, source API, aggregationType day.

**Datos de Querol (referencia de validación).** Mendeley Data, DOI 10.17632/ndhh3zfkxk.1, licencia CC BY 4.0. Hoja «E Iberia».

## Comprobaciones hechas (hechos)

- PM10 de El Pinós de la EEA frente a Querol: idéntico en los 1333 días comunes de 2013–2016.
- Calendario de Levante frente al de Querol en El Pinós, 2015–2016: coincide en los 168 días con polvo y PM10.
- Descuento reconstruido frente a Querol en El Pinós 2013–2016: PERC 40 idéntico en 298 de 298 días con polvo; polvo neto idéntico en 286 de 298. Las 12 diferencias están en el fichero de Querol (9 días de julio de 2016, 3 en blanco).
- Ventana en Montseny: 30 días (−14/+15) reproduce el 99,65 % de los PERC 40; la de 31 días centrada, el 79 %.

## Límites y pendientes

- Licencia de reutilización de los informes del Ministerio y de los datos de la EEA: no verificada. No se redistribuyen los PDF.
- Serie de Zarra de la EEA: coincide con Querol solo en el 77 % de los días; no se usa.
- El calendario es de zona (Levante), no de estación. Solo se ha contrastado con Querol en 2015–2016.
- Comprobado el 2026-11-18: el código congelado analysis-real-v1.0 usa una ventana de 31 días centrada (`analysis_real.py`, líneas 39 y 85–90), la que reproduce el 79 % de los PERC 40 en Montseny, no la de 30 días (−14/+15). El protocolo declara un error medio de 0,2–0,3 µg/m³ (`PROTOCOLO_v1.0.md`, línea 46). Discrepancia con el requisito de coincidencia exacta del 2026-11-18, pendiente de decisión; no modifica nada congelado.
- Los datos químicos de Elche Centro (enviados por Marina) no se redistribuyen aquí: son de terceros y su incorporación al análisis no está decidida.
