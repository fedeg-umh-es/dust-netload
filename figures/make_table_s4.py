"""S4: copy the frozen C1 summaries to CSV and English Markdown."""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage3/results.json"
EXPECTED_SHA256 = "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"
OUT = ROOT / "results/tables"
NAME = "S4_c1_decomposition"
MODELS = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
TERMS = ("t_sel", "t_perc", "t_resid", "e")
COLUMNS = ("model", "summary", "n", *TERMS, "sum_terms", "max_abs_identity_residual")


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen stage 3 JSON SHA-256 mismatch")

    # Retain the exact JSON number tokens for the CSV.
    decomposition = json.loads(source, parse_float=str)["sensitivities"]["decomposition"]
    rows = []
    for model, label in MODELS.items():
        result = decomposition[model]
        for summary in ("high", "low", "delta_fe"):
            values = result[summary]
            rows.append({
                "model": label, "summary": summary,
                "n": values.get("n", ""),
                **{term: values[term] for term in TERMS},
                "sum_terms": values.get("sum_terms", ""),
                "max_abs_identity_residual": result["max_abs_identity_residual"],
            })

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{NAME}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "**Table S4. C1 decomposition by CAMS model and dust-day fraction stratum (seven stations).**",
        "",
        "| Model | Stratum / contrast | n | Selection | Percentile | Residual dust | Error | Sum of terms |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    summaries = {"high": "High", "low": "Low", "delta_fe": "Station-adjusted Δ"}
    for row in rows:
        values = [f"{Decimal(row[key]):.2f}".replace("-", "−") if row[key] else "—"
                  for key in (*TERMS, "sum_terms")]
        fields = [row["model"], summaries[row["summary"]], str(row["n"] or "—"), *values]
        lines.append("| " + " | ".join(fields) + " |")

    lines.extend([
        "",
        "High and low rows give means over usable dust days with f ≥ 0.4 and f ≤ 0.2, respectively. "
        "The Δ rows give the frozen station-adjusted high-minus-low contrasts shown in Fig. F5. "
        "Values are in µg m⁻³ per dust day, except for n, the number of usable dust days. "
        "The sum of terms is the stored mean of the daily sums. Dashes mark fields absent "
        "from the frozen Δ block. The CSV retains full precision.",
        "",
        "| Model | Maximum absolute daily identity residual (µg m⁻³) |",
        "|---|---:|",
    ])
    for model, label in MODELS.items():
        residual = decomposition[model]["max_abs_identity_residual"]
        lines.append(f"| {label} | {Decimal(residual):.2e} |")

    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
