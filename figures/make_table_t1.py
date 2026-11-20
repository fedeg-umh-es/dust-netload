"""T1: descriptive station counts from the verified Querol workbook."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import analysis_real as ar
import modeled_loader as ml
from modeled_tables import REAL

LABELS = {"Viznar": "Víznar", "Nijar": "Níjar", "El Pinos": "El Pinós"}
BOOK_SHA256 = "45ec917871e1ba046cce141c123d1d325c2474a154ac8afbcc0a0bdf22fe74eb"
AUDIT = ROOT / "audits/2026-11-20_montseny_coordinate/coordinate_primary_results.json"
# Rounded percentages recorded in DECISIONES row 44.
CHECK = {"Viznar": 31.8, "Nijar": 29.7, "Alcornocales": 32.3, "Zarra": 22.7,
         "El Pinos": 22.0, "Montseny": 16.2, "Montsec": 15.4}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "results/tables")
    args = parser.parse_args()

    book = ml.LEGEND_XLSX
    for path, expected in {
        book: BOOK_SHA256,
        AUDIT: "688b385be0e623ebdbe5b7b7ce94f8f3b864a4243f8f538d80a5a0fc86026738",
        ROOT / "analysis_real.py": "e995dd3f97045e77acad080c181030023dbf9a9ec53c1504182ea1b4e2d7f4c2",
        ROOT / "modeled_loader.py": "60f127fb8ffb2784d40eda0c9662e544438c3738241c085a222814978cfd3366",
        ROOT / "modeled_tables.py": "2f022439a9f0358397e3ea74bee4fe0fbb5460870eced09897fac48696f55134",
    }.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {path}")
    comparison = json.loads(AUDIT.read_text(encoding="utf-8"))
    if not comparison["gate_passed"] or any(
        row["A_congelado"]["decision"] != row["B"]["decision"]
        for row in comparison["models"].values()
    ):
        raise ValueError("Montseny audit does not support the coordinate footnote")
    max_change = max(abs(row["delta_B_minus_A"]) for row in comparison["models"].values())
    coords = ml.read_stations()
    regions = {sheet: ar._read_region(book, sheet) for sheet in sorted({s for s, _ in REAL.values()})}
    rows = []
    for station, (sheet, key) in REAL.items():
        region = regions[sheet]
        calendar = pd.date_range(region.index.min(), region.index.max(), freq="D")
        valid = ar._col(region, ("España EMEP", "España FR"), key).reindex(calendar).notna()
        dust = valid & ar._col(region, ("SIN NAF",), key).reindex(calendar).isna()
        # Construct only the descriptive f window, on the full source calendar.
        nvalid = valid.rolling(31, center=True, min_periods=1).sum()
        ndust = dust.rolling(31, center=True, min_periods=1).sum()
        high = dust & (nvalid >= 20) & (5 * ndust >= 2 * nvalid)
        period = (calendar.year >= 2001) & (calendar.year <= 2016)
        n, d, h = (int(x[period].sum()) for x in (valid, dust, high))
        pct = 100 * d / n
        if round(pct, 1) != CHECK[station]:
            raise ValueError(f"Official dust frequency differs from row 44: {station}")
        lat, lon = coords[station]
        rows.append([LABELS.get(station, station), "Spain", "2001–2016", "Official Spanish classification",
                     lat, lon, n, d, pct, h])
    rows.append(["Agia Marina Xyliatou (CY0002R)", "Cyprus", "PM10 2007–2024 / Al 2009–2024",
                 "MERRA-2 calibration pending", None, None, None, None, None, None])
    args.out_dir.mkdir(parents=True, exist_ok=True)
    out = args.out_dir / "T1_stations"
    with out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("station country period dust_classification latitude_deg longitude_deg valid_days dust_days dust_percent_of_valid high_f_dust_days".split())
        writer.writerows(rows)
    lines = ["**Table T1. Station coverage and dust-day frequency.**", "",
             "| Station | Country | Period | Dust-day classification | Latitude (°N) | Longitude (°E) | Valid days | Dust days | Dust days (% of valid) | Dust days with f ≥ 0.4 |",
             "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        cells = ["—" if x is None else f"{x:.4f}" if i in (4, 5) else f"{x:.1f}" if i == 8 else str(x)
                 for i, x in enumerate(row)]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "",
        "Spanish coordinates are those from the Legend sheet of the Querol workbook used for CAMS extraction. "
        "For Montseny, Legend gives 02º35'00''E (2.5833 °E) and EBAS (ES1778R) gives 2.35 °E. "
        "Using the EBAS coordinate leaves all four Stage 3 primary contrast categories unchanged "
        f"(maximum absolute change in Δ, {max_change:.2f} µg m⁻³).",
        "",
        "A valid day has a PM10 observation. A valid day with a blank SIN NAF entry is classified as a dust day. "
        "The percentage uses all valid days in 2001–2016. The final column counts dust days with f ≥ 0.4 "
        "in the official 2001–2016 record and excludes the separate Stage 2 chemistry sample counts. "
        "Here, f is the dust-day fraction among valid days in a centred 31-day window with at least 20 valid days.",
        "",
        "The counts are descriptive tallies derived directly from the regional daily records of "
        f"the Querol workbook (SHA-256 `{BOOK_SHA256}`). No independent Stage 0 table was used.",
        "",
        "Cyprus is a prospective external validation site. The periods shown refer to the EBAS measurement series. "
        "Reporting dust-day counts requires a MERRA-2 threshold calibrated in Spain and a mean station-level Cohen’s κ of at least 0.6. "
        "Dashes denote unreported values. The Spanish official classification and the proposed Cyprus classification have different sources.",
    ])
    out.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
