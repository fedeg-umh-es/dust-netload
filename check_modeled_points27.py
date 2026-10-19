"""Checks for modeled_points27.py. Exits non-zero if any check fails. Do not edit thresholds."""
import sys

import numpy as np
import pandas as pd

import modeled_loader as ml
import modeled_points27 as mp
import stations27 as s27

fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


check(len(s27.STATIONS27) == 27 and len({s[0] for s in s27.STATIONS27}) == 27, "27 distinct stations")
check(set(s27.ORIGINAL7) <= {s[0] for s in s27.STATIONS27}, "the 7 original stations are among the 27")
st = s27.read_stations27()
check(len(st) == 27, "27 stations found in the Legend")
check(all(34.9 < la < 44.6 and -10.0 < lo < 5.0 for la, lo in st.values()), "all 27 inside the CAMS crop domain")

counts, shares = s27.real_counts_and_shares()
for label, exp in s27.EXPECTED_COUNTS.items():
    check(counts[label] == exp, f"official counts {label}: {counts[label]} (expected {exp})")

print("\nstation coordinates (lat, lon) as parsed from the Legend")
for n, (la, lo) in st.items():
    print(f"  {n:14s} {la:8.4f} {lo:9.4f}")

print()
for model in ml.MODELS:
    df = pd.read_parquet(mp.OUT_DIR / f"points27_{model}.parquet")
    check(len(df) == 27 * ml.N_DAYS, f"{model}: rows = {len(df)}")
    check(not df[["pm10", "dust"]].isna().any().any(), f"{model}: no NaN")
    check(bool((df[["pm10", "dust"]] >= 0).all().all()), f"{model}: no negative values")
    check(not df.duplicated(["date", "station"]).any(), f"{model}: (date, station) unique")
    check(set(df["station"]) == set(st), f"{model}: all 27 stations present")
    check(bool((df.groupby("station").size() == ml.N_DAYS).all()), f"{model}: {ml.N_DAYS} days per station")
    old = pd.read_parquet(ml.OUT_DIR / f"points_{model}.parquet")
    same = True
    for s in s27.ORIGINAL7:
        a = old[old["station"] == s].sort_values("date")
        b = df[df["station"] == s].sort_values("date")
        same = same and bool((a["date"].values == b["date"].values).all())
        same = same and bool(np.allclose(a[["pm10", "dust"]].values, b[["pm10", "dust"]].values,
                                         rtol=0, atol=1e-9))
    check(same, f"{model}: the 7 original stations match points_{model}.parquet")

print("\nShare of days with dust > PM10 among days with dust >= 5 ug/m3, bilinear")
print("station          " + "  ".join(f"{m:>8s}" for m in ml.MODELS))
tabs = {m: pd.read_parquet(mp.OUT_DIR / f"points27_{m}.parquet") for m in ml.MODELS}
for n in st:
    cells = []
    for m in ml.MODELS:
        d = tabs[m][tabs[m]["station"] == n]
        big = d["dust"] >= 5
        k = int((d["dust_gt_pm10"] & big).sum())
        cells.append(f"{k:3d}/{int(big.sum()):<4d}")
    print(f"{n:15s}  " + "  ".join(f"{c:>8s}" for c in cells))

sys.exit(1 if fails else 0)
