"""F3: observed chemistry error versus f, with episode identifiers.

Run with Python and matplotlib installed. Reads the frozen CSV; writes
F3_error_vs_f.{png,pdf,svg,html}, point metadata, caption and provenance.
"""
import csv
import hashlib
import json
import math
import platform
import sys
from collections import defaultdict
from decimal import Decimal
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage2/samples.csv"
EXPECTED = "d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c"
OUT = ROOT / "results/figures"
PREFIX = "F3_error_vs_f"
MARKERS = {"low": ("o", "Low"), "mid": ("s", "Intermediate"), "high": ("^", "High")}
POINT_COLOR = "0.20"


def main():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Frozen samples.csv SHA-256 mismatch")
    with SOURCE.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    points, excluded = [], []
    for number, row in enumerate(rows, start=2):
        error = float(row["e_q50_w31"]) if row["e_q50_w31"] else math.nan
        if math.isfinite(error):
            if not math.isfinite(float(row["f"])):
                raise ValueError(f"Non-finite f on source line {number}")
            points.append({"source_line": number, **row})
        else:
            excluded.append(row)
    if len(points) != 165 or len(excluded) != 4:
        raise ValueError("Unexpected sample counts")
    if not all(r["station"] == "MSC" and r["stratum"] == "high" for r in excluded):
        raise ValueError("Unexpected exclusions")

    plt.rcParams.update({"font.size": 10, "svg.fonttype": "none",
                         "svg.hashsalt": "dust-netload-f3", "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharex=True, sharey=True)
    tooltips = {}
    counts = {}
    max_f = {}
    for ax, station, label in zip(axes, ("MSY", "MSC"), ("Montseny", "Montsec")):
        subset = [r for r in points if r["station"] == station]
        episodes = defaultdict(list)
        for row in subset:
            episodes[row["episode"]].append(row)
        for episode, samples in episodes.items():
            if len(samples) > 1:
                ordered = sorted(samples, key=lambda row: row["date"])
                ax.plot([float(row["f"]) for row in ordered],
                        [float(row["e_q50_w31"]) for row in ordered],
                        color="0.55", alpha=.45, lw=.8, zorder=2,
                        gid=f"episode-link-{episode}")
        for row in subset:
            gid = f"sample-{row['source_line']}"
            marker, _ = MARKERS[row["stratum"]]
            ax.plot(float(row["f"]), float(row["e_q50_w31"]), marker=marker,
                    linestyle="none", ms=5, color=POINT_COLOR, gid=gid, zorder=3)
            tooltips[gid] = (f"{row['episode']} | {row['date']} | "
                             f"f={row['f']} | e={row['e_q50_w31']} µg/m³")
        max_f[station] = max((r["f"] for r in subset), key=Decimal)
        if Decimal(max_f[station]) > Decimal("0.7"):
            raise ValueError(f"Point outside the plotted f range at {station}")
        counts[station] = {s: sum(r["stratum"] == s for r in subset)
                           for s in ("low", "mid", "high")}
        ax.set_title(f"{label} · n = {len(subset)}", loc="left", fontweight="bold")
        ax.axvspan(.2, .4, color="0.95", zorder=0)
        for threshold in (.2, .4):
            ax.axvline(threshold, color="0.5", ls="--", lw=.8, zorder=1)
        ax.axhline(0, color="0.4", lw=.8, zorder=1)
        ax.set_xlim(0, .7)
        ax.set_xticks([0, .1, .2, .3, .4, .5, .6, .7])
        ax.set_xlabel("Dust-day fraction, f (centred 31-day window)")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Error of evaluated estimator,\ne = net load (p50, 31 d) − MM (µg m⁻³)")
    handles = [Line2D([], [], color=POINT_COLOR, marker=marker, linestyle="none", label=label)
               for marker, label in MARKERS.values()]
    handles.append(Line2D([], [], color="0.55", alpha=.45, lw=.8, label="Same episode"))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False)
    fig.tight_layout(rect=(0, .09, 1, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"{PREFIX}.{ext}", dpi=300)
    plt.close(fig)

    # Native SVG titles retain the exact episode, date and values at each point.
    svg_path = OUT / f"{PREFIX}.svg"
    tree = ET.parse(svg_path)
    namespace = "http://www.w3.org/2000/svg"
    ET.register_namespace("", namespace)
    for element in tree.iter():
        if element.get("id") in tooltips:
            title = ET.Element(f"{{{namespace}}}title")
            title.text = tooltips[element.get("id")]
            element.insert(0, title)
    tree.write(svg_path, encoding="utf-8", xml_declaration=True)
    svg = svg_path.read_text().split("?>", 1)[-1]
    (OUT / f"{PREFIX}.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>F3 — Error versus f</title>'
        '<style>body{max-width:1200px;margin:24px auto;font-family:sans-serif}'
        'svg{width:100%;height:auto}</style>'
        '<p>Hover over a point to read its episode, date and values.</p>' + svg,
        encoding="utf-8")
    fields = ["source_line", "station", "date", "episode", "stratum", "f", "e_q50_w31"]
    with (OUT / f"{PREFIX}_points.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(points)
    caption = (
        "F3. Error of the p50 estimator with a centred 31-day window versus the "
        "dust-day fraction f in that window, for Montseny and Montsec. Each point "
        "is a dust-day chemistry sample with finite e = estimated net load minus "
        "mineral matter (MM). The error refers to the evaluated estimator. The official "
        "procedure uses p40 and a 30-day window. Thin grey lines connect samples from "
        "the same episode within each station in date order. Samples from the same "
        "episode are dependent. Marker shapes represent the recorded strata. "
        "Dashed lines mark f = 0.2 and f = 0.4; the shaded region is the intermediate "
        "stratum. The figure contains 165 samples (33 high, 38 low, 94 intermediate). "
        f"The maximum observed f among plotted samples is {float(max_f['MSY']):.3f} "
        f"at Montseny and {float(max_f['MSC']):.3f} at Montsec. "
        "Four high-f Montsec samples are excluded because the 31-day window lacks "
        "the 10 SIN NAF values required to estimate the background. Episode and date "
        "identifiers are available in the companion SVG/HTML and point CSV.\n")
    (OUT / f"{PREFIX}_caption.md").write_text(caption, encoding="utf-8")
    provenance = {"input": str(SOURCE.relative_to(ROOT)), "input_sha256": EXPECTED,
                  "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "python": platform.python_version(), "matplotlib": matplotlib.__version__,
                  "numpy": np.__version__, "environment_path": sys.prefix,
                  "finite_points": len(points), "counts": counts, "max_f": max_f,
                  "threshold_counts": {
                      f: {s: sum(Decimal(r["f"]) == Decimal(f) and r["stratum"] == s
                                 for r in points) for s in MARKERS}
                      for f in ("0.2", "0.4")
                  },
                  "excluded_dates": [r["date"] for r in excluded]}
    (OUT / f"{PREFIX}_provenance.json").write_text(
        json.dumps(provenance, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(provenance, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
