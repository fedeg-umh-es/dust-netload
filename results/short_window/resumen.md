# Ventana corta ±3 días: análisis secundario (filas 62 y 82)

Implementación propia, no reproducción verificada del método de Barnaba et al. (2017). Las categorías «no concluyente» se informan como tales: no se concluye equivalencia ni efecto.

## Muestras y episodios por estación y estrato de f

| Estación | Estrato | Muestras | Episodios | Muestras sin fondo | Episodios perdidos | Muestras PM10 < fondo | Muestras sensibilidad | Episodios sensibilidad |
|---|---|---|---|---|---|---|---|---|
| MSC | high | 14 | 11 | 1 | 1 | 2 | 11 | 9 |
| MSC | low | 9 | 7 | 0 | 0 | 1 | 8 | 7 |
| MSY | high | 23 | 16 | 0 | 0 | 1 | 22 | 15 |
| MSY | low | 29 | 26 | 2 | 2 | 11 | 16 | 15 |

Un episodio perdido es el que tiene menos de 2 días válidos sin polvo entre sus 6 días de ventana (no se amplía). Un episodio puede tener muestras en ambos estratos y contarse en los dos.

## Resultados (Δ, IC 90 %, IC 95 %; µg/m³ por día con polvo)

| Variante | n alto / bajo | Δ [IC90] [IC95] | Réplicas válidas | Decisión |
|---|---|---|---|---|
| principal | 36 / 36 | 0.602 [-1.847, 3.115] [-2.305, 3.672] | 10000 (100.0 %) | equivalencia |
| diapason_fiel | 33 / 24 | -1.691 [-4.271, 0.963] [-4.716, 1.493] | 10000 (100.0 %) | equivalencia |

## Nota sobre la sensibilidad «DIAPASON fiel»

La variante excluye los días con PM10 < fondo del episodio, es decir, una selección hecha sobre la propia carga neta: solo quedan los días con carga ≥ 0. Esa selección puede desplazar Δ y afecta de forma desigual a los estratos (ver «Muestras PM10 < fondo» arriba, con más exclusiones en Montseny con f baja). Se informa como sensibilidad, no como estimador alternativo; no se interpreta como efecto ni como corrección del método. Los días excluidos no se ponen a cero.

## Control

Puerta D superada: `e_q50_w31` congelada reproduce Δ = -0.15406520078700683 e IC90 [-2.631899508028562, 2.2712900960857576].

Días con SIN NAF presente y PM10 ausente (debe ser 0): MSY 0, MSC 0.
