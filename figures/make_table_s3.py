"""S3: dust > PM10 exclusion (excl_dust_gt_pm10). Read-only presentation of frozen artifacts.

n(primary) and n(excl_dust_gt_pm10) are copied from the frozen stage-3 JSON. Flagged-day counts are
plain counts on the frozen day tables (hash-checked against their provenance file); no error, window,
stratum or contrast is recomputed. The stratum is read as stored in the tables; "error available" means
the stored p50 / 31-day net load and the modelled dust are both present.
Run with the project .venv (needs pandas/pyarrow). Writes CSV and Markdown.
CSV percentages are the exact ratio 100 * flagged_in_primary_excluded / n_primary to 10 decimals;
numerator and denominator are the integer columns flagged_in_primary_excluded and n_primary.
"""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage3/results.json"
EXPECTED_SHA256 = "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"
DAYS = ROOT / "data/derived/cams_points"
OUT = ROOT / "results/tables"
NAME = "S3_dust_exceeds_pm10"
MODELS = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
STRATA = ("high", "low")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen stage 3 JSON SHA-256 mismatch")
    frozen = json.loads(source)
    models = frozen["models"]
    prov_file = DAYS / "day_tables_provenance.json"
    if sha(prov_file) != frozen["provenance"]["day_tables_provenance_sha256"]:
        raise ValueError("Day-tables provenance file does not match the hash stored in the frozen JSON")
    prov = json.loads(prov_file.read_text())["outputs"]

    rows = []
    for model, label in MODELS.items():
        table = DAYS / f"day_table_{model}.parquet"
        if sha(table) != prov[table.name]:
            raise ValueError(f"Day table hash mismatch: {table.name}")
        d = pd.read_parquet(table, columns=["dust", "dust_gt_pm10", "stratum", "D", "net_q50_w31"])
        flagged = d[d["dust"] & d["dust_gt_pm10"]]
        has_error = flagged["net_q50_w31"].notna() & flagged["D"].notna()
        for stratum in STRATA:
            n_primary = models[model]["primary"]["n"][stratum]
            n_after = models[model]["excl_dust_gt_pm10"]["n"][stratum]
            in_stratum = flagged["stratum"] == stratum
            total = int(in_stratum.sum())
            in_contrast = int((in_stratum & has_error).sum())
            if in_contrast != n_primary - n_after:
                raise ValueError(f"{model}/{stratum}: flagged with error {in_contrast} != "
                                 f"n(primary) - n(excl) {n_primary - n_after}")
            pct = Decimal(100 * in_contrast) / Decimal(n_primary)
            rows.append({
                "model": label, "stratum": stratum, "n_primary": n_primary,
                "flagged_dust_days_total": total, "flagged_in_primary_excluded": in_contrast,
                "n_after_exclusion": n_after,
                "percent_of_n_primary_excluded": f"{pct:.10f}",
                "marked_days_total": int(d["dust"].sum()),
                "json_path_primary": f"models.{model}.primary.n.{stratum}",
                "json_path_excl": f"models.{model}.excl_dust_gt_pm10.n.{stratum}"})

    lines = [
        "**Table S3. Days flagged because modelled dust exceeds modelled PM10 at seven CAMS stations.**",
        "",
        "| Model | f stratum | n(primary) | Flagged dust days, total | Flagged days in primary contrast | n after exclusion | % of n(primary) excluded |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append("| " + " | ".join([
            r["model"], r["stratum"].capitalize(), str(r["n_primary"]),
            str(r["flagged_dust_days_total"]), str(r["flagged_in_primary_excluded"]),
            str(r["n_after_exclusion"]), f"{Decimal(r['percent_of_n_primary_excluded']):.1f}"]) + " |")
    lines.extend([
        "",
        "Days are flagged when modelled dust > modelled PM10 + 0.01 µg m⁻³. Counts are pooled across seven "
        "stations and restricted to classified dust days in the indicated stratum: high f ≥ 0.4 or low f ≤ 0.2. "
        "The total flagged count includes days without an available error; only flagged days with an available "
        "error enter the primary contrast and are excluded from it. Percentages use n(primary) for the same "
        "model and stratum as the denominator. The exclusion is applied after calculating the error; windows "
        "and strata are not rebuilt. The estimator uses p50 and a centred 31-day window. See Table T4 for the "
        "corresponding stored contrast estimates and intervals.",
    ])

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{NAME}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
