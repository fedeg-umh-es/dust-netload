"""Stage 2 of the frozen protocol v1.0 (commit 88813c6c, tag protocol-v1.0): real-data analysis.

Montseny (MSY) and Montsec (MSC) PM10 chemistry against the moving-percentile net-dust method.

Primary estimand
    e     = net dust estimated by the method - reference (mineral matter, MM), on dust days with chemistry
    Delta = mean e (f >= 0.4) - mean e (f <= 0.2), pooled MSY + MSC with a station fixed effect
Method: background = q-th percentile of PM10 on non-dust days (SIN NAF values) in a centred 31-day window;
        primary q = 0.50.
Uncertainty: cluster bootstrap by dust episode (stratified by station), 10 000 replicates, fixed seed.
Decision table (applied in order), SESOI = 5 ug/m3 per dust day:
    1 relevant effect : CI95 excludes 0 and |Delta| >= 5
    2 small effect    : CI95 excludes 0 and CI90 inside (-5, 5)
    3 equivalence     : CI90 inside (-5, 5)  (TOST, alpha = 0.05)
    4 inconclusive    : otherwise
A dependence on f is claimed only if the primary and the April-September contrasts share the category.

Implementation details fixed before running (logged as clarifications in the protocol document):
    - background needs >= 10 non-dust days in the 31-day window (>= 3 in the 7-day sensitivity window);
    - MM follows eqs. 3-24 of Querol et al. (2026); Fe_dust = total Fe; negative sea-salt or dust
      fractions are set to 0; missing Ti, P or Mn contribute 0;
    - alternative reference = MM - median MM of non-dust chemistry samples within +-15 days.

Usage:
    python analysis_real.py --data <folder with the Querol xlsx files> --out results/stage2
    python analysis_real.py --data <folder> --counts-only      # strata counts, no errors computed
"""
import argparse
import hashlib
import json
import pathlib
import unicodedata

import numpy as np
import pandas as pd

PROTOCOL_COMMIT = "88813c6c29130a4c6417016cfc4e5e53e24d4a03"
STATIONS = {"MSY": "Montseny PM10", "MSC": "Montsec PM10"}
WINDOW, WINDOW_SENS = 31, 7
MIN_VALID_F, MIN_ND, MIN_ND_SENS = 20, 10, 3
F_HIGH, F_LOW = 0.4, 0.2
Q_PRIMARY, Q_SECONDARY = 0.50, (0.40, 0.30)
SESOI = 5.0
N_BOOT, SEED = 10_000, 20261015
WARM_MONTHS = range(4, 10)


# ----------------------------------------------------------------------------------- loading
def _norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return s.replace(" pm10", "").strip()


def _read_region(xlsx, sheet):
    raw = pd.read_excel(xlsx, sheet_name=sheet, header=None)
    blocks, stations = raw.iloc[0].ffill(), raw.iloc[1]
    body = raw.iloc[2:]
    dates = pd.to_datetime(body.iloc[:, 0], errors="coerce")
    cols = {}
    for j in range(1, raw.shape[1]):
        if isinstance(stations.iat[j], str) and pd.notna(blocks.iat[j]):
            key = (str(blocks.iat[j]).strip(), str(stations.iat[j]).strip())
            if key not in cols:
                cols[key] = pd.to_numeric(body.iloc[:, j], errors="coerce").values
    df = pd.DataFrame(cols, index=dates)
    df = df[df.index.notna()]
    return df[~df.index.duplicated()]


def _col(df, block_prefixes, name):
    n = _norm(name)
    for blk, st in df.columns:
        if blk.startswith(block_prefixes) and "pm2.5" not in st.lower() and _norm(st) == n:
            return df[(blk, st)]
    raise KeyError(f"{block_prefixes} / {name}")


def station_series(region_df, name):
    pm = _col(region_df, ("España EMEP", "España FR"), name)
    sin = _col(region_df, ("SIN NAF",), name)
    full = pd.date_range(region_df.index.min(), region_df.index.max(), freq="D")
    t = pd.DataFrame({"pm": pm, "sin": sin}).reindex(full)
    t["valid"] = t["pm"].notna()
    t["dust"] = t["valid"] & t["sin"].isna()
    v = t["valid"].astype(float).rolling(WINDOW, center=True, min_periods=1).sum()
    d = t["dust"].astype(float).rolling(WINDOW, center=True, min_periods=1).sum()
    t["f"] = np.where(v >= MIN_VALID_F, d / v.replace(0, np.nan), np.nan)
    t["episode"] = (t["dust"] != t["dust"].shift()).cumsum()
    for q in (Q_PRIMARY,) + Q_SECONDARY:
        bg = t["sin"].rolling(WINDOW, center=True, min_periods=MIN_ND).quantile(q)
        t[f"net_q{int(q * 100)}_w{WINDOW}"] = np.where(t["dust"], t["pm"] - bg, np.nan)
    bg7 = t["sin"].rolling(WINDOW_SENS, center=True, min_periods=MIN_ND_SENS).quantile(Q_PRIMARY)
    t[f"net_q{int(Q_PRIMARY * 100)}_w{WINDOW_SENS}"] = np.where(t["dust"], t["pm"] - bg7, np.nan)
    return t


def mineral_matter(ch):
    """Eqs. 3-24 of Querol et al. (2026). Major species in ug/m3, Ti/P/Mn in ng/m3."""
    al = ch["Al2O3"] / 1.8868
    na_dust, k_dust = al * 0.287, al * 0.254
    na_ss = (ch["Na"] - na_dust).clip(lower=0)
    mg_dust = (ch["Mg"] - na_ss * 0.1187).clip(lower=0)
    ca_dust = (ch["Ca"] - na_ss * 0.038).clip(lower=0)
    ng = lambda c: ch[c].fillna(0).clip(lower=0) / 1000.0  # noqa: E731
    return (ch["Al2O3"] + ch["SiO2"] + na_dust * 1.348 + k_dust * 1.2046
            + (ca_dust * 1.50 + mg_dust * 2.47) + ca_dust + mg_dust
            + ch["Fe"] * 1.4297 + ng("Ti") * 1.6685 + ng("P") * 2.2914 + ng("Mn") * 1.2912)


def load_chemistry(folder, code):
    f = next(pathlib.Path(folder).glob(f"{code} PM_speciation*.xlsx"))
    ch = pd.read_excel(f, sheet_name="PM10", header=2)
    ch.columns = [str(c).strip() for c in ch.columns]
    ch["Date"] = pd.to_datetime(ch["Date"], errors="coerce").dt.normalize()
    ch = ch[ch["Date"].notna() & ch["Al2O3"].notna()].drop_duplicates("Date").set_index("Date")
    ch["MM"] = mineral_matter(ch)
    return ch


def build_samples(folder):
    folder = pathlib.Path(folder)
    region = _read_region(next(folder.glob("Supplementary net dust*.xlsx")), "NE Iberia")
    rows = []
    for code, name in STATIONS.items():
        t = station_series(region, name)
        ch = load_chemistry(folder, code)
        nd = ch.loc[ch.index.isin(t.index[~t["dust"] & t["valid"]]), "MM"]
        mm_bg = pd.Series({d: nd[(nd.index >= d - pd.Timedelta(days=15)) &
                                 (nd.index <= d + pd.Timedelta(days=15))].median() for d in ch.index})
        j = t.reindex(ch.index)
        s = pd.DataFrame({"station": code, "date": ch.index, "f": j["f"].values,
                          "dust": j["dust"].fillna(False).astype(bool).values,
                          "episode": [f"{code}-{e}" for e in j["episode"].values],
                          "MM": ch["MM"].values, "MM_alt": (ch["MM"] - mm_bg).values})
        for c in [c for c in t.columns if c.startswith("net_")]:
            s[c] = j[c].values
        rows.append(s[s["dust"] & s["f"].notna()])
    out = pd.concat(rows, ignore_index=True)
    out["month"] = pd.DatetimeIndex(out["date"]).month
    out["stratum"] = np.select([out["f"] >= F_HIGH, out["f"] <= F_LOW], ["high", "low"], "mid")
    return out


# ----------------------------------------------------------------------------------- statistics
def delta_fe(df, ycol, month_fe=False):
    """OLS coefficient of the high-f indicator with station (and optionally month) fixed effects."""
    d = df[df["stratum"].isin(["high", "low"])].dropna(subset=[ycol])
    if d["stratum"].nunique() < 2:
        return np.nan
    X = [(d["stratum"] == "high").astype(float).values]
    X += [(d["station"] == s).astype(float).values for s in sorted(d["station"].unique())]
    if month_fe:
        X += [(d["month"] == m).astype(float).values for m in sorted(d["month"].unique())[1:]]
    X = np.column_stack(X)
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return np.nan
    beta, *_ = np.linalg.lstsq(X, d[ycol].values, rcond=None)
    return float(beta[0])


def slope_fe(df, ycol):
    d = df.dropna(subset=[ycol])
    X = np.column_stack([d["f"].values] + [(d["station"] == s).astype(float).values
                                           for s in sorted(d["station"].unique())])
    beta, *_ = np.linalg.lstsq(X, d[ycol].values, rcond=None)
    return float(beta[0])


def cluster_bootstrap(df, stat, n_boot=N_BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    groups = {s: [g for _, g in d.groupby("episode")] for s, d in df.groupby("station")}
    out = np.empty(n_boot)
    for b in range(n_boot):
        parts = []
        for clusters in groups.values():
            idx = rng.integers(0, len(clusters), len(clusters))
            parts.extend(clusters[i] for i in idx)
        out[b] = stat(pd.concat(parts, ignore_index=True))
    return out


def decide(est, ci95, ci90):
    excl0 = ci95[0] > 0 or ci95[1] < 0
    inside = ci90[0] > -SESOI and ci90[1] < SESOI
    if excl0 and abs(est) >= SESOI:
        return "efecto_relevante"
    if excl0 and inside:
        return "efecto_pequeno"
    if inside:
        return "equivalencia"
    return "no_concluyente"


def contrast(df, ycol, month_fe=False, n_boot=N_BOOT):
    est = delta_fe(df, ycol, month_fe)
    boot = cluster_bootstrap(df, lambda d: delta_fe(d, ycol, month_fe), n_boot)
    boot = boot[np.isfinite(boot)]
    ci95 = tuple(np.percentile(boot, [2.5, 97.5]))
    ci90 = tuple(np.percentile(boot, [5, 95]))
    n = df[df["stratum"].isin(["high", "low"])].dropna(subset=[ycol]).groupby("stratum").size().to_dict()
    return {"y": ycol, "month_fe": month_fe, "n": n, "delta": est, "ci95": ci95, "ci90": ci90,
            "valid_boot": int(boot.size), "decision": decide(est, ci95, ci90)}


def run_analysis(s, n_boot=N_BOOT):
    for c in [c for c in s.columns if c.startswith("net_")]:
        s[f"e_{c[4:]}"] = s[c] - s["MM"]
    s["e_alt"] = s[f"net_q50_w{WINDOW}"] - s["MM_alt"]
    y = f"e_q50_w{WINDOW}"
    warm = s[s["month"].isin(WARM_MONTHS)]
    res = {"primary": contrast(s, y, n_boot=n_boot),
           "warm_season": contrast(warm, y, n_boot=n_boot),
           "month_adjusted": contrast(s, y, month_fe=True, n_boot=n_boot),
           "secondary": {
               "montseny_only": contrast(s[s["station"] == "MSY"], y, n_boot=n_boot),
               "q40": contrast(s, f"e_q40_w{WINDOW}", n_boot=n_boot),
               "q30": contrast(s, f"e_q30_w{WINDOW}", n_boot=n_boot),
               "window7": contrast(s, f"e_q50_w{WINDOW_SENS}", n_boot=n_boot),
               "alt_reference": contrast(s, "e_alt", n_boot=n_boot),
               "slope_e_vs_f": slope_fe(s, y)}}
    same = res["primary"]["decision"] == res["warm_season"]["decision"]
    res["claim_f_dependence_allowed"] = bool(same and res["primary"]["decision"] in
                                             ("efecto_relevante", "efecto_pequeno"))
    res["primary_and_warm_agree"] = bool(same)
    return res


# ----------------------------------------------------------------------------------- main
def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="results/stage2")
    ap.add_argument("--counts-only", action="store_true")
    args = ap.parse_args()
    s = build_samples(args.data)
    counts = s.groupby(["station", "stratum"]).agg(samples=("date", "size"), episodes=("episode", "nunique"))
    print(counts.to_string())
    if args.counts_only:
        return
    res = run_analysis(s)
    res["provenance"] = {"protocol_commit": PROTOCOL_COMMIT, "code_sha256": sha256(__file__),
                         "data_sha256": {p.name: sha256(p) for p in sorted(pathlib.Path(args.data).glob("*.xlsx"))},
                         "n_boot": N_BOOT, "seed": SEED}
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    s.to_csv(out / "samples.csv", index=False)
    (out / "results.json").write_text(json.dumps(res, indent=2, default=float))
    p = res["primary"]
    print(f"PRIMARY  Delta = {p['delta']:.2f}  CI95 [{p['ci95'][0]:.2f}, {p['ci95'][1]:.2f}]  "
          f"CI90 [{p['ci90'][0]:.2f}, {p['ci90'][1]:.2f}]  -> {p['decision']}")
    w = res["warm_season"]
    print(f"WARM     Delta = {w['delta']:.2f}  CI95 [{w['ci95'][0]:.2f}, {w['ci95'][1]:.2f}]  -> {w['decision']}")
    print("claim of f-dependence allowed:", res["claim_f_dependence_allowed"])


if __name__ == "__main__":
    main()
