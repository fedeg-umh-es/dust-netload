"""T3 (stage 2, chemistry) and T4 (stage 3, CAMS): literal copy of the frozen contrasts.
Read-only; checks input hashes; nothing is recomputed. Writes CSV (full precision) and Markdown (2 decimals)."""
import csv, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = {"results/stage2/results.json": "128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2",
       "results/stage3/results.json": "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf"}
for p, h in SRC.items():
    if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h:
        sys.exit(f"hash mismatch: {p}")
s2 = json.loads((ROOT / "results/stage2/results.json").read_text())
s3 = json.loads((ROOT / "results/stage3/results.json").read_text())
CAT = {"equivalencia": "equivalence", "efecto_pequeno": "small effect",
       "efecto_relevante": "relevant effect", "no_concluyente": "inconclusive"}
NAMES = {"emep": "EMEP", "chimere": "CHIMERE", "silam": "SILAM", "lotos": "LOTOS-EUROS"}
LAB = {"primary": "Primary (p50, 31 d)", "warm_season": "April–September", "month_adjusted": "Month-adjusted",
       "montseny_only": "Montseny only", "q40": "p40", "q30": "p30", "window7": "7-day window",
       "alt_reference": "Alternative chemical reference", "excl_dust_gt_pm10": "Excluding modelled dust > PM10"}

def row(group, key, r, role):
    return {"group": group, "contrast": LAB[key], "role": role, "json_key": key,
            "n_high": r["n"]["high"], "n_low": r["n"]["low"], "delta": r["delta"],
            "ci90_lo": r["ci90"][0], "ci90_hi": r["ci90"][1], "ci95_lo": r["ci95"][0], "ci95_hi": r["ci95"][1],
            "valid_boot": r["valid_boot"], "decision": CAT[r["decision"]]}

t3 = [row("Chemistry", k, s2[k], "decisive") for k in ("primary", "warm_season")]
t3.append(row("Chemistry", "month_adjusted", s2["month_adjusted"], "secondary"))
t3 += [row("Chemistry", k, s2["secondary"][k], "secondary")
       for k in ("montseny_only", "q40", "q30", "window7", "alt_reference")]
t4 = []
for m, nm in NAMES.items():
    for k in ("primary", "warm_season", "month_adjusted", "excl_dust_gt_pm10", "q40", "q30", "window7"):
        t4.append(row(f"CAMS 7 stations — {nm}", k, s3["models"][m][k], "primary" if k == "primary" else "sensitivity"))
for m, nm in NAMES.items():
    for k in ("primary", "warm_season"):
        t4.append(row(f"CAMS 27 stations — {nm}", k, s3["sensitivity_27"]["models"][m][k], "sensitivity"))

out = ROOT / "results/tables"; out.mkdir(parents=True, exist_ok=True)
def write(name, rows, notes):
    with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    L = ["| Group | Contrast | n high / low | Δ | 90% CI | 95% CI | Category |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['group']} | {r['contrast']} | {r['n_high']} / {r['n_low']} | {r['delta']:.2f} | "
                 f"{r['ci90_lo']:.2f}; {r['ci90_hi']:.2f} | {r['ci95_lo']:.2f}; {r['ci95_hi']:.2f} | {r['decision']} |")
    (out / f"{name}.md").write_text("\n".join(L + [""] + notes) + "\n", encoding="utf-8")

write("T3_chemistry", t3, [
    f"Δ in µg m⁻³ per dust day. Slope of e on f (secondary): {s2['secondary']['slope_e_vs_f']:.2f}. "
    f"Primary and April–September agree: {s2['primary_and_warm_agree']}; f-dependence claim allowed: {s2['claim_f_dependence_allowed']}.",
    "Month-adjusted: 9999 valid bootstrap replicates (10 000 elsewhere)."])
rob = s3["robustness"]["robust_3_of_4"]
write("T4_cams", t4, [
    f"Δ in µg m⁻³ per dust day. Robustness criterion (same category in ≥3 of 4 models): {rob}.",
    "27-station analysis is a pre-specified sensitivity; its rows are not interchangeable with the 7-station rows."])
