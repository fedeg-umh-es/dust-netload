#!/usr/bin/env python3
"""Pre-submission audit, phase 2 (read-only): numeric traceability of the English manuscript draft.

Reads frozen results and the draft sources; writes only into this folder.
  python3 audits/2026-12-03_preenvio_manuscrito/audit_numbers.py | tee audits/2026-12-03_preenvio_manuscrito/audit_numbers_output.txt
Exit code 1 if any explicit claim differs from its JSON key.

Three layers, from weakest to strongest:
  A. loose match: every number in Results/Conclusions/tables/captions against ALL frozen sources (rounding tolerance).
  B. restricted match: every number against the sources of its own table or section.
  C. explicit claims: key-by-key checks of the numbers quoted in Results (and derived percentages).
Layers A and B show that a number EXISTS in its source, not that it sits in the right table cell.
"""
import json, re, sys, pathlib
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
R = HERE.parents[1]
SRC = R / "manuscript/drafts/2026-11-26/source/en"
LAYOUT = ("longtable", "arraystretch", "fontsize")

# ---------------------------------------------------------------- source pool
pool = []
def flat(x, p):
    if isinstance(x, bool): return
    if isinstance(x, (int, float)):
        if np.isfinite(x): pool.append((float(x), p))
    elif isinstance(x, dict):
        for k, v in x.items(): flat(v, f"{p}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): flat(v, f"{p}[{i}]")
jsons = ["results/stage2/results.json", "results/stage3/results.json", "results/short_window/results.json",
         "results/ti_viability/results.json"] + [str(q.relative_to(R)) for q in sorted((R / "results/c4").rglob("*.json"))]
for f in jsons: flat(json.load(open(R / f)), f)
for q in sorted((R / "results/tables").glob("*.csv")):
    df = pd.read_csv(q)
    for i, row in df.iterrows():
        for c in df.columns:
            v = row[c]
            if isinstance(v, (int, float, np.number)) and np.isfinite(v): pool.append((float(v), f"{q.relative_to(R)}[{i}].{c}"))
S = pd.read_csv(R / "results/stage2/samples.csv")
hl = S[S.stratum.isin(["high", "low"])]
fin = hl[np.isfinite(hl["e_q50_w31"])]
def add(v, p): pool.append((float(v), "samples.csv:" + p))
for st, g in fin.groupby("station"):
    add(g["f"].max(), f"max f in primary-contrast samples {st}"); add(len(g), f"n primary-contrast {st}")
for sr, g in fin.groupby("stratum"): add(len(g), f"n primary-contrast {sr}")
for (st, sr), g in hl.groupby(["station", "stratum"]):
    add(len(g), f"rows {st}/{sr}"); add(g["episode"].nunique(), f"episodes {st}/{sr}")
add(len(hl), "rows high+low"); add(len(S), "rows total")
for st, g in S.groupby("station"):
    add(len(g), f"rows {st}"); add(g["episode"].nunique(), f"episodes {st}"); add(g["f"].max(), f"max f any sample {st}")
    nb = g[~np.isfinite(g["e_q50_w31"])]
    if len(nb): add(nb["f"].max(), f"max f among samples without w31 error {st}")
add(int(np.isfinite(S.e_q50_w31).sum()), "samples with finite e_q50_w31, all strata")

# ---------------------------------------------------------------- text helpers
def strip(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(label|ref|cite[a-z]*|input|nolinkurl|includegraphics|bibliography[a-z]*|url|href)(\[[^\]]*\])?\{[^}]*\}", " ", t)
    return re.sub(r"\\[a-zA-Z]+\*?", " ", t)
num = re.compile(r"(?<![\w.])([+\-−]?)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![\w])")
def tokens(line):
    for m in num.finditer(strip(line)):
        sign, ip, dp = m.groups()
        v = float(ip.replace(",", "") + ("." + dp if dp else ""))
        if sign and sign in "-−": v = -v
        yield m.group(0), v, len(dp) if dp else 0
def match_in(sp, v, d):
    tol = 0.5 * 10 ** (-d) + 1e-9; out = []
    for pv, pp in sp:
        for cand, tag in ((pv, ""), (pv * 100, " (x100)")):
            if abs(cand - v) <= tol or (d >= 2 and abs(abs(cand) - abs(v)) <= tol): out.append(pp + tag); break
    return out

# ---------------------------------------------------------------- A. loose match
targets = [SRC / "sections/03_results.tex", SRC / "sections/05_conclusions.tex"] + sorted((SRC / "tables").glob("*.tex")) + sorted((SRC / "figures").glob("*.tex"))
rows = []
for f in targets:
    for ln, line in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
        if line.lstrip().startswith("%") or any(k in line for k in LAYOUT): continue
        for raw, v, d in tokens(line):
            if d == 0 and 1900 <= abs(v) <= 2030: continue
            m = match_in(pool, v, d)
            rows.append({"file": f"{f.parent.name}/{f.name}", "line": ln, "token": raw, "decimals": d, "n_matches": len(m),
                         "first_source": m[0] if m else "", "context": re.sub(r"\s+", " ", strip(line)).strip()[:150]})
A = pd.DataFrame(rows); A.to_csv(HERE / "numeric_trace_en.csv", index=False)
print(f"A. loose match: tokens={len(A)} matched={(A.n_matches>0).sum()} unmatched={(A.n_matches==0).sum()}")
for _, r in A[A.n_matches == 0].iterrows(): print("   unmatched", r.file, r.line, r.token, "|", r.context[:100])

# ---------------------------------------------------------------- B. restricted match
S2, S3, SW, C4, TI = ["results/stage2/results.json"], ["results/stage3/results.json"], ["results/short_window"], ["results/c4"], ["results/ti_viability"]
tab = lambda n: [f"results/tables/{n}"]
plan = {"tables/T1.tex": tab("T1") + ["samples.csv"], "tables/T2.tex": tab("T2") + ["samples.csv"] + S2, "tables/T3.tex": tab("T3") + S2 + S3,
        "tables/T4.tex": S3 + C4 + tab("T4"), "tables/S1.tex": tab("S1"), "tables/S2.tex": tab("S2"), "tables/S3.tex": tab("S3"),
        "tables/S4.tex": tab("S4") + C4, "tables/S5.tex": SW,
        "sections/03_results.tex": S2 + S3 + SW + C4 + TI + ["samples.csv"] + tab("T"), "sections/05_conclusions.tex": S2 + S3 + SW + C4 + TI}
print("\nB. restricted match (own sources); unmatched are listed")
for rel, pref in plan.items():
    sp = [(v, p) for v, p in pool if any(p.startswith(x) for x in pref)]; n = bad = 0
    for ln, line in enumerate(open(SRC / rel, encoding="utf-8", errors="replace"), 1):
        if line.lstrip().startswith("%") or any(k in line for k in LAYOUT): continue
        for raw, v, d in tokens(line):
            if d == 0 and (1900 <= abs(v) <= 2030 or abs(v) <= 12): continue
            n += 1
            if not match_in(sp, v, d):
                bad += 1; print(f"   unmatched {rel}:{ln} {raw} | {re.sub(chr(10), ' ', strip(line)).strip()[:90]}")
    print(f"   {rel:28s} tokens={n:4d} unmatched={bad}")

# ---------------------------------------------------------------- C. explicit claims
s2 = json.load(open(R / "results/stage2/results.json")); s3 = json.load(open(R / "results/stage3/results.json"))
sw = json.load(open(R / "results/short_window/results.json"))
diffs = 0
def show(tag, got, want, d=2):
    global diffs
    g = [round(v, d) if isinstance(v, float) else v for v in got]; ok = g == want; diffs += (not ok)
    print(("   OK   " if ok else "   DIFF ") + f"{tag}: text={want} json={g}")
print("\nC. explicit claims (Results section)")
p = s2["primary"]; show("primary n high/low", [p["n"]["high"], p["n"]["low"]], [33, 38])
show("primary delta, ci90, ci95", [p["delta"]] + p["ci90"] + p["ci95"], [-0.15, -2.63, 2.27, -3.11, 2.74])
w = s2["warm_season"]; show("Apr-Sep n", [w["n"]["high"], w["n"]["low"]], [30, 26]); show("Apr-Sep delta, ci90", [w["delta"]] + w["ci90"], [1.81, -0.36, 4.09])
m = s2["month_adjusted"]; show("month-adjusted delta, ci90", [m["delta"]] + m["ci90"], [1.71, -0.65, 4.84]); show("month-adjusted valid_boot", [m["valid_boot"]], [9999], 0)
w7 = s2["secondary"]["window7"]; show("window7 n", [w7["n"]["high"], w7["n"]["low"]], [13, 31]); show("window7 delta, ci90", [w7["delta"]] + w7["ci90"], [4.35, 0.67, 8.22])
fm = fin.groupby("station").f.max(); show("max f MSY, MSC", [float(fm["MSY"]), float(fm["MSC"])], [0.613, 0.621], 3)
nb = S[~np.isfinite(S.e_q50_w31)]; show("samples without w31 error (MSC), max f", [int((nb.station == "MSC").sum()), float(nb[nb.station == "MSC"].f.max())], [4, 0.893], 3)
show("F3 caption: finite errors, all strata", [int(np.isfinite(S.e_q50_w31).sum())], [165], 0)
v = sw["variants"]
for k, (nh, nl, dl, c90, c95) in {"principal": (36, 36, 0.60, [-1.85, 3.12], [-2.30, 3.67]), "diapason_fiel": (33, 24, -1.69, [-4.27, 0.96], [-4.72, 1.49])}.items():
    x = v[k]; show(f"short window {k} n", [x["n"]["high"], x["n"]["low"]], [nh, nl]); show(f"short window {k} delta, ci90, ci95", [x["delta"]] + x["ci90"] + x["ci95"], [dl] + c90 + c95)
sc = sw["strata_counts"]
show("short window samples total/with background/lost", [sum(c["samples"] for c in sc), sum(c["samples_with_background"] for c in sc), sum(c["samples_lost"] for c in sc)], [75, 72, 3], 0)
show("short window PM10<background high/low", [sum(c["samples_pm10_below_background"] for c in sc if c["stratum"] == "high"), sum(c["samples_pm10_below_background"] for c in sc if c["stratum"] == "low")], [3, 12], 0)
show("stage3 n_blocks", [s3["provenance"]["n_blocks"]], [84], 0)
print("   derived: % removed by excluding dust > PM10 (text: SILAM 14.4/8.3, CHIMERE 3.3/0.8, LOTOS 3.1/1.3, EMEP 0/0)")
want = {"silam": [14.4, 8.3], "chimere": [3.3, 0.8], "lotos": [3.1, 1.3], "emep": [0.0, 0.0]}
for mod, vv in s3["models"].items():
    a, e = vv["primary"]["n"], vv["excl_dust_gt_pm10"]["n"]
    show(f"   {mod}", [100 * (1 - e["high"] / a["high"]), 100 * (1 - e["low"] / a["low"])], want[mod], 1)
mn2 = min(x for x in [0] + []) if False else None
def vb(x, out):
    if isinstance(x, dict):
        if "valid_boot" in x: out.append(x["valid_boot"])
        for y in x.values(): vb(y, out)
o2, o3 = [], []; vb(s2, o2); vb(s3, o3)
print(f"   valid_boot minimum: stage2 {min(o2)} ({len(o2)} contrasts), stage3 {min(o3)} ({len(o3)} contrasts)")
cb = R / "audits/2026-11-20_montseny_coordinate/contrast_b_results.json"
if cb.exists():
    d = json.load(open(cb)); mx = max(abs(x["B"]["delta"] - x["A_frozen"]["delta"]) for x in d["models"].values())
    same = all(x["B"]["decision"] == x["A_frozen"]["decision"] for x in d["models"].values())
    show("T1 note: max |change in delta| with EBAS coordinate (audit 2026-11-20), same categories", [mx, same], [0.23, True])
print(f"\nclaims with differences: {diffs}")
sys.exit(1 if diffs else 0)
