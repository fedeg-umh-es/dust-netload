# C4 — Conditional sensitivity analysis (draft for review)

## Proposed Methods text

We examined two conditional scenarios to illustrate how the differential error between high- and low-*f* dust days could affect annual dust contributions and the number of days above a daily PM₁₀ threshold. This analysis has a narrower scope than the maximum-change bound envisaged in the protocol and was specified after the main results were known. It assumes that the contrast estimated at Montseny and Montsec is transferable to the five stations. The low-*f* error is a reference for the differential component; it is not assumed to be zero.

For scenario A, we applied each endpoint of the 90% confidence interval for the primary p50, centred 31-day contrast, Δ (−2.632 and +2.271 µg m⁻³ per dust day), to the observed proportion of eligible days classified as dusty with *f* ≥ 0.4. The resulting change in the annual mean contribution is −δ times that proportion, where δ is the selected endpoint. The proportion was calculated over 2001–2016 for each station; it is not a mean of annual counts.

For scenario B, we used the endpoints of the 90% confidence interval for the secondary p40, centred 31-day contrast (δ = −3.088 and +1.731 µg m⁻³ per dust day). On high-*f* dust days, each scenario subtracted δ uniformly from the published net dust load. The reference used the published net dust load, constrained to the interval from zero to measured PM₁₀; the shifted load was constrained in the same way. On non-dust days the deduction was set to zero. We counted days with adjusted PM₁₀ strictly above 45 µg m⁻³ in the same eligible observations under the reference and each scenario. Dust days without a published load were excluded. For B, the target period excluded 2004–2006 at Víznar, Níjar and Zarra; Alcornocales and El Pinós retained 2001–2016. The 31-day p40 contrast differs from the 30-day window used in the official deduction procedure. The 45 µg m⁻³ value is used here as a historical scenario threshold; this analysis is not an assessment of regulatory compliance.

## Proposed Results text

Under scenario A, the hypothetical changes in the annual mean differential component ranged from −0.50 to +0.58 µg m⁻³ across the five stations and two endpoints (Table below). Under scenario B, neither shift changed the number of days above 45 µg m⁻³ at any station. This result applies to the eligible observations and the two evaluated shifts; it does not establish general robustness to other error distributions or settings. Coverage was particularly limited at Níjar: 883 of 4,748 target-period days were eligible (18.6%).

| Station | A: eligible days / calendar days | A: change at δ = −2.632 | A: change at δ = +2.271 | B: eligible days / calendar days | B: coverage | B: reference days > 45 | B: change under either shift | B: years with ≥90% coverage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Víznar | 5,428 / 5,844 | +0.54 | −0.46 | 4,377 / 4,748 | 92.2% | 11 | 0 | 11 |
| Níjar | 1,898 / 5,844 | +0.47 | −0.40 | 883 / 4,748 | 18.6% | 8 | 0 | 1 |
| Alcornocales | 2,359 / 5,844 | +0.58 | −0.50 | 2,357 / 5,844 | 40.3% | 6 | 0 | 3 |
| Zarra | 5,563 / 5,844 | +0.24 | −0.21 | 4,491 / 4,748 | 94.6% | 1 | 0 | 11 |
| El Pinós | 2,258 / 5,844 | +0.23 | −0.20 | 2,255 / 5,844 | 38.6% | 5 | 0 | 2 |

*Table note.* A changes are in µg m⁻³ of annual mean; endpoint labels are rounded for display and calculations use the stored full-precision endpoints. A eligibility requires valid PM₁₀ and calculable *f*. B additionally requires a defined deduction on dust days. Coverage is eligible days divided by calendar days in the applicable target period. The ≥90% criterion is a working coverage rule for reporting annual results, not evidence that other regulatory data-quality requirements are met. B's reference deduction was clipped on two days at El Pinós and no days at the other stations. Among dust days with valid PM₁₀ and calculable *f* in the B target periods, published dust loads were missing on 3, 4, 2, 6 and 3 days at Víznar, Níjar, Alcornocales, Zarra and El Pinós, respectively.

## Proposed limitations text

These scenarios do not provide the protocol's general maximum-change bound. Δ describes the station-adjusted difference in mean error between the high- and low-*f* strata; it does not identify their shared absolute bias or the error on intermediate-*f* days. The uniform shift in B does not represent the distribution of daily errors, and neither scenario supplies station-, year- or day-specific bounds. Transferability from the two chemistry stations is an assumption. Normalisation relies on observed eligible days and does not correct for missing-data bias. Equivalence of the primary contrast for the evaluated p50/31-day estimator does not validate absolute bias or the official p40/30-day procedure; the secondary p40/31-day endpoints used in B are scenarios and do not inherit the primary decision.

## Provenance and review notes

- Frozen scenario results: `results/c4/escenarios_enmienda_fila69/scenarios.json`, SHA-256 `f86b39d0c53440b1aa16067d0126ecd5265384560e23c6dba1ccb48dfe99833d`.
- Frozen provenance: `results/c4/escenarios_enmienda_fila69/provenance.json`, SHA-256 `9ba5668bcad1af87534f9639a84ca35dac5bcf94f1f28f352f5cdc9b2cf40028`; identity check: `identity.csv`, SHA-256 `9ae99205118f7c20c90106bbedcce4793c4189ed45ea31c178379985227d8f09`. These files match commit `b3d0a97`; the listed input hashes were checked.
- Operational rule: `notas/aclaracion_C4_v0.6.md`, with the B period amendment in DECISIONES row 69. Its statement that execution is pending predates the frozen scenario results.
- The frozen scenario summaries do not quantify distances of adjusted daily concentrations from the threshold; the draft therefore makes no claim about their distribution.
- The identity gate was passed at all five stations, but passing it does not validate every published load or remove the coverage limitations. The table is a review aid; its eventual placement and numbering remain open.
