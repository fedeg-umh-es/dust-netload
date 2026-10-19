"""Checks for modeled_tables27.py. Prints counts only; computes no error from real data. Exits non-zero on any failure.
Do not edit thresholds."""
import sys

import numpy as np
import pandas as pd

import analysis_modeled as am
import analysis_real as ar
import modeled_loader as ml
import modeled_tables27 as t27
import stations27 as s27

fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


shares = t27.official_shares27()
tabs = t27.build_tables27(shares)
net = [c for c in tabs["emep"].columns if c.startswith("net_")]
labels = [s[0] for s in s27.STATIONS27]

for m, tab in tabs.items():
    check(not any(c.startswith("e_") for c in tab.columns), f"{m}: table has no error column")
    ok_days = ok_nan = ok_sin = ok_share = True
    for st in labels:
        d = tab[tab["station"] == st].sort_values("date")
        ok_days &= bool(len(d) == ml.N_DAYS and d["date"].is_unique
                        and (d["date"].diff().dropna() == pd.Timedelta(days=1)).all())
        ok_nan &= bool(d[["pm", "D"]].notna().all().all())
        ok_sin &= bool((d["sin"].isna() == d["dust"]).all())
        ok_share &= bool(abs(float(d["dust"].mean()) - shares[st]) < 0.002)
    check(ok_days, f"{m}: 27 stations x {ml.N_DAYS} contiguous days")
    check(ok_nan, f"{m}: no NaN in pm, D")
    check(ok_sin, f"{m}: sin is NaN exactly on dust days")
    check(ok_share, f"{m}: modeled dust share within 0.002 of the official share, all 27 stations")

    old = pd.read_parquet(ml.OUT_DIR / f"day_table_{m}.parquet")
    same = True
    for st in s27.ORIGINAL7:
        a = old[old["station"] == st].sort_values("date").reset_index(drop=True)
        b = tab[tab["station"] == st].sort_values("date").reset_index(drop=True)
        same &= bool((a["date"].values == b["date"].values).all())
        same &= bool((a["dust"].values == b["dust"].values).all())
        same &= bool((a["dust_gt_pm10"].values == b["dust_gt_pm10"].values).all())
        same &= bool((a["stratum"].fillna("NA").astype(str).values == b["stratum"].fillna("NA").astype(str).values).all())
        for c in ["D", "f"] + net:
            same &= bool(np.allclose(a[c].astype(float).values, b[c].astype(float).values, rtol=0, atol=1e-9,
                                     equal_nan=True))
    check(same, f"{m}: the 7 original stations equal day_table_{m}.parquet in mark, f, stratum and net loads")

print("\nCounts only (no errors computed): usable = dust day, f defined, net load defined")
print("model     usable high   usable low   stations with >= 20 usable high days")
for m, tab in tabs.items():
    dd = tab[tab["dust"] & tab["f"].notna() & tab[f"net_q50_w{ar.WINDOW}"].notna()]
    hi, lo = dd[dd["stratum"] == "high"], dd[dd["stratum"] == "low"]
    n20 = int((hi.groupby("station").size() >= 20).sum())
    print(f"{m:8s} {len(hi):12d} {len(lo):12d}   {n20}")

# synthetic mechanics of run_27 (the only place where run_27 is called)
draws = am.make_draws(200, 11)


def synth_tabs(delta, seed):
    tab = am.synthetic(delta, seed).copy()
    tab[f"net_q50_w{ar.WINDOW}"] = tab[am.Y] + tab["D"]
    tab = tab.drop(columns=[am.Y])
    return {m: tab for m in ml.MODELS}


r6 = t27.run_27(synth_tabs(6.0, 1), draws, log=lambda s: None)
check(all(r6["models"][m]["primary"]["decision"] == "efecto_relevante" for m in ml.MODELS),
      "synthetic planted 6: primary efecto_relevante in the 4 models")
check(r6["robustness"]["robust_3_of_4"], "synthetic planted 6: robust 3 of 4")
check(all(abs(r6["models"][m]["primary"]["delta"] - 6.0) < 1.0 for m in ml.MODELS), "synthetic planted 6: estimates near 6")
r0 = t27.run_27(synth_tabs(0.0, 2), draws, log=lambda s: None)
check(all(r0["models"][m]["primary"]["decision"] == "equivalencia" for m in ml.MODELS),
      "synthetic planted 0: primary equivalencia in the 4 models")
check(not r0["robustness"]["robust_3_of_4"], "synthetic planted 0: not robust")
check(r0["n_stations"] == 27 and all(r0["models"][m]["primary_and_warm_agree"] for m in ml.MODELS),
      "synthetic planted 0: 27 stations reported, primary and warm agree")

sys.exit(1 if fails else 0)
