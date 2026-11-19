"""S2: present stored summaries of the dust-day mark perturbation."""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage3/results.json"
EXPECTED_SHA256 = "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"
OUT = ROOT / "results/tables"
NAME = "S2_dust_day_perturbation"
MODELS = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
DELTA_FIELDS = ("delta_unperturbed", "delta_min", "delta_median", "delta_max")
FIELDS = ("n_rep", "n_finite", *DELTA_FIELDS, "n_ge5_pos", "n_ge5_neg")


def formatted(value):
    if value is None:
        return "—"
    number = Decimal(value)
    return (f"{number:+.2f}" if number > 0 else f"{number:.2f}").replace("-", "−")


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen stage 3 JSON SHA-256 mismatch")
    stored = json.loads(source, parse_float=str)["sensitivities"]["oracle_10pct"]
    rows = [
        {"model": label, "json_path": f"sensitivities.oracle_10pct.{model}",
         **{key: stored[model][key] for key in FIELDS}}
        for model, label in MODELS.items()
    ]

    lines = [
        "**Table S2. CAMS sensitivity to perturbing the dust-day classification at seven stations.**",
        "",
        "| Model | Runs | Finite estimates | Unperturbed Δ | Minimum Δ | Median Δ | Maximum Δ | Δ ≥ +5 | Δ ≤ −5 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        cells = [row["model"], str(row["n_rep"]), str(row["n_finite"]),
                 *(formatted(row[key]) for key in DELTA_FIELDS),
                 str(row["n_ge5_pos"]), str(row["n_ge5_neg"])]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "",
        "In each run, approximately 10% of the originally marked dust days were randomly "
        "unmarked within each model and station, and the same number of originally unmarked "
        "days were marked. This preserves the number of dust days. The analysis was rebuilt "
        "with the perturbed classification. Δ is the station-adjusted difference in mean error "
        "between the high (f ≥ 0.4) and low (f ≤ 0.2) strata for the p50 estimator with a centred "
        "31-day window, in µg m⁻³ per dust day. The last two columns count finite point estimates "
        "at or beyond +5 and −5, respectively. The minimum and maximum describe the perturbation "
        "runs. These summaries do not provide confidence intervals or protocol decision categories.",
    ])

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{NAME}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
