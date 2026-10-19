"""Synthetic checks for modeled_sensitivities.py. Uses no model data. Exits non-zero on any failure. Do not edit thresholds."""
import sys

import numpy as np
import pandas as pd

import analysis_real as ar
import modeled_sensitivities as sens
import modeled_tables as mt

fails = []


def check(cond, msg):
    print(("OK   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def synth_points(seed, station="S"):
    """Dust-day probability switches every 60 days between 0.15, 0.30 and 0.60, so that both f strata are populated."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2018-01-01", "2024-12-31", freq="D")
    n = len(dates)
    p = np.repeat(rng.choice([0.15, 0.30, 0.60], size=n // 60 + 1, p=[0.4, 0.2, 0.4]), 60)[:n]
    is_dust = rng.random(n) < p
    pm = 8.0 + rng.gamma(2.0, 4.0, n)
    dust = np.where(is_dust, 3.5 + rng.gamma(2.0, 6.0, n), rng.uniform(0.0, 2.5, n))
    dust = np.minimum(dust, pm * 1.1)
    return pd.DataFrame({"station": station, "date": dates, "pm10": pm, "dust": dust,
                         "dust_gt_pm10": dust > pm + 0.01})


p1 = synth_points(1, "A")
d1 = sens.prep(p1)

# 1. same chain as modeled_tables.build_station when the mark is the calibrated one; report mismatches by column
a = mt.build_station(p1, 0.25)
b = sens.build_station_marks(d1, d1["dust"].values > a["thr"].iloc[0])
diff = {"dust": int((a["dust"].values != b["dust"].values).sum())}
for c in ["f"] + [c for c in a.columns if c.startswith("net_")]:
    diff[c] = int((~np.isclose(a[c].astype(float).values, b[c].astype(float).values, equal_nan=True)).sum())
diff["stratum"] = int((a["stratum"].fillna("NA").astype(str).to_numpy()
                       != b["stratum"].fillna("NA").astype(str).to_numpy()).sum())
check(sum(diff.values()) == 0, f"build_station_marks == modeled_tables.build_station; mismatches by column: {diff}")

# 2. fixed thresholds: higher threshold -> fewer dust days
n = [int((d1["dust"].values > t).sum()) for t in sens.THRESHOLDS]
check(n[0] > n[1] > n[2] > 0, f"dust days decrease with threshold: {n}")

# 3. oracle: frequency preserved, 10 percent swapped, deterministic
mark = d1["dust"].values > 3.0
k = int(round(sens.ORACLE_FRAC * mark.sum()))
new1 = sens.oracle_marks(mark, np.random.default_rng([ar.SEED, 0, 0, 0]))
new2 = sens.oracle_marks(mark, np.random.default_rng([ar.SEED, 0, 0, 0]))
new3 = sens.oracle_marks(mark, np.random.default_rng([ar.SEED, 1, 0, 0]))
check(int(new1.sum()) == int(mark.sum()), "oracle keeps the number of dust days")
check(int((new1 != mark).sum()) == 2 * k, f"oracle flips exactly 2k = {2 * k} days")
check(bool((new1 == new2).all()) and not bool((new1 == new3).all()), "oracle deterministic, differs across repetitions")

# 4. C1 decomposition on synthetic day tables
frames = []
for seed, st in ((1, "A"), (2, "B")):
    d = sens.prep(synth_points(seed, st))
    t = sens.build_station_marks(d, d["dust"].values > 3.0)
    t.insert(0, "station", st)
    frames.append(t)
tab = pd.concat(frames).reset_index()
tab.insert(0, "model", "x")
try:
    res = sens.decomposition({"x": tab})["x"]
    check(res["max_abs_identity_residual"] < 1e-9, f"C1 identity residual {res['max_abs_identity_residual']:.2e}")
    check(res["high"]["n"] > 100 and res["low"]["n"] > 100, f"strata sizes {res['high']['n']}, {res['low']['n']}")
    check(abs(res["high"]["sum_terms"] - res["high"]["e"]) < 1e-9, "mean of sum of terms == mean e (high)")
    check(abs(sum(res["delta_fe"][c] for c in sens.TERMS) - res["delta_fe"]["e"]) < 1e-9,
          "delta of the three terms adds up to delta e")
except AssertionError as ex:
    check(False, f"decomposition raised: {ex}")

# 5. the identity guard itself, tested directly (the identity cannot be broken by corrupting D or net)
good = pd.DataFrame({"t_sel": [1.0, 2.0], "t_perc": [0.5, 0.5], "t_resid": [0.25, -1.0], "e": [1.75, 1.5]})
try:
    sens.assert_identity(good)
    ok_good = True
except AssertionError:
    ok_good = False
check(ok_good, "assert_identity accepts a consistent table")
bad = good.copy()
bad.loc[0, "e"] += 0.1
try:
    sens.assert_identity(bad)
    fired_bad = False
except AssertionError:
    fired_bad = True
check(fired_bad, "assert_identity raises when the terms do not add up to e")
nan = good.copy()
nan.loc[1, "t_perc"] = np.nan
try:
    sens.assert_identity(nan)
    fired_nan = False
except AssertionError:
    fired_nan = True
check(fired_nan, "assert_identity raises on a missing term")

sys.exit(1 if fails else 0)
