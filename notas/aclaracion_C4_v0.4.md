# Aclaración operativa de C4 — v0.4 (borrador)

**Estado:** antecedente, sustituido por v0.6 (aprobada el 2026-11-19). Borrador para revisión de Fede. No registrado en DECISIONES. No autoriza cálculos. Sustituye a la v0.3.

**Cambios respecto a la v0.3** (decididos por Fede el 2026-11-19, a propuesta de Claude): (1) A se registra como aclaración de C4, no como desviación; (2) B usa el contraste congelado con P40; (3) se suprimen los escenarios adicionales; (4) el año completo sigue el criterio de cobertura mínima de la directiva.

## 1. Qué aclara

El protocolo v1.0 (`PROTOCOLO_v1.0.md@protocol-v1.0`, línea 115) prevé en C4, si hay equivalencia, «acotar el cambio máximo» de la carga descontable anual y de los días por encima de 45 µg/m³, en Víznar, Níjar, Alcornocales, Zarra y El Pinós, 2001–2016. No fija la regla operativa. La línea 21 ya usa la misma lógica para derivar el umbral: un error por día con polvo multiplicado por los días con f ≥ 0,4 da su efecto sobre la media anual. Esta aclaración aplica esa lógica al intervalo obtenido.

**Lo que se acota:** el cambio atribuible a la dependencia del error respecto de f (componente diferencial), no el sesgo absoluto del método. Δ no identifica el sesgo absoluto: un sesgo común a ambos estratos se cancela.

## 2. Valores de escenario

| Sensibilidad | Contraste congelado (`results/stage2/results.json`) | Uso |
|---|---|---|
| A | `primary` (P50, 31 días): extremos del IC 90 % | Estimador evaluado en el paper |
| B | `secondary.q40` (P40, 31 días): extremos del IC 90 % | Base P40 del descuento oficial |

Se usan los valores completos del JSON; se redondea solo al presentar. Cada extremo se denota δ (µg/m³ por día con polvo): diferencia hipotética de error medio entre f alta y la referencia de f baja.

**Supuestos declarados:** (i) trasladabilidad desde Montseny y Montsec a las cinco estaciones; (ii) en B, la ventana de 31 días del contraste frente a la de 30 del descuento oficial (fila 64).

**Convenio de signo:** D_escenario = D_base − δ. δ < 0 aumenta el descuento; δ > 0 lo reduce. Al transformar un intervalo de δ se invierten signo y orden.

## 3. Días elegibles

Regla literal de `analysis-real-v1.0`: día válido con PM10 disponible; día con polvo si es válido y `SIN NAF` está ausente; f con al menos 20 días válidos en la ventana centrada de 31. Sin imputación.

- **A:** días con PM10 válido y f calculable. Numerador: de ellos, días con polvo y f ≥ 0,4.
- **B:** además, descuento base disponible. Mismos días en referencia y escenario.

Por estación se informa: días del periodo, con PM10 válido, con f calculable, días de A con polvo y f alta, exclusiones de B por falta de descuento, y cobertura anual.

## 4. Sensibilidad A

N_alta = 365 × (días elegibles con polvo y f ≥ 0,4) / (días elegibles de A).

ΔL_alta(δ) = −δ × N_alta / 365, en µg/m³ de media anual.

Es un recuento anualizado a partir de la proporción observada en 2001–2016, no la media de los recuentos anuales. No incluye los días intermedios (0,2 < f < 0,4) ni estima el cambio total de la carga descontable.

## 5. Sensibilidad B

**Base:** columna `Net dust load` de cada estación en `Supplementary net dust contributions Spain.xlsx` (SHA-256 45ec9178…): Víznar W, Níjar Y y Alcornocales AA en `SE Iberia`; Zarra AR y El Pinós AV en `E Iberia`. La hoja `Legend` no la define. Su relación está verificada numéricamente solo en El Pinós 2013–2016 (`validation_external/validate_external.py`, apartado 4; fila 63): igual a PM10 − PERC 40 redondeado (30 días, −14/+15) con mínimo 0 en 286 de 298 días con polvo; las 12 diferencias y los 2 días con `Net dust load` > PM10 están listados. Las unidades son µg/m³ por la identidad del PM10 de El Pinós con la EEA (apartado 2).

**Primer paso obligatorio del código de C4, antes de cualquier recuento:** repetir esa comprobación de identidad en las cinco estaciones y en 2001–2016, e informar por estación los días comparables, los idénticos y los discrepantes. Los días discrepantes se mantienen con el valor publicado y se informan; si en alguna estación la identidad no se cumple en la mayoría de los días con polvo, C4 se detiene en esa estación y se consulta antes de seguir.

- Referencia: D_ref = max(0, min(PM10, D_base)).
- Escenario, días con polvo y f ≥ 0,4: D_esc = max(0, min(PM10, D_base − δ)); resto de días: D_esc = D_ref.
- Superación: PM10 − D > 45 µg/m³ (estricto).
- ΔS = S_escenario − S_referencia, total del periodo normalizado a 365 días, y por año completo.
- **Año completo:** cobertura de PM10 válido ≥ 90 % de los días del año, criterio de cobertura mínima de las directivas 2008/50/CE y (UE) 2024/2881. Se informan con signo el mayor aumento y la mayor reducción anual entre años completos; si una estación no tiene ninguno, se indica y no se informan extremos para ella.
- Se informa cuántos D_base requieren recorte.

## 6. Declaraciones al presentar C4

- A es la cota que el protocolo preveía, restringida al componente diferencial y bajo trasladabilidad; no es una cota del sesgo absoluto ni del cambio total.
- B es un desplazamiento uniforme hipotético; no representa la distribución diaria del error ni una evaluación de cumplimiento.
- Las normalizaciones usan días observados y no corrigen sesgos por datos ausentes.
- Los resultados principales eran conocidos al redactar esta aclaración.

## 7. Pendiente antes de ejecutar

Validación de Fede y registro en DECISIONES. Después: código nuevo para C4, sin tocar las etapas congeladas.
