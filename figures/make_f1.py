"""Render the station map from T1 and an installed, offline Natural Earth asset."""

import argparse
import csv
import hashlib
import io
import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors, patheffects, ticker
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "results/tables/T1_stations.csv"
BASEMAP = (
    Path.home() / ".codex/plugins/cache/openai-curated-remote/data-analytics/1.2.0"
    / "output_formats/html/src/content/dashboard/regional-world-map.js"
)
TABLE_SHA256 = "6f27b7174407b90ac2d3830186ad4417f1f54a1a070e193d2c47707b1e69c2f6"
MAP_SHA256 = "d5fd8be03342924d4b19c71b173815c084e032686a8f3b0df706bea3a08a5f54"
LABEL_OFFSETS = {
    "Víznar": (-9, 9),
    "Alcornocales": (9, -12),
    "Níjar": (9, -9),
    "Zarra": (-8, 10),
    "El Pinós": (10, -9),
    "Montseny": (-9, -12),
    "Montsec": (-9, 9),
}
CAPTION = (
    "**Figure F1. Spanish monitoring stations and official dust-day frequency.**\n\n"
    "The seven stations are plotted at the Legend coordinates reported in Table T1. Circle colour shows "
    "the percentage of valid days classified as dust days in the official Spanish record for 2001–2016. "
    "Cyprus is not shown because its external validation is pending. "
    "The planned Cyprus dust-day classification uses calibrated "
    "MERRA-2 and is unofficial. The Spanish colour scale applies only to the official Spanish record "
    "and does not imply comparability with the planned Cyprus classification.\n"
)


def read_verified(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return data.decode("utf-8")


def coast_polygons(source):
    # The installed asset contains static planar paths. Its unlabelled SVG
    # frame is approximately registered to the Iberian coastline (Finisterre,
    # Cape St Vincent, and the Strait of Gibraltar). Station coordinates are
    # read directly from T1 and placed on the longitude/latitude axes.
    path, = re.findall(r'export const regionalWorldMapPath = "([MLZ0-9.,]+)";', source)
    polygons = []
    for ring in re.findall(r"M([^Z]+)Z", path):
        vertices = [tuple(map(float, point.split(","))) for point in ring.split("L")]
        polygons.append([(x * 360 / 560 - 180, (128 - y) / 1.5) for x, y in vertices])
    return polygons


def degrees(value, axis):
    return f"{abs(value):g}°{axis}" if value else "0°"


def check_land(stations, land):
    polygons = land.get_paths()
    outside = []
    for row in stations:
        point = (float(row["longitude_deg"]), float(row["latitude_deg"]))
        name = row["station"]
        on_land = any(polygon.contains_point(point) for polygon in polygons)
        print(f"{name}: {'on land' if on_land else 'outside land polygons'}")
        if not on_land:
            outside.append(name)
    if outside:
        raise ValueError(f"Stations outside land polygons: {', '.join(outside)}")


def draw(stations, polygons):
    land = PolyCollection(polygons, facecolors="#f6f3e9", edgecolors="#a0aeb1",
                          linewidths=0.7, zorder=1)
    check_land(stations, land)
    fig, ax = plt.subplots(figsize=(8.25, 5.95))
    fig.subplots_adjust(left=0.115, right=0.96, top=0.94, bottom=0.23)
    ax.set_facecolor("#eaf2f5")
    ax.add_collection(land)
    ax.set(xlim=(-10.2, 4.55), ylim=(35, 44.3))
    ax.set_aspect(1 / math.cos(math.radians(39.5)))
    ax.set_xticks([-10, -8, -6, -4, -2, 0, 2, 4])
    ax.set_yticks([36, 38, 40, 42, 44])
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(
        lambda longitude, _: degrees(longitude, "W" if longitude < 0 else "E")
    ))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda latitude, _: degrees(latitude, "N")))
    ax.tick_params(labelsize=9, colors="#42606e", length=3)
    ax.grid(color="#617c86", alpha=0.22, linestyle=":", linewidth=0.65)
    for spine in ax.spines.values():
        spine.set_color("#a0aeb1")

    points = ax.scatter(
        [float(row["longitude_deg"]) for row in stations],
        [float(row["latitude_deg"]) for row in stations],
        c=[float(row["dust_percent_of_valid"]) for row in stations],
        s=77, cmap="viridis", norm=colors.Normalize(15, 33), linewidths=0.9,
        edgecolors="#223d4b", zorder=3,
    )
    for row in stations:
        name = row["station"]
        dx, dy = LABEL_OFFSETS[name]
        ax.annotate(
            name, (float(row["longitude_deg"]), float(row["latitude_deg"])),
            xytext=(dx, dy), textcoords="offset points", ha="left" if dx > 0 else "right",
            va="center", color="#162d3c", fontsize=9.2, weight="bold", zorder=4,
            path_effects=[patheffects.withStroke(linewidth=2.2, foreground="white")],
        )

    scale_ax = fig.add_axes((0.277, 0.125, 0.5, 0.023))
    scale = fig.colorbar(points, cax=scale_ax, orientation="horizontal", ticks=[15, 20, 25, 30, 33])
    scale.ax.tick_params(labelsize=9, length=2, colors="#42606e")
    scale.outline.set_edgecolor("#a0aeb1")
    scale.set_label("Official dust days (% of valid days, 2001–2016)", fontsize=10.5, color="#162d3c")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--basemap", type=Path, default=BASEMAP)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "results/figures")
    args = parser.parse_args()
    table = list(csv.DictReader(io.StringIO(read_verified(TABLE, TABLE_SHA256))))
    stations = [row for row in table if row["country"] == "Spain"]
    if len(stations) != 7 or {row["station"] for row in stations} != set(LABEL_OFFSETS):
        raise ValueError("Expected exactly the seven Spanish stations in Table T1")
    polygons = coast_polygons(read_verified(args.basemap, MAP_SHA256))

    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig = draw(stations, polygons)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out_dir / "F1_map.pdf", metadata={"CreationDate": None})
    fig.savefig(args.out_dir / "F1_map.png", dpi=300)
    plt.close(fig)
    (args.out_dir / "F1_map_caption.md").write_text(CAPTION, encoding="utf-8")


if __name__ == "__main__":
    main()
