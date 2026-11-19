"""F5: display the frozen CAMS C1 contrasts without recomputing them."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage3/results.json"
EXPECTED_SHA256 = "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"
OUT = ROOT / "results/figures"
MODELS = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
TERMS = (
    ("t_sel", "Selection", "#21658B", ""),
    ("t_perc", "Percentile", "#C58139", "//"),
    ("t_resid", "Residual dust", "#55835C", ".."),
)
CAPTION = (
    '**Figure F5. C1 decomposition of Δ for the four CAMS models in the primary seven-station analysis.** Δ is the station-adjusted difference in mean error between high (f ≥ 0.4) and low (f ≤ 0.2) dust-day fractions, in µg m⁻³ per dust day. Bars show the signed contributions of the three terms for the p50 estimator with a centred 31-day window. Diamonds show total Δ.\n'
    '\n'
    'In `analysis-modeled-v1.0`, the **selection term** is the modelled non-dust PM10 component (N = PM10 − modelled dust) on the target day minus its mean over days classified as dust-free in the window. The **percentile term** is that mean minus the p50 of N on those same days. The **residual dust term** is the p50 of N minus the p50 of total modelled PM10 on those same days. The three contributions sum algebraically to Δ. The figure shows point estimates without confidence intervals. The terms are not tested individually, and the decomposition does not identify physical mechanisms.\n'
    '\n'
    "In CHIMERE, SILAM and LOTOS-EUROS (none in EMEP), modelled dust exceeds modelled PM10 by more than 0.01 µg m⁻³ on some classified dust days (Table S3). In SILAM, these days account for 14.4% of the high-f observations used in the primary contrast. Excluding them changes SILAM's Δ from −3.92 to −1.18 µg m⁻³ per dust day. Since the selection term uses N, it may partly reflect this inconsistency in the reanalysis. The change in total Δ does not isolate how much of it comes from the selection term.\n"
)


def make_figure(decomposition):
    fig, ax = plt.subplots(figsize=(7.5, 4.8), layout="constrained")
    centres = list(range(len(MODELS)))
    for offset, (term, label, colour, hatch) in zip((-0.24, 0, 0.24), TERMS):
        ax.barh([y + offset for y in centres],
                [decomposition[model]["delta_fe"][term] for model in MODELS],
                height=0.18, label=label, color=colour,
                hatch=hatch, edgecolor="0.25", linewidth=0.45, zorder=2)
    ax.scatter([decomposition[model]["delta_fe"]["e"] for model in MODELS],
               centres, marker="D", s=33, facecolor="white", edgecolor="0.12",
               linewidth=1.1, label="Total Δ", zorder=3)
    ax.set_yticks(centres, MODELS.values())
    ax.invert_yaxis()
    ax.axvline(0, color="0.4", lw=0.8, zorder=1)
    ax.grid(axis="x", color="0.9", lw=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Contribution to Δ (µg m$^{-3}$ per dust day)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=4,
              frameon=False, columnspacing=1.3)
    return fig


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen stage 3 JSON SHA-256 mismatch")
    decomposition = json.loads(source)["sensitivities"]["decomposition"]
    figure = make_figure(decomposition)
    OUT.mkdir(parents=True, exist_ok=True)
    for extension in ("pdf", "png"):
        figure.savefig(OUT / f"F5_c1_decomposition.{extension}", dpi=300)
    plt.close(figure)
    (OUT / "F5_c1_decomposition_caption.md").write_text(CAPTION, encoding="utf-8")


if __name__ == "__main__":
    main()
