# Regla operativa de C4 — v0.5 (borrador)

**Estado:** antecedente, sustituido por v0.6 (aprobada el 2026-11-19). Borrador para revisión de Fede. No registrado en DECISIONES. No autoriza cálculos. Sustituye a v0.3 y v0.4.

## 1. Alcance y relación con el protocolo

El protocolo v1.0 (`PROTOCOLO_v1.0.md@protocol-v1.0`, línea 115) prevé en C4, si hay equivalencia, «acotar el cambio máximo» de la carga descontable anual y de los días por encima de 45 µg/m³ en Víznar, Níjar, Alcornocales, Zarra y El Pinós, 2001–2016, sin fijar la regla operativa.

Esta regla **cumple C4 solo en parte y se registra como desviación de alcance**: A y B son sensibilidades condicionales que trasladan el IC 90 % de Δ a los días con polvo y f ≥ 0,4. No cubren los días intermedios (0,2 < f < 0,4) ni el sesgo común a ambos estratos, que Δ no identifica, y no son límites por estación, año o día. No se presentarán como la cota general prevista.

## 2. Valores de escenario

| Sensibilidad | Contraste congelado (`results/stage2/results.json`) |
|---|---|
| A | `primary` (P50, 31 días): extremos del IC 90 % |
| B | `secondary.q40` (P40, 31 días): extremos del IC 90 % |

Valores completos del JSON; redondeo solo al presentar. Cada extremo es δ (µg/m³ por día con polvo): diferencia hipotética de error medio entre f alta y la referencia de f baja. `secondary.q40` es un contraste secundario: sus extremos se usan como escenario, sin heredar la decisión del principal.

Supuestos declarados: trasladabilidad desde Montseny y Montsec; en B, ventana de 31 días del contraste frente a 30 del descuento oficial (fila 64).

Signo: D_escenario = D_base − δ. Al transformar un intervalo de δ se invierten signo y orden.

## 3. Días y marca

Regla literal de `analysis-real-v1.0`: día válido con PM10 disponible; día con polvo si es válido y `SIN NAF` está ausente; f con al menos 20 días válidos en la ventana centrada de 31. Sin imputación.

## 4. Sensibilidad A

Días elegibles: PM10 válido y f calculable. N_alta = 365 × (elegibles con polvo y f ≥ 0,4) / (elegibles).

ΔL_alta(δ) = −δ × N_alta / 365 (µg/m³ de media anual). Recuento anualizado desde la proporción observada en 2001–2016, no media de recuentos anuales.

## 5. Sensibilidad B

### 5.1 Base

Columna `Net dust load` de cada estación en `Supplementary net dust contributions Spain.xlsx` (SHA-256 45ec9178…): Víznar W, Níjar Y, Alcornocales AA (`SE Iberia`); Zarra AR, El Pinós AV (`E Iberia`). `Legend` no la define.

Evidencia previa (fila 63; `validation_external/validate_external.py`, apartado 4): en El Pinós 2013–2016, 286 de 298 días con polvo coinciden con PM10 − PERC 40 redondeado (30 días, −14/+15), mínimo 0, **bajo la regla de comparación del script** (`Net dust load` ausente sustituido por 0; `np.isclose` con su tolerancia relativa por defecto y `atol=1e-9`). Las unidades µg/m³ están verificadas para el PM10 de El Pinós (apartado 2); para `Net dust load` son una inferencia coherente con la reconstrucción.

**Días sin polvo:** D_base = 0. Es la definición del descuento oficial, que solo se aplica en días con aporte africano (`validation_external/pipeline.py`, `netload`). Un blanco en día sin polvo es estructural; un blanco en día con polvo es un descuento ausente: ese día queda fuera de B y se informa.

### 5.2 Comprobación previa obligatoria (antes de cualquier recuento)

Por estación, 2001–2016, sobre los días con polvo con `Net dust load` publicado y reconstrucción calculable (días comparables): identidad si |publicado − reconstruido| ≤ 1e-6 µg/m³, sin tolerancia relativa ni sustitución de ausentes. Se informan: días con polvo, comparables, idénticos, discrepantes y con descuento ausente.

Puerta operativa (umbral propuesto, no validación de los valores discrepantes): si los idénticos son menos del 90 % de los comparables, o no hay comparables, B no se calcula para esa estación y se consulta. Los discrepantes entran con su valor publicado como entrada y después se recortan como cualquier otro (5.3).

### 5.3 Referencia y escenario

Días elegibles: PM10 válido, f calculable y D_base definido según 5.1. Mismos días en referencia y escenario.

- D_ref = max(0, min(PM10, D_base)). Se informa cuántos D_base cambian por el recorte.
- Días con polvo y f ≥ 0,4: D_esc = max(0, min(PM10, D_base − δ)); resto: D_esc = D_ref.
- Superación: PM10 − D > 45 µg/m³ (valor diario de 2030; análisis histórico, no evaluación de cumplimiento).
- ΔS = S_escenario − S_referencia.

### 5.4 Presentación

- Total del periodo normalizado a 365 días, con denominador efectivo y cobertura.
- Por año: solo años con cobertura efectiva de días elegibles de B ≥ 90 % (umbral de trabajo inspirado en la cobertura mínima de las directivas 2008/50/CE y (UE) 2024/2881; no acredita el resto de requisitos normativos). Para cada δ por separado, se informa con signo el mayor aumento y la mayor reducción anual; si no hay aumento o reducción, se escribe «ninguno»; si la estación no tiene años que cumplan, se indica y no se informan extremos.

## 6. Declaraciones al presentar C4

- C4 se ha ejecutado con alcance reducido respecto al protocolo (desviación registrada): no se ha obtenido la cota general del cambio máximo.
- A y B son escenarios condicionales, bajo trasladabilidad; B aplica un desplazamiento uniforme que no representa la distribución diaria del error.
- Las normalizaciones usan días observados y no corrigen sesgos por datos ausentes.
- Los resultados principales eran conocidos al redactar esta regla.

## 7. Pendiente

Validación de Fede y registro en DECISIONES. Después: código nuevo para C4, sin tocar las etapas congeladas.
