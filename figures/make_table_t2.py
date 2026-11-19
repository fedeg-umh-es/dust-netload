"""T2: sample and episode structure of the stage-2 chemistry contrast.

Read-only counts on the frozen results/stage2/samples.csv (SHA-256 checked, same hash as F3). Sample counts
for the high and low strata are checked against the stored n of the stage-2 JSON primary contrast. Nothing
is recomputed: no error, window, stratum or contrast is derived. A sample enters the contrast when its
stratum is high or low and the stored e_q50_w31 is finite. Writes CSV and Markdown.
"""
import csv
import hashlib
import json
from collections import defaultdict
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/stage2/samples.csv"
EXPECTED_SHA256 = "d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c"
RESULTS = ROOT / "results/stage2/results.json"
OUT = ROOT / "results/tables"
NAME = "T2_stage2_sample_structure"
STATIONS = {"MSY": "Montseny", "MSC": "Montsec"}
STRATA = {"high": "High", "low": "Low", "mid": "Intermediate"}


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Frozen samples.csv SHA-256 mismatch")
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        samples = list(csv.DictReader(stream))
    stored_n = json.loads(RESULTS.read_text())["primary"]["n"]

    groups = defaultdict(list)
    for row in samples:
        groups[(row["station"], row["stratum"])].append(row)
        groups[("ALL", row["stratum"])].append(row)

    def finite(row):
        return row["e_q50_w31"] != "" and isfinite(float(row["e_q50_w31"]))

    rows = []
    for station in ("MSY", "MSC", "ALL"):
        for stratum in STRATA:
            g = groups[(station, stratum)]
            ok = [r for r in g if finite(r)]
            ep_all = {(r["station"], r["episode"]) for r in g}
            ep_ok = {(r["station"], r["episode"]) for r in ok}
            rows.append({
                "station": "Both" if station == "ALL" else STATIONS[station], "stratum": stratum,
                "samples": len(g), "samples_with_finite_error": len(ok),
                "episodes": len(ep_all), "episodes_with_finite_error": len(ep_ok),
                "in_contrast": stratum != "mid"})
    for stratum in ("high", "low"):
        got = next(r for r in rows if r["station"] == "Both" and r["stratum"] == stratum)
        if got["samples_with_finite_error"] != stored_n[stratum]:
            raise ValueError(f"{stratum}: {got['samples_with_finite_error']} != stored n {stored_n[stratum]}")

    lines = [
        "**Table T2. Sample and episode structure of the chemistry contrast (stage 2).**",
        "",
        "| Station | f stratum | Samples | Samples with finite error | Episodes | Episodes with finite-error samples | Stratum in contrast |",
        "|---|---|---:|---:|---:|---:|:---:|",
    ]
    for r in rows:
        lines.append("| " + " | ".join([
            r["station"], STRATA[r["stratum"]], str(r["samples"]), str(r["samples_with_finite_error"]),
            str(r["episodes"]), str(r["episodes_with_finite_error"]),
            "Yes" if r["in_contrast"] else "No"]) + " |")
    lines.extend([
        "",
        "Counts of dust-day samples from the frozen stage-2 sample table, by station and f stratum (high f ≥ 0.4, "
        "low f ≤ 0.2). A sample enters the contrast when it belongs to the high or low stratum and has a finite "
        "error for the p50 estimator with a centred 31-day window; the intermediate stratum is listed for completeness. "
        "Episodes are counted within station, and an episode may contain samples of more than one stratum, so episode "
        "counts do not add up across strata. The pooled sample counts for the high and low strata equal the n of the "
        "primary contrast (33 and 38). Four Montsec high-f samples lack a finite error because the 31-day window "
        "does not contain the 10 valid non-dust values required to estimate the background; as a result, 8 of the "
        "11 Montsec high-f episodes contribute at least one sample to the contrast.",
    ])
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{NAME}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (OUT / f"{NAME}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
