# Ventana corta por episodio (±3 días): comprobación de reproducción

**Estado:** no es la fuente citada en el manuscrito. La ejecución canónica es `results/short_window/` (commit `b854999`).

- Código: `analysis/sens_pm3_episode.py`; tests en `tests/test_sens_pm3.py` (commit `b3493120`).
- Resultado: coincide con `results/short_window/` en Δ, IC 90 % y 95 %, n, categoría y recuentos de los estratos alta y baja, con todos los decimales. Equivalencia de nombres: `keep_negative` = `principal`; `diapason_exclude` = `diapason_fiel`.
- Aporta, además, `counts.csv` (incluye el estrato intermedio, fuera del contraste), hashes de las entradas y tres tests de la función de fondo.

## Límite de la coincidencia

Comparte con `short_window` el uso de `station_series()` y `ar.contrast` del código congelado (calendario, marca de polvo, episodios y contraste). No es una réplica independiente de esas partes.

## Incidencias registradas

- Montsec guarda identificadores como `MSC-6.0` en el CSV y el calendario devuelve `MSC-6`. Según el informe de la ejecución, se trató el sufijo como diferencia de formato solo en la comprobación de coincidencia (169 muestras), y el bootstrap usó los identificadores originales.
- `resumen.md` contiene la expresión "con MM como referencia", sin significado definido. No se ha modificado el archivo.
