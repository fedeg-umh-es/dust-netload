# Cribado bibliográfico y referencias descartadas — revisión paralela de ChatGPT

> Copia del registro de ChatGPT (25-nov-2026), integrado en la revisión fusionada. Las claves de normativa de este registro (`ue2008`, `ue2024`, `comision2011`, `procedimiento2013`) corresponden en el `.bib` unificado a `europeanparliament2008airquality`, `europeanparliament2024airquality`, `europeancommission2011naturalsources` y `querol2013procedimiento`; `querol2019`, `querol2020` y `ramadori2026` pasan a `querol2019dustspain`, `querol2020dustdata` y `diemoz2026`. El «Word» citado es el documento de ChatGPT, que no está en el repo.

25 de noviembre de 2026 · DUST-NETLOAD

## No verificadas para sustentar afirmaciones

- **Documento de apoyo del acto de ejecución de 2026.** El ISBN 978-92-68-44149-7 consta en la nota 2 de la Decisión (UE) 2026/2488. Texto y DOI sin localizar mediante consultas por título, ISBN y catálogo. El Word utiliza el acto promulgado. [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202602488)

- **Querol et al. (2006), taller JRC de Ispra sobre España y Portugal.** Mención secundaria en la guía y el procedimiento posterior. Original y DOI sin verificar. El origen publicado se apoya en Escudero et al. (2007).

- **A pan European evaluation of the desert-dust impact on air quality.** Referencia en preparación citada en Di Tomaso et al. (2022). No se localizó una publicación identificable bajo ese título. Barnaba et al. (2022) es un artículo italiano con otro título. [Di Tomaso et al.](https://essd.copernicus.org/articles/14/2785/2022/)

- **Anclaje del programa original de Barnaba (2017).** El artículo editorial y los seis suplementos se localizaron y se cotejaron. La ventana de ±3 días está documentada. El anclaje operativo exacto de 2017 permanece sin verificar. La comprobación posterior recoge la regla explícita de ARPA Lazio.

## Comprobación posterior de la ventana DIAPASON

- **25 de noviembre de 2026 · HECHO.** Se cotejó la copia editorial de Barnaba et al. (2017), pp. 288–305, y los seis suplementos (figuras S1–S3 y apéndices A–E). La §2.3, pp. 291–292, describe un periodo simétrico de ±3 días sin polvo. La figura B3 prueba longitudes de ventana respecto de un día sin polvo. La figura B1 sitúa el episodio completo en el origen en un análisis de PM₁₀ y presión. El apéndice D describe la herramienta y sus salidas diarias, sin especificar si calcula un fondo por fecha afectada o uno común al episodio. [Artículo de 2017](https://doi.org/10.1016/j.atmosenv.2017.04.038) · [Apéndice B](https://ars.els-cdn.com/content/image/1-s2.0-S1352231017302820-mmc3.doc) · [Apéndice D](https://ars.els-cdn.com/content/image/1-s2.0-S1352231017302820-mmc5.doc)
- **HECHO.** ARPA Lazio, socio del proyecto, describe su aplicación de DIAPASON en *Valutazione della qualità dell'aria della Regione Lazio 2020*, anexo 1, metodología b, p. 83, publicado en el *Bollettino Ufficiale della Regione Lazio*, n.º 72, suplemento 3, 20 de julio de 2021. Identifica rachas consecutivas de polvo por estación, extiende el intervalo tres días a cada lado del episodio, excluye las fechas con polvo y calcula un único P50 para el episodio. Se retiene como fuente institucional de esta comprobación. [Informe oficial](https://www.arpalazio.it/documents/20124/55931/Valutazione_QA_2020_rev_07.pdf#page=83)
- **HECHO.** En Barnaba et al. (2022), §2.2, la ventana de ±3 días se refiere a las fechas afectadas. El informe nacional italiano de 2023, p. 1, describe un P50 móvil para cada día. Estas descripciones corresponden a aplicaciones publicadas después de 2017. [Barnaba et al. (2022)](https://iris.uniroma1.it/retrieve/92ea8f27-f302-4696-9128-c6899f2130ad/Barnaba_Multiannual_2022.pdf) · [Informe nacional](https://www.mase.gov.it/sites/default/files/archivio/allegati/inquinamento_atmosferico/Italian_adjustment_natural_contribution_2023.pdf)
- **INFERENCIA.** La aplicación regional documentada respalda citar a ARPA Lazio como precedente de la ventana anclada al episodio. La documentación examinada deja sin resolver si el código utilizado para Barnaba et al. (2017) empleó esa misma regla. La sensibilidad de 7 días ya ejecutada en DUST-NETLOAD se centra en cada día con polvo. El análisis anclado al episodio sigue pendiente.
- **Rastro de búsqueda.** DOI y título en ScienceDirect, CNR, Sapienza, Università di Firenze y la colección local. El artículo íntegro se recuperó de la copia local, identificada por DOI y paginación editorial. El suplemento de Elsevier y la búsqueda de `DIAPASON software calcolo polveri sahariane "tre giorni" "precedenti" PM10 ARPA percentil` permitieron cotejar la evidencia metodológica. Se consultaron el índice y los informes regionales disponibles de 2014–2018 para buscar una especificación contemporánea. El enlace del informe final del proyecto no se pudo recuperar y no se localizó el código de 2017.

## Documentos verificados con identificador oficial

Estos documentos se retienen en Word. El fichero BibTeX exige DOI en cada entrada.

- **comision2011** · Comisión Europea (2011). Guía para demostrar y descontar superaciones atribuibles a fuentes naturales. SEC(2011) 208 final · Consejo 6771/11. [Fuente oficial](https://data.consilium.europa.eu/doc/document/ST-6771-2011-INIT/en/pdf)

- **procedimiento2013** · Querol, X., et al. (2013). Procedimiento para la identificación de episodios naturales de PM10 y PM2,5, y la demostración de causa en lo referente a las superaciones del valor límite diario de PM10. MITECO · tcm30-186522. [Fuente oficial](https://www.miteco.gob.es/content/dam/miteco/es/calidad-y-evaluacion-ambiental/temas/atmosfera-y-calidad-del-aire/metodologiaparaepisodiosnaturales-revabril2013_tcm30-186522.pdf)

- **ue2008** · Parlamento Europeo y Consejo (2008). Directiva 2008/50/CE relativa a la calidad del aire ambiente y a una atmósfera más limpia en Europa. DO L 152 · CELEX 32008L0050. [Fuente oficial](https://eur-lex.europa.eu/legal-content/ES/TXT/?uri=CELEX:32008L0050)

- **ue2024** · Parlamento Europeo y Consejo (2024). Directiva (UE) 2024/2881 sobre la calidad del aire ambiente y una atmósfera más limpia en Europa. DO L 2024/2881 · CELEX 32024L2881. [Fuente oficial](https://eur-lex.europa.eu/legal-content/ES/TXT/?uri=CELEX:32024L2881)

- **comision2026** · Comisión Europea (2026). Decisión de Ejecución (UE) 2026/2488 sobre detalles técnicos de demostración y descuento de superaciones atribuibles a fuentes naturales. DO L 2026/2488 · CELEX 32026D2488. [Fuente oficial](https://www.boe.es/buscar/doc.php?id=DOUE-L-2026-81737)

## Exclusiones dirigidas

- Clemente et al., preprint 10.21203/rs.3.rs-2915704/v1. Sustituido por el artículo de revista 10.4209/aaqr.230218.

- Matassoni et al., 10.1039/c0em00535e. Compara SEM–EDS y PIXE en dos episodios; otro estimando.

- Marécal et al., 10.5194/gmd-8-2777-2015. Ensemble operativo anterior de predicción; se retiene Colette2025 para describir el sistema regional más próximo.

- Alastuey et al., 10.5194/acp-16-6107-2016. Química de campañas europeas intensivas, con contexto ya cubierto por los trabajos relativos al comparador y a Chipre.

- Charalampous et al., 10.5194/amt-19-5753-2026. Caracterización óptica chipriota; se retuvieron comparadores y fuentes de ocurrencia de mayor proximidad al contraste.

- Künsch, 10.1214/aos/1176347265. Remuestreo de bloques de series estacionarias. Se retuvo Field2007 por el diseño por conglomerados.

- Real Decreto 102/2011, BOE-A-2011-1645. Regulación nacional histórica verificada. La arquitectura retiene textos europeos y procedimiento técnico ibérico.

- EEA, informe de fuentes naturales de 2012. Contexto histórico redundante con el informe técnico de 2025 y las fuentes normativas primarias.

- MASE, Italian adjustment of natural contribution of desert dust in PM10. Documento operativo italiano verificado, sin DOI. La descripción del número de días difiere de la del informe comparativo de 2025 y no permite inferir el anclaje exacto en el artículo de 2017.

- Decisión de Ejecución (UE) 2026/2468, CELEX 32026D2468. Resuspensión por sal y arena en invierno, fuera de la pregunta.

- Proyecto de Real Decreto sobre mejora de la calidad del aire ambiente, consulta pública MITECO. Proyecto normativo. Se retuvieron los actos promulgados.

## Registro de OpenAlex

Usar el endpoint y parámetros del Word. Los resultados únicos se muestran con las consultas de procedencia y la decisión. Los identificadores de resultados excluidos sirven para reproducir el cribado.

- Q1, Q7, Q8 · African dust influence on ambient PM levels in South-Western Europe (Spain and Portugal): A quantitative approach to support implementation of Air Quality Directives (2009) · [Registro](https://doi.org/10.1088/1755-1307/7/1/012018) · Retenida · `querol2009b`.

- Q3 · Saharan Dust and Associations between Particulate Matter and Daily Mortality in Rome, Italy (2011) · [Registro](https://doi.org/10.1289/ehp.1003026) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3 · Saharan dust contribution to PM10, PM2.5 and PM1 in urban and suburban areas of Rome: a comparison between single-particle SEM-EDS analysis and whole-sample PIXE analysis (2011) · [Registro](https://doi.org/10.1039/c0em00535e) · Descartada · Aplicación, inventario o carga de polvo, sin contraste del error según la ventana.

- Q3 · Quantification Of Saharan Dust İnfluences On Eastern Mediterranean Air Quality Via Atmospheric Modeling (2016) · [Registro](https://openalex.org/W7134504261) · Descartada · Circulación o modelización con otro objetivo, sin contraste de error químico por f.

- Q3 · Association between Ambient Air Pollution and Emergency Room Visits for Respiratory Diseases in Spring Dust Storm Season in Lanzhou, China (2016) · [Registro](https://doi.org/10.3390/ijerph13060613) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3 · Trans-Atlantic aerosol transport from January to March 2025 – measurements from two expeditions on a research vessel (2026) · [Registro](https://doi.org/10.5194/essd-2026-733) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q3 · Acute effects of air pollution on mortality: A 17-year analysis in Kuwait (2019) · [Registro](https://doi.org/10.1016/j.envint.2019.01.072) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3 · Climate change, extreme weather events, air pollution and respiratory health in Europe (2013) · [Registro](https://doi.org/10.1183/09031936.00074712) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3, Q7 · Impacts of Desert Dust Outbreaks on Air Quality in Urban Areas (2019) · [Registro](https://doi.org/10.3390/atmos11010023) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q3 · The Association between Intermodal (PM1-2.5) and PM1, PM2.5, Coarse Fraction and Meteorological Parameters in Various Environments in Central Europe (2017) · [Registro](https://doi.org/10.4209/aaqr.2016.06.0242) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q3 · Dust Storms and Public Health: Integrating Dust Exposure Modeling, Epidemiological Analysis, and Early Warning Systems in a Changing Climate (2026) · [Registro](https://openalex.org/W7213487927) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3 · Indoor residential and outdoor sources of PM2.5 and PM10 in Nicosia, Cyprus (2023) · [Registro](https://doi.org/10.1007/s11869-023-01460-8) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q3 · Particle Pollution: Trends, Sources, Components and Health (2016) · [Registro](https://openalex.org/W2621265892) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q3 · Izaña Atmospheric Research Center. Activity Report 2019-2020 (2022) · [Registro](https://doi.org/10.31978/666-22-014-0) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q5, Q7, Q9 · Evaluation of the performance of receptor statistical methods for quantifying desert dust contributions to ambient particulate for health studies and policy (2026) · [Registro](https://doi.org/10.1016/j.atmosenv.2026.121831) · Retenida · `querol2026`.

- Q7, Q8 · A methodology for the quantification of the net African dust load in air quality monitoring networks (2007) · [Registro](https://doi.org/10.1016/j.atmosenv.2007.04.047) · Retenida · `escudero2007`.

- Q7 · AIRUSE-LIFE +: estimation of natural source contributions to urban ambient air PM 10 and PM 2. 5 concentrations in southern Europe – implications to compliance with limit values (2017) · [Registro](https://doi.org/10.5194/acp-17-3673-2017) · Retenida · `diapouli2017`.

- Q7 · Saharan dust aerosol over the central Mediterranean Sea: PM 10 chemical composition and concentration versus optical columnar measurements (2014) · [Registro](https://doi.org/10.5194/acp-14-2039-2014) · Retenida · `marconi2014`.

- Q7, Q8 · Desert Dust Contribution to PM10 Loads in Styria (Southern Austria) and Impact on Exceedance of Limit Values from 2013–2018 (2019) · [Registro](https://doi.org/10.3390/app9112265) · Retenida · `greilinger2019`.

- Q7 · Saharan dust impact in central Italy: An overview on three years elemental data records (2012) · [Registro](https://doi.org/10.1016/j.atmosenv.2012.06.064) · Retenida · `nava2012`.

- Q7 · Modeling PM10 Originating from Dust Intrusions in the Southern Iberian Peninsula Using HYSPLIT (2011) · [Registro](https://doi.org/10.1175/waf-d-10-05044.1) · Descartada · Circulación o modelización con otro objetivo, sin contraste de error químico por f.

- Q7 · Identification of the Influence of African Dust on PM10 Concentrations at the Athens Air Quality Monitoring Network during the Period 2001-2010 (2013) · [Registro](https://doi.org/10.4209/aaqr.2012.12.0363) · Descartada · Aplicación regional de identificación, sin comparación del error con materia mineral por f.

- Q7 · Variability of Atmospheric Aerosol and Ozone Concentrations at Marine, Urban, and High-Altitude Monitoring Stations in Southern Italy during the 2007 Summer Saharan Dust Outbreaks and Wildfire Episodes (2011) · [Registro](https://doi.org/10.1080/10473289.2011.599279) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q7 · Chemical characterization of atmospheric aerosol collected in the central Mediterranean sea: study of natural and anthropic sources (2017) · [Registro](https://openalex.org/W2615786508) · Descartada · Composición o deposición con otra variable de comparación, sin el contraste directo.

- Q7 · An Innovative Approach to Determining the Contribution of Saharan Dust to Pollution (2021) · [Registro](https://doi.org/10.3390/ijerph18116100) · Descartada · Aplicación, inventario o carga de polvo, sin contraste del error según la ventana.

- Q7 · A European aerosol phenomenology – 6: scattering properties of atmospheric aerosol particles from 28 ACTRIS sites (2018) · [Registro](https://doi.org/10.5194/acp-18-7877-2018) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q7 · Increasing atmospheric dust transport towards the western Mediterranean over 1948–2020 (2022) · [Registro](https://doi.org/10.1038/s41612-022-00256-4) · Descartada · Tendencia de transporte, sin estimando.

- Q7, Q8 · Health Impacts Estimation of Mineralogical and Chemical Characterization of Suspended Atmospheric Particles over the East Desert (2010) · [Registro](https://doi.org/10.3844/ajidsp.2010.75.88) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q7 · Impact of mixing layer height variations on air pollutant concentrations and health in a European urban area: Madrid (Spain), a case study (2020) · [Registro](https://doi.org/10.1007/s11356-020-10146-y) · Descartada · Salud o exposición sin evaluación química del error del percentil por f.

- Q7 · Desert dust characterization in Northern Africa, Middle East and Europe through regional dust modelling, and satellite-borne and ground-based observations (2012) · [Registro](https://doi.org/10.5821/dissertation-2117-95167) · Descartada · Óptica, detección o transporte sin el comparador químico diario ni estratos de f.

- Q7, Q8 · Influence of desert dust on PM concentrations and deposition in Austria (2019) · [Registro](https://doi.org/10.34726/hss.2019.28061) · Descartada · Composición o deposición con otra variable de comparación, sin el contraste directo.

- Q7 · An anomalous African dust event and its impact on aerosol radiative forcing on the Southwest Atlantic coast of Europe in February 2016 (2017) · [Registro](https://doi.org/10.1016/j.scitotenv.2017.01.064) · Descartada · Aplicación, inventario o carga de polvo, sin contraste del error según la ventana.

- Q7 · Validation of ceilometer aerosol profile retrievals using sun–sky photometer and balloon-borne in situ measurements (2026) · [Registro](https://doi.org/10.5194/acp-26-10255-2026) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- Q8 · PM10 episodes in Greece: Local sources versus long-range transport—observations and model simulations (2016) · [Registro](https://doi.org/10.1080/10962247.2016.1231146) · Descartada · Circulación o modelización con otro objetivo, sin contraste de error químico por f.

- Q8 · Saharan Dust Contributions to PM10 Levels in Hungary (2024) · [Registro](https://doi.org/10.3390/air2030019) · Descartada · Aplicación, inventario o carga de polvo, sin contraste del error según la ventana.

- Q9 · Characterization and Transport Pathways of High PM2.5 Pollution Episodes During 2015–2021 in Tehran, Iran (2025) · [Registro](https://doi.org/10.1007/s44408-025-00016-y) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

## Registro de Consensus

El código C identifica la consulta en el Word. El segundo número es el rango devuelto. Las entradas retenidas están verificadas por DOI y texto primario según consta en la tabla. Las restantes se cribaron para decidir pertinencia, sin usar afirmaciones de esos registros como evidencia.

- C1/1, C3/4 · Saharan dust transport event characterization in the Mediterranean atmosphere using 21 years of in-situ observations · [Registro](https://consensus.app/papers/details/w:a87f59cb-5d25-47e5-b0c0-cd904d09147e/?utm_source=chatgpt) · Retenida · `vogel2025`.

- C1/2, C2/12, C3/13 · Study of Saharan dust influence on PM 10 measures in Sicily from 2013 to 2015 · [Registro](https://consensus.app/papers/details/w:aa50c665-2d12-4cd1-b004-b227a76c85b9/?utm_source=chatgpt) · Descartada · Estimación regional de impacto e identificación, sin comparación de residual químico por f.

- C1/3 · Influence of mineral dust on the concentration and composition of PM10 in the city of Constantine · [Registro](https://consensus.app/papers/details/w:fe160f15-9a10-4d9e-a994-ca7d6b6aab38/?utm_source=chatgpt) · Descartada · Caracterización mineral o de fuentes, sin residual diario por f.

- C1/4, C2/7, C3/1 · Saharan dust aerosol over the central Mediterranean Sea: PM 10 chemical composition and concentration versus optical columnar measurements · [Registro](https://consensus.app/papers/details/w:c1b33f97-77b7-4202-b4e4-92faaefb8a8b/?utm_source=chatgpt) · Retenida · `marconi2014`.

- C1/5, C2/3, C3/2 · Comparison of Methodologies for Assessing Desert Dust Contribution to Regional PM10 and PM2.5 Levels: A One-Year Study Over Portugal · [Registro](https://consensus.app/papers/details/w:e71ba55f-a8be-4d36-be55-e7d7a6e15149/?utm_source=chatgpt) · Retenida · `gama2020`.

- C1/6, C2/6, C3/5 · Multiannual assessment of the desert dust impact on air quality in Italy combining PM10 data with physics-based and geostatistical models · [Registro](https://consensus.app/papers/details/w:04a6a7fe-0530-45df-8b51-a3c3aa3e9b90/?utm_source=chatgpt) · Retenida · `barnaba2022`.

- C1/7, C2/2, C3/3 · A methodology for the quantification of the net African dust load in air quality monitoring networks · [Registro](https://consensus.app/papers/details/w:10d4b167-e4b0-40e9-b175-9e886b0f4475/?utm_source=chatgpt) · Retenida · `escudero2007`.

- C1/8, C3/17 · Detection and climatology of Saharan dust frequency and mass at the Jungfraujoch (3580 m a.s.l., Switzerland) · [Registro](https://consensus.app/papers/details/w:b661c66d-94b0-4e46-81d6-bd8c09915b50/?utm_source=chatgpt) · Descartada · Climatología y detección en un emplazamiento de altura, sin comparación del error.

- C1/9, C2/15 · Impact of Saharan dust on particulate matter characteristics in an urban and a natural locality in Central Europe · [Registro](https://consensus.app/papers/details/w:b2f4132c-23dd-4a17-be10-179e5e0d4d1c/?utm_source=chatgpt) · Descartada · Sin una aportación directa al estimando ni contexto adicional necesario para la arquitectura seleccionada.

- C1/10, C2/17 · Changes in particulate matter physical properties during Saharan advections over Rome (Italy): a four-year study, 2001–2004 · [Registro](https://consensus.app/papers/details/w:f26f661e-11f7-487f-8304-21732b48012b/?utm_source=chatgpt) · Retenida · `gobbi2013`.

- C1/11, C3/19 · Mass size distributions, composition and dose estimates of particulate matter in Saharan dust outbreaks · [Registro](https://consensus.app/papers/details/w:4022a371-864b-4495-a714-748958caca8b/?utm_source=chatgpt) · Descartada · Composición o deposición con otra variable de comparación, sin el contraste directo.

- C1/12 · First insights into northern Africa high-altitude background aerosol chemical composition and source influences · [Registro](https://consensus.app/papers/details/w:42442b9c-fd11-464d-9fe1-cc1a80b614ea/?utm_source=chatgpt) · Descartada · Geoquímica y fuentes en la región de emisión, sin contraste de percentil.

- C1/13 · Size distribution, mass concentration, chemical and mineralogical composition and derived optical parameters of the boundary layer aerosol at Tinfou, Morocco, during SAMUM 2006 · [Registro](https://consensus.app/papers/details/w:a3a4bd58-a685-4ccb-b00d-f3069ca46d0d/?utm_source=chatgpt) · Descartada · Óptica, detección o transporte sin el comparador químico diario ni estratos de f.

- C1/14 · A Multi Linear Regression Model to Derive Dust PM10 in the Sahel Using AERONET Aerosol Optical Depth and CALIOP Aerosol Layer Products · [Registro](https://consensus.app/papers/details/w:f3ccb775-b126-45ae-b89a-f05aa01063b7/?utm_source=chatgpt) · Descartada · Óptica, detección o transporte sin el comparador químico diario ni estratos de f.

- C1/15, C2/16 · The MACC-II 2007–2008 reanalysis: atmospheric dust evaluation and characterization over northern Africa and the Middle East · [Registro](https://consensus.app/papers/details/w:88883411-14f8-4bcd-a381-c11d1b858167/?utm_source=chatgpt) · Descartada · Reanálisis y teledetección, contexto ya cubierto por reanálisis regional y comparaciones globales verificadas.

- C1/16, C3/10 · Quantification of Saharan and local dust impact in an arid Mediterranean area by the positive matrix factorization (PMF) technique · [Registro](https://consensus.app/papers/details/w:5d8f7f26-fbfb-49de-9629-eb6aeaef9055/?utm_source=chatgpt) · Retenida · `nicolas2008`.

- C1/17 · WRF-Chem model simulations of a dust outbreak over the central Mediterranean and comparison with multi-sensor desert dust observations · [Registro](https://consensus.app/papers/details/w:82e08317-6817-48d4-b938-c112de2ca3b2/?utm_source=chatgpt) · Descartada · Simulación y evaluación multisensor, sin cotejo del percentil por f.

- C1/18 · Monitoring the impact of desert dust outbreaks for air quality for health studies · [Registro](https://consensus.app/papers/details/w:2a7fdbe7-fcf4-4dfa-bd17-13cbb6c77dbd/?utm_source=chatgpt) · Descartada · Aplicación metodológica general con soporte primario equivalente en el corpus.

- C1/19, C2/10, C3/9 · African dust outbreaks over the Mediterranean Basin during 2001–2011: PM 10 concentrations, phenomenology and trends, and its relation with synoptic and mesoscale meteorology · [Registro](https://consensus.app/papers/details/w:c23177bd-0973-4c57-b10a-f741e1f73e71/?utm_source=chatgpt) · Retenida · `pey2013`.

- C1/20, C2/19 · Geochemistry of PM 10 over Europe during the EMEP intensive measurement periods in summer 2012 and winter 2013 · [Registro](https://consensus.app/papers/details/w:228d8c8d-b0cf-4fc8-9fd6-dddbf3b6610b/?utm_source=chatgpt) · Descartada · Caracterización química de campañas, contexto ya cubierto por comparadores y series chipriotas retenidos.

- C2/1, C3/8 · AIRUSE-LIFE +: estimation of natural source contributions to urban ambient air PM 10 and PM 2. 5 concentrations in southern Europe – implications to compliance with limit values · [Registro](https://consensus.app/papers/details/w:ef3da08d-c155-4c55-9697-c6cb7a3fe2a1/?utm_source=chatgpt) · Retenida · `diapouli2017`.

- C2/4 · Desert Dust Contribution to PM10 Loads in Styria (Southern Austria) and Impact on Exceedance of Limit Values from 2013–2018 · [Registro](https://consensus.app/papers/details/w:2b01a5d6-2cc4-4b14-9857-a3a84456faef/?utm_source=chatgpt) · Retenida · `greilinger2019`.

- C2/5 · Desert dust characterization in Northern Africa, Middle East and Europe through regional dust modelling, and satellite-borne and ground-based observations · [Registro](https://consensus.app/papers/details/w:b3fc3587-b98d-4d77-88f6-3719da0080be/?utm_source=chatgpt) · Descartada · Óptica, detección o transporte sin el comparador químico diario ni estratos de f.

- C2/8 · Correction of CAMS PM10 Reanalysis Improves AI-Based Dust Event Forecast · [Registro](https://consensus.app/papers/details/w:aa2d5af2-c71c-4e14-a651-5bde51b062cc/?utm_source=chatgpt) · Descartada · Enfocado a predicción, fuera del alcance del contraste.

- C2/9 · Desert dust contribution to PM10 loads in Italy: Methods and recommendations addressing the relevant European Commission Guidelines in support to the Air Quality Directive 2008/50 · [Registro](https://consensus.app/papers/details/w:d0ec99ee-b40d-446a-bc4c-b9d0ed1f1247/?utm_source=chatgpt) · Retenida · `barnaba2017`.

- C2/11 · Aerosols in the CALIOPE air quality modelling system: evaluation and analysis of PM levels, optical depths and chemical composition over Europe · [Registro](https://consensus.app/papers/details/w:81a0f30e-13b4-4682-8a31-9189d29e5190/?utm_source=chatgpt) · Descartada · Óptica, detección o transporte sin el comparador químico diario ni estratos de f.

- C2/13 · African dust influence on ambient PM levels in South-Western Europe (Spain and Portugal): A quantitative approach to support implementation of Air Quality Directives · [Registro](https://consensus.app/papers/details/w:15560a5f-e8b3-4c9b-b0d9-4daa17dbc242/?utm_source=chatgpt) · Retenida · `querol2009b`.

- C2/14 · Contribution of anthropogenic and natural sources in PM10 during North African dust events in Southern Europe · [Registro](https://consensus.app/papers/details/w:e40f31ac-9de9-4ee9-b1e8-d94a782e80ad/?utm_source=chatgpt) · Descartada · Aplicación, inventario o carga de polvo, sin contraste del error según la ventana.

- C2/18 · Identification of the Influence of African Dust on PM10 Concentrations at the Athens Air Quality Monitoring Network during the Period 2001-2010 · [Registro](https://consensus.app/papers/details/w:1a1a9d8f-fe9e-4a73-b7e0-b5a700c09273/?utm_source=chatgpt) · Descartada · Aplicación regional de identificación, sin comparación del error con materia mineral por f.

- C2/20, C3/11 · Inventory of African desert dust events in the north-central Iberian Peninsula in 2003–2014 based on sun-photometer–AERONET and particulate-mass–EMEP data · [Registro](https://consensus.app/papers/details/w:7b031967-33bc-4c82-849a-e200e8ede055/?utm_source=chatgpt) · Descartada · Inventario de episodios, sin comparación de error.

- C3/6 · Variability of mineral dust deposition in the western Mediterranean basin and south-east of France · [Registro](https://consensus.app/papers/details/w:3dcd4f9e-f5b9-4f0d-8f09-5db1a8c121a5/?utm_source=chatgpt) · Descartada · Caracterización mineral o de fuentes, sin residual diario por f.

- C3/7 · Source-dependent optical and mineral signatures of dust outbreaks over the Mediterranean · [Registro](https://consensus.app/papers/details/w:7c4dc68a-c679-42e8-9167-409240b0df2d/?utm_source=chatgpt) · Retenida · `papetta2026`.

- C3/12 · Desert Dust Outbreaks over Mediterranean Basin: A Modeling, Observational, and Synoptic Analysis Approach · [Registro](https://consensus.app/papers/details/w:2c9685b5-6243-48ac-b589-c0e937adda73/?utm_source=chatgpt) · Descartada · Circulación o modelización con otro objetivo, sin contraste de error químico por f.

- C3/14 · Increasing atmospheric dust transport towards the western Mediterranean over 1948–2020 · [Registro](https://consensus.app/papers/details/w:41c0a59b-7cbf-4c50-adb4-d2b29be8b0cb/?utm_source=chatgpt) · Descartada · Tendencia de transporte, sin estimando.

- C3/15 · Chemistry of dry and wet atmospheric deposition over the Balearic Islands, NW Mediterranean: Source apportionment and African dust areas · [Registro](https://consensus.app/papers/details/w:d357d7ab-5a15-4487-93cc-a99dc59f0607/?utm_source=chatgpt) · Descartada · Composición o deposición con otra variable de comparación, sin el contraste directo.

- C3/16 · Vertical characterization of fine and coarse dust particles during an intense Saharan dust outbreak over the Iberian Peninsula in springtime 2021 · [Registro](https://consensus.app/papers/details/w:936cf087-b113-49fc-a419-8a9bb8cba2a7/?utm_source=chatgpt) · Descartada · Perfil vertical de un episodio, sin estimando.

- C3/18 · Spatial variability of Saharan dust deposition revealed through a citizen science campaign · [Registro](https://consensus.app/papers/details/w:3489f945-bebf-4365-964c-f0c2eb7e6c94/?utm_source=chatgpt) · Descartada · Depósito y variabilidad espacial, sin estimando diario en PM₁₀.

- C3/20 · Estimating the probability of occurrence of African dust outbreaks over regions of the western Mediterranean basin from thermodynamic atmospheric parameters · [Registro](https://consensus.app/papers/details/w:49963a46-e3a7-42bf-ba5a-80a95cc155e2/?utm_source=chatgpt) · Descartada · Estimación de ocurrencia, sin error de carga frente a filtros.

## Búsqueda web y fuentes institucionales

Los conteos son resultados de la interfaz y pueden incluir varias versiones. Los enlaces a fuentes primarias retenidas están en la tabla del Word.

### Comprobación en Europe PMC

- Retenidos Tobías y Stafoggia 2020 y Achilleos 2014. Descartados Querol et al. 2019 (10.1016/j.envint.2019.05.061, síntesis y aplicación), Stafoggia et al. 2016 (10.1289/ehp.1409164, exposición) y Pandolfi et al. 2014 (10.1016/j.scitotenv.2014.07.004, capa de mezcla y mortalidad). La búsqueda por título centinela repite a Tobías y Stafoggia.

### Marco normativo y operativo

1. 16 resultados. `EUR Lex SEC(2011) 208 natural sources 40th percentile 30 days dust Spain Portugal` | `EUR Lex Directive 2024/2881 natural sources article Article 45 PM10` | `MITECO 2013 procedimiento identificación episodios naturales PM10 PM2.5 40 percentil 30 días` | `EUR Lex Directive 2008/50/EC Article 20 natural sources SEC 2011 208`.

2. 18 resultados. `site:eur-lex.europa.eu 2024/2881 "Article 16" "Contributions from natural sources"` | `site:eur-lex.europa.eu 2008/50/EC "Article 20" "Contributions from natural sources"` | `site:eur-lex.europa.eu 2024/2881 "12 December 2026" transposition repealed guidance natural sources` | `air quality 2024/2881 Article 16 guidance natural sources implementing subtraction 2026 European Commission`.

3. 19 resultados. `2026/2488 32026D2488 EUR-Lex "percentile" "days" dust` | `2026/2488 annex natural sources desert dust 40th 50th percentile moving minimum`.

4. 17 resultados. `site:eur-lex.europa.eu "2026/2488" "modelling" natural sources` | `site:eur-lex.europa.eu "2026/2488" "reference" "background" dust` | `site:miteco.gob.es 2024/2881 real decreto consulta calidad aire transposición 2026 normativa descuento`.

5. 18 resultados. `site:boe.es 2024/2881 DOUE "Artículo 16" "Artículo 31"` | `site:eur-lex.europa.eu "2026/2488" "02026" "natural sources" November 11`.

6. 17 resultados. `"978-92-68-44149-7" natural sources technical support report doi main findings Saharan dust` | `"Technical support document" demonstration subtraction exceedances attributable natural sources 2024/2881 European Commission 2026 moving percentile 50th` | `"Caracterización físico-química de aerosoles atmosféricos en el Mediterráneo occidental" Pey 2008 UPC 40 percentil repositorio` | `site:mase.gov.it ITALIAN ADJUSTMENT NATURAL CONTRIBUTION OF DESERT DUST IN PM10 2023 methodology 2024 report pdf`.

7. 19 resultados. `"44149-7" European Commission natural sources subtraction JRC publications DOI` | `site:op.europa.eu "demonstration and subtraction of exceedances attributable to natural sources" support document` | `site:publications.jrc.ec.europa.eu "demonstration and subtraction" "natural sources" technical support document`.

8. 21 resultados. `p40 Pey 2008 "40th percentile" African dust background 2009 Querol DOI Mediterranean` | `Commission natural sources dust "technical support document" air pollution 2026 Ricardo European Commission dust Annex` | `"9789268441497" natural sources air quality technical support document`.

9. 7 resultados. `site:eea.europa.eu "Particulate matter from natural sources and related reporting" doi 2012 10.2800` | `site:op.europa.eu "air pollution attributable to natural sources" "Technical support" 2026`.

10. 18 resultados. `"analysis of natural source and winter sanding and salting contributions" 2018 2023 doi publication 2025 methodology` | `"Determination of contributions to air pollution" "natural sources" "2024/2881" Prospect SIA ELLE` | `"Comparison of Methodologies for Assessing Desert Dust Contribution" 10.3390 Luis Portugal repositorio full text`.

11. 18 resultados. `"10.2779/0321011" "full report" PDF natural source contributions` | `"e8965325-5aed-11f0-a9d0-01aa75ed71a1" pdf natural sources contributions` | `"saharan dust" "analysis of natural source and winter sanding" 0321011 "Cyprus" 40 percentile` | `"978-92-9213-325-2" Particulate matter from natural sources 10.2800 DOI EEA`.

12. 0 resultados. `"analysis of natural source and winter sanding and salting contributions" "10.2779/0321011" site:op.europa.eu` | `site:environment.ec.europa.eu "Technical support document" "978-92-68-44149-7"`.

### Método y comparaciones con química

- Lote web principal. 20 resultados devueltos. Retenidos comision2011, achilleos2014, gobbi2013, vogel2025, ramadori2026 y marconi2014. Motivos restantes: duplicado de Marconi y Vogel, guías y síntesis con fuentes primarias ya representadas, aplicación a Hungría, un TFG, análisis de episodios sin el estimando, geoquímica de otros entornos y una entrada enciclopédica.

- Cadenas del lote: `"net dust load" "dust days" percentile mineral matter frequency bias PM10 Saharan` · `"moving percentile" African dust "frequency" validation dust load PM10 Querol Escudero mineral` · `Saharan dust background PM10 bias persistent events moving percentile mineral dust chemistry baseline fraction Barnaba Marconi` · `descuento aportes africanos percentil móvil fracción días polvo error materia mineral Montseny Lampedusa validación`.

### Régimen mediterráneo reanálisis e inferencia

- D–F1. Lote D/E/F inicialmente exploratorio, 30 enlaces combinados. Cadenas `Cyprus Agia Marina Saharan dust dust events frequency duration eastern Mediterranean PM10 dust source chemical composition primary study` · `CAMS European regional air quality reanalysis evaluation PM10 EMEP CHIMERE SILAM LOTOS EUROS Marécal 2015` · `MERRA-2 aerosol reanalysis dust evaluation AOD PM10 surface Europe Saharan dust Randles Buchard` · `Schuirmann 1987 two one-sided tests equivalence TOST Kunsch 1989 block bootstrap cluster Field Welsh 2007 article`. Retenidos identificados en este lote cams2021, achilleos2020 y papetta2026.

- D–F2. Lote D/E, 22 enlaces. Cadenas `Desert dust outbreaks on the regional background atmosphere of the Mediterranean basin Pey Querol 2013 dust outbreaks frequency duration DOI` · `Gkikas 2013 aerosol dust episodes Mediterranean 2000 2007 frequency duration ACP DOI` · `Marécal 2015 regional air quality forecasting ensemble MACC Europe 10.5194 CAMS observational PM10` · `CAMS reanalysis European air quality reanalyses DOI 10.24381 air quality dust aerosol individual model CDS`. Retenidos identificados en este lote gkikas2013 y cams2021.

- D–F3. Lote D/E, 28 enlaces. Cadenas `Pey Querol Alastuey 2013 African dust outbreaks regional background atmosphere Mediterranean basin dust contributions PM10 DOI Copernicus` · `Buchard 2017 MERRA-2 aerosol reanalysis 1980 onward part II Evaluation case studies doi Randles part I` · `Schuirmann 1987 comparison two one-sided tests power approach doi Field Welsh Bootstrapping clustered data 2007 doi` · `CAMS MERRA-2 dust assessment Mediterranean CAMS MERRA2 mineral dust outbreaks observations PM10 comparison dust aerosol reanalysis`. Retenidos identificados en este lote pey2013, buchard2017 y lacima2023.

- D–F4. Lote D/F, 26 enlaces. Cadenas `Schuirmann A comparison of the Two One-Sided Tests Procedure Power Approach 1987 Springer 10.1007` · `Field Welsh 2007 Bootstrapping clustered data JRSS B doi Oxford` · `Kunsch 1989 jackknife bootstrap general stationary observations 10.1214 block bootstrap projecteuclid` · `Desert dust outbreaks eastern Mediterranean 2006 2017 Crete Cyprus Israel 136693 10.1016`. Retenidos identificados en este lote schuirmann1987, field2007 y achilleos2020.

- D–F5. Lote de refutación, 18 enlaces. Cadenas `"moving percentile" "mineral matter" dust PM10 background frequency 'fraction' Escudero Barnaba Querol` · `"days affected by dust" "percentile" Saharan PM10 frequency consecutive background chemical evaluation "30"` · `"desert dust" "daily" "percentile" "background" "consecutive" bias PM10 attribution evaluate chemical mineral matter` · `"CAMS" "MERRA-2" "dust" "France" Germany Spain Saharan dust outbreaks monitoring observational "surface" PM10`. Retenidos identificados en este lote escudero2007, pey2013, nava2012 y tobias2020.

- D–F6. Segundo lote E/refutación, 26 enlaces combinados incluyendo recapturas de la misma llamada como open. Cadenas `CAMS regional air quality reanalyses 10.24381/7cc0465a datacite authors year Copernicus atmos data store` · `CAMS Europe regional air quality reanalysis desert dust evaluation aerosol surface mineral dust validation CAMS regional PM10 dust individual model European reanalysis` · `"fraction of dust days" "PM10" "dust" background mineral matter percentiles atmospheric Europe Saharan` · `dust outbreak PM10 subtraction bias mineral matter number of clean days rolling window quantile Saharan 2026 Querol Barnaba`. Retenidos identificados en este lote colette2025 y cams2021.

La localización dirigida por DOI y repositorios institucionales añadió la comprobación del estudio de Bimenyimana et al. (2026). Las etapas se solapan con OpenAlex, Consensus y el rastreo de referencias. Los conteos entre plataformas carecen de un denominador común.
