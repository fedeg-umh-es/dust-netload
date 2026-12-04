# Ventana corta por episodio en Montseny y Montsec

Análisis secundario de las filas 62 y 82 de DECISIONES, con MM como referencia. Cada episodio comparte la mediana de los días válidos sin polvo entre los tres anteriores y los tres posteriores. Se requieren al menos dos días válidos.

Δ e intervalos en µg/m³ por día con polvo.

| Variante | n alta/baja | Δ | IC 90 % | IC 95 % | Réplicas válidas | Categoría |
|---|---:|---:|---:|---:|---:|---|
| `keep_negative` | 36/36 | 0,602 | [−1,847 a 3,115] | [−2,305 a 3,672] | 10000 | equivalencia |
| `diapason_exclude` | 33/24 | −1,691 | [−4,271 a 0,963] | [−4,716 a 1,493] | 10000 | equivalencia |

| Estación | Estrato | Muestras | Muestras sin fondo | Episodios sin fondo | Excluidas en DIAPASON |
|---|---|---:|---:|---:|---:|
| MSC | high | 14 | 1 | 1 | 2 |
| MSC | low | 9 | 0 | 0 | 1 |
| MSC | mid | 41 | 0 | 0 | 6 |
| MSY | high | 23 | 0 | 0 | 1 |
| MSY | low | 29 | 2 | 2 | 11 |
| MSY | mid | 53 | 0 | 0 | 6 |

Cada episodio se cuenta una vez por estación y estrato en el que tiene muestras. Si aporta muestras a varios estratos, aparece en cada uno.

Los episodios diarios coinciden con los congelados en las 169 muestras. El control con `e_q50_w31` reprodujo Δ = −0,154 e IC 90 % [−2,632 a 2,271].
