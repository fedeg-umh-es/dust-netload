"""Stage 3, piece 2: primary contrasts of the modeled world (protocol v1.0 + clarifications of 2026-10-19).

e = net load estimated by the method (station_series definition, 31-day window) minus the model's own
dust that day. Delta = OLS coefficient of the high-f indicator with station fixed effects, the same
estimator as analysis_real.delta_fe. Intervals: bootstrap over the 84 calendar months of 2018-2024
(month blocks), with the same draws for every station and every model. A contrast is declared
"no_estimable" when fewer than MIN_VALID_SHARE of the replicates give a finite Delta.
The real run (--run) only works from a clean tree whose HEAD carries the tag analysis-modeled-v1.0.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

import numpy as np
import pandas as pd

import analysis_real as ar
import modeled_loader as ml

ROOT = ml.ROOT
BLOCKS = [p.strftime("%Y-%m") for p in pd.period_range("2018-01", "2024-12", freq="M")]
FREEZE_TAG = "analysis-modeled-v1.0"
MIN_VALID_SHARE = 0.9
Y = f"e_q50_w{ar.WINDOW}"


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def require_frozen():
    dirty = git("status", "--porcelain")
    tags = git("tag", "--points-at", "HEAD").split()
    if dirty or FREEZE_TAG not in tags:
        sys.exit(f"Refusing to run: need a clean tree and HEAD tagged {FREEZE_TAG} "
                 f"(dirty={bool(dirty)}, tags at HEAD={tags}).")


def load_tables():
    return {m: pd.read_parquet(ml.OUT_DIR / f"day_table_{m}.parquet") for m in ml.MODELS}


def with_errors(df):
    d = df[df["dust"] & df["f"].notna()].copy()
    for c in [c for c in d.columns if c.startswith("net_")]:
        d["e_" + c[4:]] = d[c] - d["D"]
    return d.reset_index(drop=True)


def make_draws(n_boot, seed):
    return np.random.default_rng(seed).integers(0, len(BLOCKS), size=(n_boot, len(BLOCKS)))


def block_bootstrap(df, stat, draws):
    groups = {k: g for k, g in df.groupby("block")}
    out = np.empty(len(draws))
    for b, row in enumerate(draws):
        parts = [groups[BLOCKS[i]] for i in row if BLOCKS[i] in groups]
        out[b] = stat(pd.concat(parts, ignore_index=True)) if parts else np.nan
    return out


def contrast(df, ycol, draws, month_fe=False):
    sub = df[df["stratum"].isin(["high", "low"])].dropna(subset=[ycol])
    n = {k: int(v) for k, v in sub.groupby("stratum").size().to_dict().items()}
    est = ar.delta_fe(df, ycol, month_fe)
    base = {"y": ycol, "month_fe": month_fe, "n": n}
    if not np.isfinite(est):
        return {**base, "delta": None, "decision": "no_estimable"}
    boot = block_bootstrap(df, lambda d: ar.delta_fe(d, ycol, month_fe), draws)
    boot = boot[np.isfinite(boot)]
    if boot.size < MIN_VALID_SHARE * len(draws):
        return {**base, "delta": float(est), "valid_boot": int(boot.size), "decision": "no_estimable"}
    ci95 = tuple(float(x) for x in np.percentile(boot, [2.5, 97.5]))
    ci90 = tuple(float(x) for x in np.percentile(boot, [5, 95]))
    return {**base, "delta": float(est), "ci95": ci95, "ci90": ci90, "valid_boot": int(boot.size),
            "decision": ar.decide(float(est), ci95, ci90)}


def run_model(d, draws, log=None):
    warm = d[d["month"].isin(list(ar.WARM_MONTHS))]
    keep = d[~d["dust_gt_pm10"]]
    spec = {
        "primary": (d, Y, False),
        "warm_season": (warm, Y, False),
        "month_adjusted": (d, Y, True),
        "excl_dust_gt_pm10": (keep, Y, False),
        "q40": (d, f"e_q40_w{ar.WINDOW}", False),
        "q30": (d, f"e_q30_w{ar.WINDOW}", False),
        "window7": (d, f"e_q50_w{ar.WINDOW_SENS}", False),
    }
    res = {}
    for name, (df, y, fe) in spec.items():
        t0 = time.time()
        res[name] = contrast(df, y, draws, month_fe=fe)
        if log:
            log(f"  {name}: {res[name]['decision']} ({time.time() - t0:.0f} s)")
    res["slope_e_vs_f"] = float(ar.slope_fe(d, Y))
    same = res["primary"]["decision"] == res["warm_season"]["decision"]
    res["primary_and_warm_agree"] = bool(same)
    res["claim_f_dependence_allowed"] = bool(
        same and res["primary"]["decision"] in ("efecto_relevante", "efecto_pequeno"))
    return res


def robustness(per_model):
    deltas = {m: per_model[m]["primary"]["delta"] for m in per_model}
    vals = [v for v in deltas.values() if v is not None]
    ok = any(sum(1 for v in vals if np.sign(v) == s and abs(v) >= ar.SESOI) >= 3 for s in (-1.0, 1.0))
    return {"delta_primary_by_model": deltas, "robust_3_of_4": bool(ok)}


def provenance():
    return {"code_sha256": ml.sha256(pathlib.Path(__file__)),
            "analysis_real_sha256": ml.sha256(pathlib.Path(ar.__file__)),
            "day_tables_provenance_sha256": ml.sha256(ml.OUT_DIR / "day_tables_provenance.json"),
            "sensitivities_sha256": ml.sha256(ROOT / "modeled_sensitivities.py"),
            "tables27_sha256": ml.sha256(ROOT / "modeled_tables27.py"),
            "points27_provenance_sha256": ml.sha256(ROOT / "data/derived/cams_points27/points27_provenance.json"),
            "freeze_tag": FREEZE_TAG, "commit": git("rev-parse", "HEAD"),
            "n_boot": ar.N_BOOT, "seed": ar.SEED, "n_blocks": len(BLOCKS),
            "min_valid_share": MIN_VALID_SHARE,
            "versions": {"numpy": np.__version__, "pandas": pd.__version__}}


def synthetic(delta, seed):
    rng = np.random.default_rng(seed)
    shift = rng.normal(0.0, 2.0, len(BLOCKS))
    rows = []
    for bi, blk in enumerate(BLOCKS):
        for st, so in (("A", 0.0), ("B", 1.5), ("C", -1.0)):
            high = rng.random(10) < 0.5
            e = so + shift[bi] + delta * high + rng.normal(0.0, 4.0, 10)
            rows.append(pd.DataFrame({
                "station": st, "block": blk, "month": int(blk[5:]),
                "stratum": np.where(high, "high", "low"), "f": np.where(high, 0.5, 0.1),
                "dust": True, "D": 5.0, "dust_gt_pm10": False, Y: e}))
    return pd.concat(rows, ignore_index=True)


def selftest():
    fails = []

    def check(cond, msg):
        print(("OK   " if cond else "FAIL ") + msg)
        if not cond:
            fails.append(msg)

    draws = make_draws(400, 7)
    check(draws.shape == (400, len(BLOCKS)) and int(draws.min()) >= 0 and int(draws.max()) < len(BLOCKS),
          "draws: shape and range")
    d6, d0 = synthetic(6.0, 1), synthetic(0.0, 2)
    c6, c0 = contrast(d6, Y, draws), contrast(d0, Y, draws)
    check(abs(c6["delta"] - 6.0) < 1.0, f"planted 6: estimate {c6['delta']:.2f}")
    check(c6["decision"] == "efecto_relevante", f"planted 6: decision {c6['decision']}, ci95 {c6['ci95']}")
    check(abs(c0["delta"]) < 1.0, f"planted 0: estimate {c0['delta']:.2f}")
    check(c0["decision"] == "equivalencia", f"planted 0: decision {c0['decision']}, ci90 {c0['ci90']}")
    check(contrast(d6, Y, draws)["ci95"] == c6["ci95"], "same draws give the same interval")
    cm = contrast(d6, Y, draws, month_fe=True)
    check(abs(cm["delta"] - 6.0) < 1.0, f"month-adjusted estimate {cm['delta']:.2f}")
    warm = d6[d6["month"].isin(list(ar.WARM_MONTHS))]
    cw = contrast(warm, Y, draws)
    check(cw["delta"] is not None and abs(cw["delta"] - 6.0) < 1.5, f"warm subset estimate {cw['delta']}")
    empty = contrast(d6[d6["stratum"] == "high"], Y, draws)
    check(empty["decision"] == "no_estimable", "one stratum only -> no_estimable")

    net = f"net_q50_w{ar.WINDOW}"
    raw = pd.DataFrame({"dust": [True, True, False], "f": [0.5, 0.1, 0.5], "D": [2.0, 3.0, 4.0],
                        net: [5.0, 4.0, np.nan]})
    got = with_errors(raw)
    check(len(got) == 2 and list(got[Y]) == [3.0, 1.0], "with_errors: net load minus model dust, dust days only")

    def mk(*v):
        return {m: {"primary": {"delta": x}} for m, x in zip("abcd", v)}
    check(robustness(mk(6, 7, 5.5, 0.1))["robust_3_of_4"], "robustness: 3 positive >= 5")
    check(not robustness(mk(6, -7, 5.5, 0.1))["robust_3_of_4"], "robustness: mixed signs")
    check(robustness(mk(-6, -7, -5.5, 2))["robust_3_of_4"], "robustness: 3 negative <= -5")
    check(not robustness(mk(6, 7, 4.9, 4.9))["robust_3_of_4"], "robustness: below 5")
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--out", default="results/stage3")
    args = ap.parse_args()
    if args.selftest:
        selftest()
    if not args.run:
        ap.error("choose --selftest or --run")
    require_frozen()
    tabs = load_tables()
    import modeled_sensitivities as sens
    sens.decomposition(tabs)  # pre-flight: fail before the long run if the C1 identity does not hold
    import modeled_tables27 as t27
    tabs27 = t27.build_tables27()  # pre-flight: fail early if the 27-station inputs are missing
    draws = make_draws(ar.N_BOOT, ar.SEED)
    per_model = {}
    for m in ml.MODELS:
        print(m, flush=True)
        per_model[m] = run_model(with_errors(tabs[m]), draws, log=lambda s: print(s, flush=True))
    import modeled_sensitivities as sens
    out = {"provenance": provenance(), "models": per_model, "robustness": robustness(per_model),
           "sensitivities": sens.run_all(tabs, draws, log=lambda s: print(s, flush=True)),
           "sensitivity_27": t27.run_27(tabs27, draws, log=lambda s: print(s, flush=True))}
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "results.json", "w") as fh:
        json.dump(out, fh, indent=2)
    for m in ml.MODELS:
        r = per_model[m]["primary"]
        print(m, r["decision"], r.get("delta"), r.get("ci90"))
    print("robust 3 of 4:", out["robustness"]["robust_3_of_4"])


if __name__ == "__main__":
    main()
