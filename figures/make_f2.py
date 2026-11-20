"""Render the conceptual method scheme from the verified plan and frozen source."""

import argparse
import hashlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
INPUTS = {
    "figures/F2_plan_v1.2_excerpt.md": "8e8c696197113fe198aa87230d26721506a61fda14d9e686777f9c26c64e2301",
    "analysis_real.py": "e995dd3f97045e77acad080c181030023dbf9a9ec53c1504182ea1b4e2d7f4c2",
    "modeled_loader.py": "60f127fb8ffb2784d40eda0c9662e544438c3738241c085a222814978cfd3366",
    "modeled_tables.py": "2f022439a9f0358397e3ea74bee4fe0fbb5460870eced09897fac48696f55134",
    "analysis_modeled.py": "7a3e0e3928c2709454f3168899949f959cf9765f3408c024215957d845e900c7",
}
INK = "#162d3c"
SECONDARY = "#456171"
HISTORICAL = "#d9e1e6"
EVALUATED = "#c5e4e1"
DAY = "#e8ad6a"

CAPTION = (
    "**Figure F2. Window definitions and daily error for the evaluated net dust load estimator.**\n\n"
    "The p40 procedure described for the Iberian Peninsula uses the 40th percentile and a "
    "30-day window from day t − 14 to day t + 15, with the evaluated day t in position 15 "
    "(European Commission, SEC(2011) 208 final, and the 2013 procedure). "
    "The evaluated estimator uses the 50th percentile in a centred 31-day window from t − 15 to t + 15. "
    "Each rectangle represents a calendar day. The highlighted rectangle marks t.\n\n"
    "On a classified dust day t, the estimated net dust load is PM10 on t minus the median of at least "
    "10 usable non-dust PM10 values in the window. The observed-data calculation uses the SIN NAF "
    "values in the official record. The CAMS calculation uses the model PM10 values on unmarked days. "
    "CAMS PM10 and dust are bilinearly interpolated to station coordinates, and each model–station dust "
    "threshold is calibrated to the station’s official dust-day frequency. "
    "The fraction f is the number of marked dust days divided by the number of valid days in the same "
    "window and requires at least 20 valid days. The error e is estimated net dust load minus the "
    "same-day reference, chemical mineral matter in Stage 2 or the corresponding CAMS model’s dust in Stage 3.\n"
)


def window(ax, y, first_day, color):
    for offset in range(first_day, 16):
        x = 39 + (offset + 15) * 1.82
        ax.add_patch(Rectangle((x, y), 1.61, 3.45, facecolor=DAY if offset == 0 else color,
                               edgecolor="white", linewidth=0.35))
    for offset, label in ((first_day, f"t − {abs(first_day)}"), (0, "t"), (15, "t + 15")):
        x = 39.805 + (offset + 15) * 1.82
        ax.text(x, y - 1.25, label, ha="center", va="top", fontsize=9,
                color=INK, weight="bold" if offset == 0 else "normal")


def panel(ax, x, y, w, h, title, body):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#eef5f6", edgecolor="#cedde2",
                           linewidth=0.75))
    ax.text(x + 2, y + h - 3.35, title, va="top", fontsize=12, color=INK, weight="bold")
    ax.text(x + 2, y + h - 8.5, body, va="top", fontsize=10.5, color=INK, linespacing=1.55)


def draw():
    fig = plt.figure(figsize=(10.9, 6.4), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 100), ylim=(0, 100))
    ax.set_axis_off()
    ax.text(4, 93.5, "Net dust load estimation", fontsize=20, weight="bold", color=INK)
    ax.text(4, 85.5, "Iberian Peninsula p40 procedure", fontsize=12.4, weight="bold", color=INK)
    ax.text(4, 81.5, "30 days · evaluated day in position 15\nSEC(2011) 208 and 2013 procedure",
            fontsize=9.6, color=SECONDARY, va="top", linespacing=1.4)
    window(ax, 81.1, -14, HISTORICAL)
    ax.plot([4, 95.3], [72.1, 72.1], color="#d6e1e5", lw=0.8)
    ax.text(4, 65.5, "Evaluated p50 estimator", fontsize=12.4, weight="bold", color=INK)
    ax.text(4, 61.5, "31 days · centred on the evaluated day", fontsize=9.6, color=SECONDARY)
    window(ax, 61.1, -15, EVALUATED)

    panel(ax, 4, 32.9, 44.8, 19.6, "Background and estimated load",
          "Median of ≥10 usable non-dust PM10 values\n"
          "Estimated load = PM10 on t − background\n"
          "Calculate the load on marked dust days.")
    panel(ax, 51, 32.9, 44.3, 19.6, "Dust-day fraction",
          "f = marked dust days / valid days\n"
          "Count within the same 31-day window.\n"
          "Require ≥20 valid days.")
    panel(ax, 4, 8.6, 44.8, 20.4, "Reference on day t",
          "Stage 2 · Chemical mineral matter\n"
          "Stage 3 · Dust from the same CAMS model")
    panel(ax, 51, 8.6, 44.3, 20.4, "Signed daily error",
          "e = estimated load − reference\n"
          "Dust days with available f and reference")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "results/figures")
    args = parser.parse_args()
    for name, expected in INPUTS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")

    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig = draw()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out_dir / "F2_scheme.pdf", metadata={"CreationDate": None})
    fig.savefig(args.out_dir / "F2_scheme.png", dpi=300)
    plt.close(fig)
    (args.out_dir / "F2_scheme_caption.md").write_text(CAPTION, encoding="utf-8")


if __name__ == "__main__":
    main()
