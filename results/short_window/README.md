# Ventana corta por episodio (±3 días): ejecución canónica

**Estado:** fuente de los resultados citados en el manuscrito (Métodos, Resultados y Tabla S5, commit `d918e13`).

- Código: `analysis/short_window.py` (commit `b854999`).
- Análisis secundario preregistrado, filas 62 y 82 de DECISIONES. Fondo por episodio atribuido a F. Barnaba (comunicación personal).
- Variantes: `principal` (conserva los valores con PM10 < fondo) y `diapason_fiel` (los excluye).

## Comprobación de reproducción

`results/sens_pm3_episode/` (commit `b3493120`) repite el análisis con otro módulo y da los mismos Δ, IC 90 % y 95 %, n, categoría y recuentos en los estratos del contraste, con todos los decimales. Equivalencia de nombres: `principal` = `keep_negative`; `diapason_fiel` = `diapason_exclude`.

## Límite de esa coincidencia

Ambas ejecuciones usan `station_series()` y `ar.contrast` del código congelado (`analysis-real-v1.0`) para el calendario, la marca de polvo, los episodios y el contraste. La coincidencia confirma el cálculo del fondo por episodio y su cableado, no una réplica independiente de la marca de polvo ni de los episodios.
