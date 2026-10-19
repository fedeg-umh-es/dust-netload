"""Stage 3, piece 3: preregistered sensitivities of the modeled world.
(1) fixed dust-day thresholds of 2, 3 and 5 ug/m3 (the whole chain is rebuilt, same bootstrap draws);
(2) random 10% oracle perturbation that preserves the dust-day frequency, 50 repetitions, point
    estimates of Delta only;
(3) C1 decomposition of e into selection, percentile and residual-dust terms.
analysis_modeled imports this module lazily inside main(), to avoid a circular import.
"""
import numpy as np
import pandas as pd

import analysis_real as ar
import analysis_modeled as am
import modeled_loader as ml
import modeled_tables as mt

THRESHOLDS = (2.0, 3.0, 5.0)
N_ORACLE, ORACLE_FRAC = 50, 0.10
ID_TOL = 1e-9
TERMS = ("t_sel", "t_perc", "t_resid")


def prep(pts):
    return pts.sort_values("date").reset_index(drop=True)


def build_station_marks(d, mark):
    """d: sorted points of one station (columns date, pm10, dust, dust_gt_pm10); mark: boolean dust-day mark."""
    assert d["date"].is_monotonic_increasing
    t = pd.DataFrame({"pm": d["pm10"].values, "valid": True, "dust": np.asarray(mark, dtype=bool)},
                     index=pd.DatetimeIndex(d["date"]))
    t["sin"] = t["pm"].where(~t["dust"])
    t = mt.derive(t)
    t["D"] = d["dust"].values
    t["dust_gt_pm10"] = d["dust_gt_pm10"].values
    t["month"] = t.index.month
    t["block"] = t.index.strftime("%Y-%m")
    f = t["f"]
    t["stratum"] = np.select([f >= ar.F_HIGH, f <= ar.F_LOW], ["high", "low"], "mid")
    t["stratum"] = t["stratum"].where(f.notna(), None)
    t.index.name = "date"
    return t


def _stack(frames, model):
    out = pd.concat(frames).reset_index()
    out.insert(0, "model", model)
    return out


def tables_fixed(points, thr):
    out = {}
    for model, pts in points.items():
        frames = []
        for st in mt.REAL:
            d = prep(pts[pts["station"] == st])
            t = build_station_marks(d, d["dust"].values > thr)
            t.insert(0, "station", st)
            frames.append(t)
        out[model] = _stack(frames, model)
    return out


def oracle_marks(mark, rng, frac=ORACLE_FRAC):
    mark = np.asarray(mark, dtype=bool)
    on, off = np.flatnonzero(mark), np.flatnonzero(~mark)
    k = min(int(round(frac * len(on))), len(off))
    new = mark.copy()
    new[rng.choice(on, size=k, replace=False)] = False
    new[rng.choice(off, size=k, replace=False)] = True
    return new


def oracle(points, calibrated, n_rep=N_ORACLE):
    res = {}
    for mi, model in enumerate(ml.MODELS):
        base = calibrated[model]
        base_delta = float(ar.delta_fe(am.with_errors(base), am.Y))
        ds = {st: prep(points[model][points[model]["station"] == st]) for st in mt.REAL}
        marks = {st: base[base["station"] == st].sort_values("date")["dust"].values for st in mt.REAL}
        deltas = []
        for rep in range(n_rep):
            frames = []
            for si, st in enumerate(mt.REAL):
                rng = np.random.default_rng([ar.SEED, rep, mi, si])
                t = build_station_marks(ds[st], oracle_marks(marks[st], rng))
                t.insert(0, "station", st)
                frames.append(t)
            tab = pd.concat(frames).reset_index()
            deltas.append(float(ar.delta_fe(am.with_errors(tab), am.Y)))
        a = np.array(deltas)
        fin = a[np.isfinite(a)]
        res[model] = {
            "n_rep": n_rep, "n_finite": int(fin.size), "delta_unperturbed": base_delta,
            "delta_min": float(fin.min()) if fin.size else None,
            "delta_median": float(np.median(fin)) if fin.size else None,
            "delta_max": float(fin.max()) if fin.size else None,
            "n_ge5_pos": int((fin >= ar.SESOI).sum()), "n_ge5_neg": int((fin <= -ar.SESOI).sum()),
            "deltas": [float(x) for x in a]}
    return res


def add_terms(g):
    """g: one station's contiguous daily table indexed by date. Adds e and the three C1 terms on usable dust days:
    e = (N - mean_nd) + (mean_nd - Q_q(N_nd)) + (Q_q(N_nd) - Q_q(N_nd + D_nd)), with N = PM10 - D."""
    g = g.copy()
    net = g[f"net_q50_w{ar.WINDOW}"]
    N = g["pm"] - g["D"]
    Nnd = N.where(~g["dust"])
    kw = dict(window=ar.WINDOW, center=True, min_periods=ar.MIN_ND)
    nbar = Nnd.rolling(**kw).mean()
    qn = Nnd.rolling(**kw).quantile(ar.Q_PRIMARY)
    bg = g["pm"] - net
    ok = g["dust"] & net.notna()
    g["e"] = (net - g["D"]).where(ok)
    g["t_sel"] = (N - nbar).where(ok)
    g["t_perc"] = (nbar - qn).where(ok)
    g["t_resid"] = (qn - bg).where(ok)
    return g


def assert_identity(d, label=""):
    """C1 identity on usable dust days: the three terms and e must be finite and the terms must add up to e."""
    vals = d[list(TERMS) + ["e"]].to_numpy(dtype="float64")
    if not np.isfinite(vals).all():
        raise AssertionError(f"C1 terms not finite in {label}: {int((~np.isfinite(vals)).sum())} values")
    resid = float(np.abs(vals[:, :3].sum(axis=1) - vals[:, 3]).max())
    if not resid < ID_TOL:
        raise AssertionError(f"C1 identity fails in {label}: max abs residual {resid}")
    return resid


def decomposition(calibrated):
    res = {}
    for model, df in calibrated.items():
        frames = []
        for st, g in df.groupby("station", sort=False):
            frames.append(add_terms(g.sort_values("date").set_index("date")))
        tab = pd.concat(frames).reset_index()
        d = tab[tab["dust"] & tab["f"].notna() & tab["stratum"].isin(["high", "low"]) & tab["e"].notna()].copy()
        resid = assert_identity(d, model)
        out = {"max_abs_identity_residual": resid}
        for s in ("high", "low"):
            x = d[d["stratum"] == s]
            out[s] = {"n": int(len(x)), **{c: float(x[c].mean()) for c in TERMS + ("e",)},
                      "sum_terms": float(x[list(TERMS)].sum(axis=1).mean())}
        dl = {c: float(ar.delta_fe(d, c)) for c in TERMS + ("e",)}
        gap = abs(sum(dl[c] for c in TERMS) - dl["e"])
        if not gap < ID_TOL:
            raise AssertionError(f"C1 delta additivity fails in {model}: {gap}")
        out["delta_fe"] = dl
        res[model] = out
    return res


def run_all(tabs, draws, log=print):
    points = {m: pd.read_parquet(ml.OUT_DIR / f"points_{m}.parquet") for m in ml.MODELS}
    res = {"fixed_thresholds": {}}
    for thr in THRESHOLDS:
        log(f"fixed threshold {thr}")
        tf = tables_fixed(points, thr)
        res["fixed_thresholds"][str(thr)] = {m: am.contrast(am.with_errors(tf[m]), am.Y, draws)
                                             for m in ml.MODELS}
        for m in ml.MODELS:
            r = res["fixed_thresholds"][str(thr)][m]
            log(f"  {m}: {r['decision']}")
    log("oracle 10 percent")
    res["oracle_10pct"] = oracle(points, tabs)
    log("C1 decomposition")
    res["decomposition"] = decomposition(tabs)
    return res
