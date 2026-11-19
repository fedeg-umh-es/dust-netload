"""F4: forest plot of the closed list of 11 contrasts (manuscript plan v1.2, section 3a).
Read-only: copies delta, CI90, CI95 and decision from the frozen JSONs. Nothing is recomputed."""
import hashlib, json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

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
rows = [("Chemistry (Montseny, Montsec)", "Primary", s2["primary"]),
        ("Chemistry (Montseny, Montsec)", "April–September", s2["warm_season"]),
        ("Chemistry (Montseny, Montsec)", "Month-adjusted", s2["month_adjusted"])]
rows += [("CAMS, 7 stations", NAMES[m], s3["models"][m]["primary"]) for m in NAMES]
rows += [("CAMS, 27 stations (sensitivity)", NAMES[m], s3["sensitivity_27"]["models"][m]["primary"]) for m in NAMES]

fig, ax = plt.subplots(figsize=(7.2, 5.6))
y, ticks, labels, prev = 0, [], [], None
for grp, lab, r in rows:
    if grp != prev:
        y -= 0.6 if prev else 0
        ax.text(-12.4, y, grp, fontweight="bold", va="center", fontsize=9)
        y -= 1; prev = grp
    ax.plot(r["ci95"], [y, y], color="0.25", lw=1)
    ax.plot(r["ci90"], [y, y], color="0.1", lw=3.2, solid_capstyle="butt")
    ax.plot(r["delta"], y, "o", ms=5, mfc="white", mec="black", zorder=3)
    delta_label = f"{r['delta']:+.2f}".replace("-", "−")
    ax.text(9.3, y, f"{delta_label}  {CAT[r['decision']]}", va="center", fontsize=8)
    ticks.append(y); labels.append(f"{lab} (n {r['n']['high']}/{r['n']['low']})"); y -= 1
ax.axvspan(-5, 5, color="0.92", zorder=0); ax.axvline(0, color="0.5", lw=0.8)
ax.set_yticks(ticks); ax.set_yticklabels(labels, fontsize=8)
ax.set_xlim(-12.5, 9); ax.set_ylim(y + 0.3, 0.7)
ax.set_xlabel("Δ, adjusted mean error difference (µg m$^{-3}$ per dust day)")
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.text(0.01, 0.01, "n is shown as high/low (f ≥ 0.4 / f ≤ 0.2). Thick bar: 90% CI; thin bar: 95% CI.\n"
         "Shaded band: pre-specified margin ±5 µg m$^{-3}$ per dust day.", fontsize=7)
fig.tight_layout(rect=(0, 0.06, 0.88, 1))
out = ROOT / "results/figures"
for ext in ("pdf", "png"):
    fig.savefig(out / f"F4_forest.{ext}", dpi=300, bbox_inches="tight")
