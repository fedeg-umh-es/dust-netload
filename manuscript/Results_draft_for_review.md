# 3. Results

## 3.1 Chemistry-based contrast at Montseny and Montsec

The primary chemistry contrast included 33 dust-day samples with a high fraction of dust days (f ≥ 0.4) and 38 with a low fraction (f ≤ 0.2). For the p50 estimator with a centred 31-day window, the station-adjusted difference in mean error between the two strata was Δ = −0.15 µg m⁻³ per dust day (90% CI −2.63 to 2.27, 95% CI −3.11 to 2.74). The 90% interval lay within the prespecified equivalence margin of ±5 µg m⁻³ per dust day (Fig. F4, Table T3). This finding concerns the difference in mean error between strata. A bias common to both strata would cancel in Δ.

Restricting the analysis to April–September gave the same decision (Δ = +1.81, 90% CI −0.36 to 4.09, 30 high-f and 26 low-f samples). With adjustment for month, Δ was +1.71 (90% CI −0.65 to 4.84), with 9,999 valid bootstrap replicates out of 10,000. The bootstrap resampled dust episodes before selecting usable observations. An episode could therefore be drawn without contributing a sample to the contrast (Table T2, Fig. F3).

The largest f among samples entering the primary contrast was 0.613 at Montseny and 0.621 at Montsec. At Montsec, f reached 0.893 in a sample for which the background could not be estimated. This limits the range of f covered by the comparison. With a 7-day window centred on each dust day, only 13 high-f and 31 low-f samples had an available error. That contrast was inconclusive (Δ = +4.35, 90% CI 0.67 to 8.22).

## 3.2 CAMS model contrasts

At seven stations, all four CAMS models gave a negative Δ (Table T4, Fig. F4). EMEP met the equivalence criterion (Δ = −0.80, 90% CI −1.99 to 0.35), and LOTOS-EUROS met the small-effect criterion (−1.11, 90% CI −1.85 to −0.46). The contrasts for CHIMERE (−4.81, 90% CI −6.91 to −2.83) and SILAM (−3.92, 90% CI −7.12 to −0.81) were inconclusive. The protocol required at least three models to agree in sign and reach |Δ| ≥ 5 µg m⁻³ per dust day. All four estimates fell below that magnitude.

At 27 stations, the sensitivity analysis gave Δ = +0.01 for EMEP (equivalence), −3.59 for CHIMERE (inconclusive), −1.23 for SILAM (equivalence) and −0.75 for LOTOS-EUROS (small effect). The chemistry and CAMS analyses use different references, dust-day classifications and samples. The CAMS results also depend on the set of stations, as the two SILAM estimates illustrate.

## 3.3 Sensitivity to dust-day classification and model consistency

We examined days on which modelled dust exceeded modelled PM10 by more than 0.01 µg m⁻³ (Table S3). For SILAM, this exclusion removed 14.4% of the high-f observations and 8.3% of the low-f observations in the primary contrast. Its Δ changed from −3.92 to −1.18 (90% CI −3.30 to 1.44), and its classification changed from inconclusive to equivalence. For CHIMERE the corresponding exclusions were 3.3% and 0.8%, and the contrast remained inconclusive (Δ = −4.11, 90% CI −6.11 to −2.21). LOTOS-EUROS retained a small effect (Δ = −0.79) after exclusions of 3.1% and 1.3%. EMEP had no flagged observations in either stratum and retained its original estimate (Δ = −0.80, equivalence).

CHIMERE met the relevant-effect criterion at each fixed dust-day threshold of 2, 3 and 5 µg m⁻³ (Δ = −5.85, −6.36 and −9.29, respectively). EMEP met the equivalence criterion throughout, with Δ ranging from +0.31 at the lowest threshold to −1.12 at the highest. SILAM showed a small effect at 2 µg m⁻³ and was inconclusive at 3 and 5 µg m⁻³. LOTOS-EUROS showed a small effect at 2 and 3 µg m⁻³ and equivalence at 5 µg m⁻³ (Table S1).

In a separate sensitivity analysis, we unmarked approximately 10% of the dust days for each model and station and marked the same number of previously unmarked days. For SILAM, the point estimate reached Δ ≤ −5 µg m⁻³ per dust day in 30 of 50 runs (Table S2). This count describes the perturbation runs. We did not derive a confidence interval or assign a protocol category from it.

In the algebraic decomposition of the primary CAMS estimates, the selection term accounted for most of Δ in CHIMERE and SILAM (Fig. F5, Table S4). This term uses modelled PM10 minus modelled dust and may therefore reflect the inconsistency examined in Table S3. The exclusion changes the total contrast, so its effect on the selection term alone cannot be inferred. The decomposition describes the contributions to the estimate without establishing a physical mechanism.

## 3.4 Conditional regulatory scenarios (C4)

The primary chemistry contrast met the equivalence criterion, and we applied no correction. We examined two conditional scenarios under the registered amendment to the scope of C4. In scenario A, the hypothetical change in the annual mean contribution associated with the high-f differential stayed within ±0.6 µg m⁻³ at each of the five stations. In scenario B, neither shift changed whether adjusted PM10 exceeded 45 µg m⁻³ on any eligible day.

Scenario B excluded 2004–2006 at Víznar, Níjar and Zarra because the published net load did not agree with the reconstruction from PM10 and PERC 40 for those periods. At Níjar, only 883 days were eligible (18.6% of the target period). Both scenarios assume that the contrast estimated at Montseny and Montsec transfers to the five stations. The results apply to the observed coverage and the shifts examined. They provide no general bound on the discountable load.

## 3.5 Pending analyses and external validation

The Cyprus validation remains pending external data or clarification for the MERRA-2 calibration, the kappa criterion and elemental Ca. The protocol amendment also specified, before any error was computed with it, a secondary short-window analysis motivated by Barnaba et al. (2017). For each dust episode, a single background is estimated as the median PM10 of the three days before the episode starts and the three days after it ends, excluding days that are themselves dust days. If fewer than two of those six days are dust-free, the episode has no background under this method, and the number of such episodes will be reported for each stratum of f. The episode anchoring and the two-day minimum are our operational definition, and whether they reproduce the implementation of Barnaba et al. (2017) has not been verified; the anchoring was settled by personal communication from F. Barnaba (30 November 2026). The analysis was computed locally (`results/short_window/`, commit b854999) at Montseny and Montsec with the same estimand, equivalence margin, test and episode bootstrap as the primary chemistry analysis; it was not applied to CAMS and would include Cyprus only if it passed its validation gate. With a background for 72 of 75 dust-day samples (three episodes lost), the primary variant, which keeps negative net loads, gave Δ = +0.60 µg m⁻³ per dust day (90% CI −1.85 to 3.12; 36 high-f and 36 low-f samples). The “DIAPASON-faithful” sensitivity variant, which excludes days with PM10 below the episode background (3 high-f and 12 low-f samples), gave Δ = −1.69 (90% CI −4.27 to 0.96; 33 and 24 samples). Both fall within the ±5 margin. The exclusion is a selection on the net load itself and is not interpreted as an effect or as a correction. The manuscript Results (§ Secondary short-window sensitivity) and Table S5 give the full counts. It is distinct from the completed 7-day analysis in Section 3.1 (Δ = +4.35 µg m⁻³ per dust day, 90% CI 0.67 to 8.22; inconclusive), which used a window centred separately on each dust day. Neither analysis is included in Fig. F4.

We excluded Elche from the external chemistry validation. Al was below the detection limit, and the quartz filter affected Si. The Ti-based alternative failed the prespecified regional test from Montseny to Montsec. With eight high-f and seven low-f episodes, the 90% interval (−2.903 to 0.657) extended below the lower equivalence limit of −2.5.

---

**Editorial notes for review.** Decide whether to retain the Elche paragraph in Results or move it to Methods and limitations. The separate C4 draft gives the scenario definitions and station-level coverage. Update figure and table numbers when assembling the manuscript.
