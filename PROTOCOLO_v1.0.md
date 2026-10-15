# Protocolo: sesgo del descuento de polvo africano

Oct 15, 2026 · @Profesor

Versión 1.0, validada por Fede el 15-10-2026; es la versión que se congela en el repositorio. Fija la pregunta, los datos, el análisis y las reglas de decisión antes de calcular ningún sesgo. Una vez validado, se congela con hash y commit en el repositorio, y desde ese momento cualquier cambio queda registrado como desviación.

## Pregunta e hipótesis

**Pregunta.** ¿Cambia el error del método del percentil móvil al estimar la carga neta diaria de polvo africano en PM10 según la fracción f de días con polvo en la ventana de 30 días?

**Hipótesis H1.** El error medio por día con polvo difiere entre ventanas con f ≥ 0,4 y ventanas con f ≤ 0,2. El contraste es bilateral. Como hipótesis, no como afirmación, esperamos sobreestimación con f alta: el fondo se calcula entonces con pocos días sin polvo, que pueden no representar el fondo de los días con polvo.

**Estimando principal.** Para cada día con polvo, e es la carga neta estimada por el método menos la carga de referencia, en µg/m³:

```latex
\Delta = \bar{e}\,(f \ge 0.4) - \bar{e}\,(f \le 0.2)
```

Un sesgo constante del método se cancela en Δ. Querol et al. (2026) miden +2,4 ± 4,0 µg/m³ con p50 en Montseny. Las ventanas intermedias (0,2 < f < 0,4) entran solo en el análisis secundario, con f como variable continua.

**Umbral de relevancia: 5 µg/m³ por día con polvo.** Se deriva del límite anual de 2030: un cambio de 1 µg/m³ en la media anual, el 5 % de 20 µg/m³. Víznar, Níjar y Alcornocales tienen entre 64 y 76 días con polvo al año en ventanas con f ≥ 0,4 (media 71). Por tanto:

```latex
\Delta_{\mathrm{SESOI}} = \frac{1\ \mu g\,m^{-3} \times 365}{71} \approx 5.1 \;\rightarrow\; 5\ \mu g\,m^{-3}
```

## Datos

Los datos reales vienen de un conjunto público de Querol; el mundo modelado, del reanálisis europeo de CAMS. Elche entra al final como validación externa.

| Fuente | Qué aporta | Periodo | Estado |
| --- | --- | --- | --- |
| [Querol, Mendeley Data](https://data.mendeley.com/datasets/ndhh3zfkxk) (DOI 10.17632/ndhh3zfkxk.1) | PM10 diario de unas 40 estaciones de fondo regional, marca oficial de días con polvo, PERC 40 y carga neta | 2001–2016 | Licencia CC BY 4.0 |
| Mismo conjunto, Montseny | Química de PM10: 747 muestras con Al2O3, SiO2, Ca, Fe, K, Mg, Na, Ti | 2009–2016 | Descargado |
| Mismo conjunto, Montsec | Química de PM10: 778 muestras | 2009–2017; marca de polvo solo hasta 2016 | Descargado |
| [Reanálisis europeo CAMS](https://ads.atmosphere.copernicus.eu/datasets/cams-europe-air-quality-reanalyses) | PM10 y polvo PM10 en superficie, horario, 0,1°, por modelo | Polvo 2018–2024 validado; MONARCH desde 2021 | Descarga probada: 897 MB por mes, variable y modelo |
| Química de Elche (Física Aplicada UMH) | Validación externa en el sureste | Por confirmar | Solicitud preparada |
| Calendarios anuales del MITECO | Marca oficial de días con polvo posterior a 2016 | Según años de Elche | Por descargar |

CAMS califica su polvo de experimental y recomienda usarlo con cautela. Por eso el mundo modelado se replica en varios modelos.

## Definiciones

- **Día con polvo (datos reales):** PM10 presente y columna SIN NAF vacía en el conjunto oficial, que recoge la marca experta. En todas las estaciones SIN NAF coincide con PM10 en los días sin polvo, salvo Montseny (79 %), porque en 2002, 2003, 2011 y 2014 su PM10 está redondeado a enteros. La marca de polvo no cambia y el fondo se calcula con los valores con decimales de SIN NAF.
- **Fracción f:** proporción de días con polvo entre los días válidos de una ventana centrada de 31 días (15 antes, 15 después). Se exigen al menos 20 días válidos. Estratos: alta f ≥ 0,4; baja f ≤ 0,2.
- **Método:** el fondo es el percentil q del PM10 de los días sin polvo en la ventana centrada de 31 días. La carga neta es PM10 menos el fondo, solo en días con polvo. Esta implementación reproduce el PERC 40 oficial con un error medio de 0,2–0,3 µg/m³.
- **Percentil:** p50 como principal, por ser la recomendación actual (Querol et al. 2026). p40 (EC 2011) y p30 (Escudero et al. 2007) como secundarios. Ventana de 7 días solo como sensibilidad.
- **Referencia química principal:** materia mineral (MM) del día con polvo, con las ecuaciones 1–24 de Querol et al. (2026) y SiO2 = 3 × Al2O3. Es la misma referencia con la que validaron el método.
- **Referencia química alternativa:** MM del día con polvo menos la mediana de MM de las muestras sin polvo de la misma ventana. Solo como sensibilidad.
- **Referencia en el mundo modelado:** el polvo PM10 del propio modelo ese día.
- **Día con polvo en el mundo modelado:** polvo del modelo por encima de un umbral calibrado para que cada estación tenga su frecuencia oficial de días con polvo de 2001–2016. Sensibilidad con umbrales fijos de 2, 3 y 5 µg/m³.

## Mundo modelado

En el reanálisis el polvo verdadero se conoce, así que el error del método se mide sin incertidumbre de referencia y se puede descomponer.

- **Modelos:** EMEP, CHIMERE, SILAM y LOTOS por separado, porque en cada uno PM10 y polvo son coherentes entre sí. El ensemble, solo como referencia. MONARCH, especializado en polvo, como sensibilidad en 2021–2024.
- **Periodo:** 2018–2024, reanálisis validado.
- **Puntos:** las celdas de las estaciones de fondo regional del conjunto de Querol, con las coordenadas de su hoja Legend.
- **Proceso por fichero:** descargar un mes, recortar a la península, calcular medias diarias (días UTC, al menos 18 de 24 horas), guardarlas en NetCDF comprimido, registrar el sha256 y borrar el fichero bruto.
- **Volumen:** 2 variables × 84 meses × 4 modelos = 672 ficheros, unos 600 GB de transferencia y unas 15 h a 81 s por fichero (medido en la prueba). En disco solo quedan los recortes. El ensemble añade 168 ficheros, unos 150 GB.
- **EAC4 queda fuera:** el reanálisis europeo ya da cuatro modelos independientes, y EAC4 solo ofrece el polvo como razón de mezcla por niveles, lo que obliga a conversiones adicionales.

**Descomposición del error (C1).** Con N = PM10 − polvo (componente sin polvo), D el polvo del modelo, nd los días sin polvo de la ventana y Q\_q su percentil, el error de cada día con polvo se separa exactamente en tres términos:

```latex
e_t = \underbrace{\left(N_t - \bar N_{nd}\right)}_{\text{selección}} + \underbrace{\left(\bar N_{nd} - Q_q(N_{nd})\right)}_{\text{percentil}} + \underbrace{\left(Q_q(N_{nd}) - Q_q(N_{nd}+D_{nd})\right)}_{\text{polvo residual}}
```

El ruido por tener pocos días sin polvo se mide aparte, como la dispersión de Q\_q según el número de días sin polvo de la ventana.

**Criterio de robustez.** El efecto en el mundo modelado se considera robusto si Δ tiene el mismo signo y |Δ| ≥ 5 µg/m³ en al menos 3 de los 4 modelos. Si no, se informa como dependiente del modelo, y la decisión la toman los datos reales.

## Datos reales

El contraste con química real usa Montseny y Montsec juntos. Los recuentos son de la etapa 0, sin haber mirado ningún error:

| Estación | f ≥ 0,4: muestras (episodios) | f ≤ 0,2: muestras (episodios) |
| --- | --- | --- |
| Montseny | 23 (16) | 29 (26) |
| Montsec | 14 (11) | 9 (7) |
| Total | 37 (27) | 38 (33) |

- **Agregación:** análisis principal con las dos estaciones juntas y un efecto fijo de estación. Montseny sola, como secundario. Esta regla se fijó después de ver los recuentos y antes de ver ningún error; el artículo lo dirá así.
- **Estación del año:** 29 de las 37 muestras con f alta son de junio a agosto, frente a 12 de 38 con f baja. Para que Δ no refleje solo el verano, se repite el contraste restringido a abril–septiembre (34 frente a 26 muestras) y con un ajuste por mes.
- **Regla:** solo se afirma dependencia de f si el contraste principal y el de abril–septiembre caen en la misma categoría de decisión.
- **Potencia (inferencia):** con la dispersión del error publicada por Querol et al. (DE 4,0 µg/m³) y 37 frente a 38 muestras, el error estándar de Δ sería de unos 0,9 µg/m³. Basta para distinguir 0 de 5, aunque el bootstrap por episodios lo ensanchará.

## Análisis y reglas de decisión

Los intervalos se calculan con bootstrap por conglomerados: cada conglomerado es un episodio de días con polvo consecutivos. Se usan 10 000 réplicas, intervalos por percentiles y semilla fija. Las filas se evalúan en orden y se aplica la primera que se cumpla:

| Resultado | Criterio | Qué se afirma |
| --- | --- | --- |
| Efecto relevante | IC 95 % excluye 0 y \|Δ\| estimado ≥ 5 µg/m³ | El error depende de f; se desarrolla y valida una corrección (C3a) |
| Efecto pequeño | IC 95 % excluye 0 e IC 90 % dentro de ±5 µg/m³ | Hay dependencia, sin relevancia regulatoria; se trata como equivalencia |
| Equivalencia | IC 90 % dentro de ±5 µg/m³ (TOST, α = 0,05) | El método es robusto a f en el rango observado (C3b) |
| No concluyente | Ninguna de las anteriores | No se escribe: se amplían datos (Elche, más años) |

**Análisis secundarios**, que no deciden: pendiente de e frente a f continua; percentiles p40 y p30; ventana de 7 días; referencia química alternativa; Montseny sola.

**Corrección, solo si hay efecto relevante.** Candidata única, fijada aquí: una ventana que se amplía hasta reunir N días sin polvo. N se elige entre 10, 15 y 20 dejando un año fuera en Montseny, y se evalúa en Montsec sin reajustar.

## Validación externa y consecuencia regulatoria

**Elche.** El código y estas reglas se congelan antes de abrir sus datos. Hasta entonces solo se comprueba el formato y se cuentan muestras.

- La carga neta se calcula en la estación de fondo regional de referencia, El Pinós, como en la práctica oficial, y se compara con la MM de Elche en los días con polvo.
- f sale del calendario oficial: el conjunto de Querol hasta 2016 y los informes del MITECO después.
- Si el grupo tiene contribuciones PMF del factor africano, se usan como referencia de sensibilidad.
- Se considera replicado si Elche cae en la misma categoría de la tabla de decisión que Montseny y Montsec.

Elche es fondo urbano y el método oficial se aplica en fondo regional. Querol et al. (2026) también validaron en fondo urbano, así que es defendible, pero irá como limitación.

**Consecuencia regulatoria (C4).** Con las series de fondo regional de 2001–2016 (Víznar, Níjar y Alcornocales en el sur; Zarra y El Pinós en el este) se calcula la carga descontable anual y el número de días por encima de 45 µg/m³. Se compara el método oficial con la corrección (si hay efecto) o se acota el cambio máximo (si hay equivalencia). Se presenta como cambio en la carga descontable, no como cumplimiento de ninguna zona.

## Límites de las afirmaciones y amenazas

**No se afirmará:**

- Que el método oficial está sesgado, a partir solo del mundo modelado.
- Que la causa son las advecciones atlánticas, sin demostrarlo.
- "Primer estudio".
- Nada sobre cumplimiento de ninguna zona.

**Amenazas y cómo se tratan:**

| Amenaza | Tratamiento |
| --- | --- |
| f alta concentrada en verano | Contraste en abril–septiembre y ajuste por mes |
| La MM incluye polvo local y no los componentes que viajan con el polvo | El sesgo constante se cancela en Δ; referencia alternativa como sensibilidad |
| La marca oficial es juicio experto; en el mundo modelado es una marca oráculo | Sensibilidad que añade o quita al azar el 10 % de los días con polvo |
| Polvo experimental en CAMS | Robustez exigida en 3 de 4 modelos |
| Montsec y Montseny difieren en altitud y régimen | Efecto fijo de estación; Montseny sola como secundario |
| El grupo de Querol (IDAEA) podría publicar algo similar | Avanzar rápido y anclar el trabajo en el sureste |

## Pendientes antes de congelar

La descarga del reanálisis puede empezar antes de congelar, porque no implica mirar ningún error.

- [x] Validar este protocolo (Fede, 15-10-2026)
- [x] Licencia del conjunto de Querol: CC BY 4.0 (comprobada por Fede, 15-10-2026); exige citar el conjunto
- [x] Montseny: la diferencia entre SIN NAF y PM10 es redondeo a enteros en 2002, 2003, 2011 y 2014 (±0,5 µg/m³, media 0,01)
- [x] Componentes de las ecuaciones 1–24 presentes en Montseny y Montsec; Ti y Mn faltan en el 1,7 % de las muestras de Montsec y su aporte a la MM se toma como 0
- [ ] Descargar el reanálisis (4 modelos, 2018–2024) con recorte y borrado: en curso desde el 15-10-2026
- [ ] Congelar: commit, hash y etiqueta protocol-v1.0 en el repositorio

## Fuentes

- Querol, X. et al. (2026). Atmospheric Environment 370, 121831. [Artículo](https://www.sciencedirect.com/science/article/pii/S1352231026000609)
- Querol, X. (2020). Data for: African dust and air quality over Spain: Is it only dust that matters? [Mendeley Data](https://data.mendeley.com/datasets/ndhh3zfkxk)
- [CAMS European air quality reanalyses, ADS](https://ads.atmosphere.copernicus.eu/datasets/cams-europe-air-quality-reanalyses)
- [Documentación de los reanálisis europeos de CAMS, ECMWF](https://confluence.ecmwf.int/spaces/CKB/pages/228864840/CAMS+Regional+European+air+quality+reanalyses+data+documentation)
- [Límites de 2030 de la Directiva (UE) 2024/2881, ARPAE Ecoscienza](https://www.arpae.it/it/ecoscienza/numeri-ecoscienza/anno-2026/numero-1-anno-2026/aria/3-la-nuova-direttiva-aria-ue-obiettivi-e-criticita-01-2026.pdf)
