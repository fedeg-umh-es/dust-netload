"""S1: present frozen stage-3 fixed-threshold sensitivity results."""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage3/results.json"
EXPECTED_SHA256 = "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"
OUT = ROOT / "results/tables"
NAME = "S1_fixed_thresholds"
MODELS = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
CATEGORIES = {"equivalencia": "equivalence", "efecto_pequeno": "small effect",
              "efecto_relevante": "relevant effect", "no_concluyente": "inconclusive"}


def rounded(value, *, signed=False):
    number = Decimal(value)
    text = f"{number:+.2f}" if signed and number > 0 else f"{number:.2f}"
    return text.replace("-", "−")


def main():
    source = SOURCE.read_bytes()
    if hashlib.sha256(source).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen stage 3 JSON SHA-256 mismatch")
    fixed = json.loads(source, parse_float=str)["sensitivities"]["fixed_thresholds"]
    rows = []
    lines = [
        "**Table S1. CAMS sensitivity to fixed dust-day thresholds at seven stations.**", "",
        "| Threshold (µg m⁻³) | Model | n (high/low) | Δ | 90% CI | 95% CI | Valid replicates | Category |",
        "|---:|---|---:|---:|---|---|---:|---|",
    ]
    for threshold in ("2.0", "3.0", "5.0"):
        for model, label in MODELS.items():
            r = fixed[threshold][model]
            row = {
                "threshold_ug_m3": threshold,
                "model": label,
                "json_path": f"sensitivities.fixed_thresholds.{threshold}.{model}",
                "n_high": r["n"]["high"], "n_low": r["n"]["low"],
                "delta": r["delta"], "ci90_lo": r["ci90"][0], "ci90_hi": r["ci90"][1],
                "ci95_lo": r["ci95"][0], "ci95_hi": r["ci95"][1],
                "valid_boot": r["valid_boot"], "decision": r["decision"],
            }
            rows.append(row)
            ci90, ci95 = ("[" + ", ".join(map(rounded, r[key])) + "]" for key in ("ci90", "ci95"))
            lines.append(f"| {threshold} | {label} | {row['n_high']}/{row['n_low']} | "
                         f"{rounded(row['delta'], signed=True)} | {ci90} | {ci95} | {r['valid_boot']} | "
                         f"{CATEGORIES[r['decision']]} |")
    lines.extend(["", "A day is classified as a dust day when the modelled dust concentration "
                  "strictly exceeds the stated threshold. Δ is the station-adjusted difference "
                  "in mean error between the high (f ≥ 0.4) and low (f ≤ 0.2) strata. Estimates "
                  "and confidence intervals are in µg m⁻³ per dust day for the p50 estimator "
                  "with a centred 31-day window. Confidence intervals use the calendar-month "
                  "block bootstrap. The table reports the frozen sensitivity results. "
                  "The primary analysis uses dust-day thresholds calibrated by model and station "
                  "to reproduce the official dust-day frequency; here they are replaced by fixed "
                  "thresholds, so the strata, and therefore n, change between rows. All contrasts "
                  "use the same 84 calendar-month blocks and bootstrap draws as the primary analysis. "
                  "These are prespecified sensitivity analyses of the modelled world; they do not "
                  "determine the protocol decision, which rests on the chemistry data. Categories "
                  "follow protocol v1.0 (see Fig. F4 caption)."])

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{NAME}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
