# Calibración del calendario de polvo de MERRA-2 en España

Ejecución del 7 de diciembre de 2026 conforme a DECISIONES, fila 61, y a la autorización de la fila 95. Las siete estaciones tienen el mismo peso. Se comparó cada marca de MERRA-2 con la marca de Querol en las fechas con PM10 válido. Se interpoló DUSMASS desde la malla original a las coordenadas exactas de la hoja Legend y se promediaron los 24 pasos centrados a la media hora de cada día UTC. Se evaluaron los 100 umbrales registrados entre 0,5 y 50 µg/m³, con desigualdad estricta y elección del umbral menor en caso de empate.

El máximo de κ medio fue **0,4496595771121148** a **22,5 µg/m³**, por debajo de la puerta de **0,60**. El máximo está en el interior de la rejilla. La regla descarta trasladar esta marca a Chipre y deja su validación química preespecificada sin ejecutar.

[El JSON](results.json) contiene toda la rejilla, las siete kappas y matrices de clasificación al umbral seleccionado, las coordenadas y los hashes del libro de Querol, código y 192 ficheros mensuales. Una segunda lectura HDF5 con interpolación bilineal explícita sobre medias diarias y cálculo de κ por acuerdo observado y esperado reprodujo la rejilla y las matrices. El número de días válidos y de días con polvo por estación coincidió con T1.

El 6 de diciembre llegó el Ca extraíble con HNO₃ medido por ICP-MS para Agia Marina, con 2016 sin datos. En el apartado 2.1.3.1 del [artículo metodológico de 2023](https://repository.cyi.ac.cy/bitstream/CyI/2002/1/1-s2.0-S0048969723033648-main.pdf#page=3), el 95–107 % corresponde al control de respuesta instrumental con In, Ge y Bi. La decisión de la fila 95 condicionaba la nota de tratamiento principal y de sensibilidad del Ca a superar la puerta. La calibración no utilizó ese fichero ni hizo cálculos de error de carga de polvo.

La sensibilidad química con marca MERRA-2 en Montseny y Montsec, punto 6 de la fila 61, queda pendiente y es un análisis distinto de esta calibración.

## Reproducir

Desde la raíz del repositorio y con las dependencias científicas instaladas en `.venv`:

```bash
.venv/bin/python -B -m validation_external.calibrate_merra2_spain \
  /home/fede/dust_results/merra2_raw/spain /tmp/merra2-spain-calibration.json
```
