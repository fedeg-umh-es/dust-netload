"""Checks for modeled_tables.py. Prints counts only. Exits non-zero if any check fails. Do not edit thresholds."""
import sys

import numpy as np
import pandas as pd

import modeled_loader as ml
import modeled_tables as mt

fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


real = mt.real_series()
share = mt.official_shares(real)
for label, t in real.items():
    t2 = mt.derive(t[["pm", "sin", "valid", "dust"]])
    cols = ["f", "episode"] + [c for c in t.columns if c.startswith("net_")]
    ok = all(np.allclose(t[c].astype(float).values, t2[c].astype(float).values, equal_nan=True)
             for c in cols)
    check(ok, f"derive() == station_series() on real data: {label} ({len(cols)} columns)")
print("official dust share:", {k: round(v, 4) for k, v in share.items()})

tabs = {m: pd.read_parquet(ml.OUT_DIR / f"day_table_{m}.parquet") for m in ml.MODELS}
for m, df in tabs.items():
    check("e_q50_w31" not in df.columns and not any(c.startswith("e_") for c in df.columns),
          f"{m}: table has no error column")
    for st in mt.REAL:
        d = df[df["station"] == st].sort_values("date")
        check(len(d) == ml.N_DAYS and d["date"].is_unique
              and bool((d["date"].diff().dropna() == pd.Timedelta(days=1)).all()),
              f"{m} {st}: {ml.N_DAYS} contiguous days")
        check(bool(d[["pm", "D"]].notna().all().all()), f"{m} {st}: no NaN in pm, D")
        check(bool((d["sin"].isna() == d["dust"]).all()), f"{m} {st}: sin is NaN exactly on dust days")
        frac = float(d["dust"].mean())
        check(abs(frac - share[st]) < 0.002,
              f"{m} {st}: modeled dust share {frac:.4f} vs official {share[st]:.4f}")

print("\nCounts of dust days by f stratum (no errors computed)")
print("usable = net load defined; excl = usable and dust <= PM10 + tolerance")
print("station       model    official modeled | dust&f | high n (usable, excl) | low n (usable, excl) | mid n")
for st in mt.REAL:
    for m, df in tabs.items():
        d = df[df["station"] == st]
        dd = d[d["dust"] & d["f"].notna()]
        hi, lo, mid = (dd[dd["stratum"] == s] for s in ("high", "low", "mid"))
        us = lambda x: int(x["net_q50_w31"].notna().sum())
        ex = lambda x: int((x["net_q50_w31"].notna() & ~x["dust_gt_pm10"]).sum())
        print(f"{st:13s} {m:8s} {share[st]:8.4f} {d['dust'].mean():7.4f} | {len(dd):6d} | "
              f"{len(hi):6d} ({us(hi):5d},{ex(hi):5d}) | {len(lo):5d} ({us(lo):5d},{ex(lo):5d}) | {len(mid):5d}")

print("\nPooled over the 7 stations")
for m, df in tabs.items():
    dd = df[df["dust"] & df["f"].notna()]
    hi, lo = dd[dd["stratum"] == "high"], dd[dd["stratum"] == "low"]
    print(f"{m:8s} high usable {int(hi['net_q50_w31'].notna().sum()):5d} | "
          f"low usable {int(lo['net_q50_w31'].notna().sum()):5d}")

sys.exit(1 if fails else 0)
