"""Checks for modeled_loader.py. Exits non-zero if any check fails. Do not edit thresholds."""
import sys

import numpy as np
import pandas as pd

import modeled_loader as ml

EXPECTED = {
    "Viznar": (37.2372, -3.5342), "Alcornocales": (36.2339, -5.6636),
    "Nijar": (36.9869, -2.1942), "Zarra": (39.0828, -1.1011),
    "El Pinos": (38.4517, -1.0647), "Montseny": (41.7600, 2.5833),
    "Montsec": (42.0513, 0.7294),
}
fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


st = ml.read_stations()
for n, (la, lo) in EXPECTED.items():
    check(abs(st[n][0] - la) < 1e-3 and abs(st[n][1] - lo) < 1e-3,
          f"station {n}: {st[n][0]:.4f} {st[n][1]:.4f}")

_, idx = ml.load_index()
rng = np.random.default_rng(20261019)
want_dates = sorted(pd.date_range("2018-01-01", "2024-12-31", freq="D").strftime("%Y-%m-%d"))
frames = {}
for model in ml.MODELS:
    df = pd.read_parquet(ml.OUT_DIR / f"points_{model}.parquet")
    frames[model] = df
    check(len(df) == len(st) * ml.N_DAYS, f"{model}: rows = {len(df)}")
    check(not df[["pm10", "dust"]].isna().any().any(), f"{model}: no NaN")
    check(bool((df[["pm10", "dust"]] >= 0).all().all()), f"{model}: no negative values")
    check(not df.duplicated(["date", "station"]).any(), f"{model}: (date, station) unique")
    ok = all(sorted(df.loc[df.station == n, "date"].dt.strftime("%Y-%m-%d")) == want_dates for n in st)
    check(ok, f"{model}: every station has every day 2018-01-01..2024-12-31")

    keys = [k for k in idx if k[0] == model]
    bad = 0
    for i in rng.choice(len(keys), size=60, replace=False):
        m, v, y, mo = keys[int(i)]
        ds = ml._open(idx[(m, v, y, mo)])
        da = ds[v]
        t = pd.DatetimeIndex(ds["time"].values).normalize()
        d = int(rng.integers(len(t)))
        name = list(st)[int(rng.integers(len(st)))]
        la, lo = st[name]
        i0 = int(np.searchsorted(da["lat"].values, la)) - 1
        j0 = int(np.searchsorted(da["lon"].values, lo)) - 1
        block = da.isel(time=d, lat=slice(i0, i0 + 2), lon=slice(j0, j0 + 2)).values.astype("float64")
        val = float(df.loc[(df["date"] == t[d]) & (df["station"] == name), v].iloc[0])
        if not (block.min() - 1e-6 <= val <= block.max() + 1e-6):
            bad += 1
        ds.close()
    check(bad == 0, f"{model}: 60 sampled values lie inside their 4 surrounding cells (bad = {bad})")

print("\nBilinear counts, 2557 days per station and model")
print("station       model    days dust>=5   dust>pm10   of those with dust>=5")
for n in st:
    for model in ml.MODELS:
        d = frames[model]
        d = d[d.station == n]
        big = d["dust"] >= 5
        print(f"{n:13s} {model:8s} {int(big.sum()):10d} {int(d['dust_gt_pm10'].sum()):11d} "
              f"{int((d['dust_gt_pm10'] & big).sum()):12d}")

sys.exit(1 if fails else 0)
