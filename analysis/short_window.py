"""Secondary short-window (+-3 days) analysis (DECISIONES rows 62 and 82).

The frozen primary analysis (analysis_real.py@analysis-real-v1.0) is imported, never modified.

Background rule (fixed, not reinterpreted)
    - Episode = block of consecutive dust days, exactly as in analysis_real.py (id = its `episode` run id).
    - All days of an episode share one background: median (MATLAB prctile(x, 50)) of PM10 on the 3 calendar
      days before the episode start and the 3 after its end, excluding dust days.
    - At least 2 valid non-dust observations among those 6 days (either side). With fewer the episode has
      no background: the window is NOT widened and the lost episodes are reported.
    - Net load = PM10 - background of the episode.
    - PRINCIPAL variant keeps negative values (no truncation, no rounding).
    - SENSITIVITY "DIAPASON fiel" drops the days with PM10 < background (they are not set to zero).
    - Dust flag and f (31-day window) are unchanged.

Estimand identical to the primary: e = net load - MM; Delta = high-f (f >= 0.4) vs low-f (f <= 0.2)
indicator with station fixed effects (analysis_real.delta_fe); episode cluster bootstrap stratified by
station (seed 20261015, 10 000 replicates, percentile CIs); SESOI +-5 ug/m3 per dust day; decide().

Defaults approved by Fede (2026-12-02) for cases the rule does not cover
    - background values come from the SIN NAF column (decimals), load from the PM10 column, as in analysis_real.py;
      a window day is valid when it is not a dust day and SIN NAF is present (no day exists with SIN NAF
      present and PM10 missing; checked at run time);
    - window days outside the series count as absent;
    - a PM10 gap inside a dust block splits the episode (analysis_real.py behaviour, unchanged);
    - days of the window that are dust days of another episode are excluded, the window is not widened;
    - two episodes may share non-dust window days;
    - samples without background (or excluded in the sensitivity) leave the contrast (NaN ignored by
      delta_fe); as in every frozen contrast they stay in the frame, so their episodes remain bootstrap
      clusters (needed to reproduce the frozen CI, gate D); f and the stratum do not change.

Usage
    python analysis/short_window.py --selftest
    python analysis/short_window.py --gate-only
    python analysis/short_window.py --data data/raw/querol --out results/short_window
"""
import argparse
import hashlib
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import analysis_real as ar  # noqa: E402  (frozen code, imported unmodified)

HALF, MIN_VALID_BG = 3, 2
MIN_VALID_BOOT_FRAC = 0.90
GATE = {"delta": -0.15406520078700683, "ci90": (-2.631899508028562, 2.2712900960857576)}
START_COMMIT = "c1fef678d6c5930a7d6c25f90ca0d2d8faf436b3"
FROZEN_RESULTS_SHA ="128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2"
FROZEN_SAMPLES_SHA = "d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c"


# ------------------------------------------------------------------------- median (MATLAB prctile 50)
def prctile_matlab(x, p):
    """MATLAB prctile(x, p): sorted values sit at percentiles 100*(i-0.5)/n, linear interpolation,
    clamped to min/max outside that range. NaNs are ignored."""
    x = np.sort(np.asarray(x, dtype=float))
    x = x[~np.isnan(x)]
    n = x.size
    if n == 0:
        return float("nan")
    pos = 100.0 * (np.arange(1, n + 1) - 0.5) / n
    return float(np.interp(p, pos, x))


def median_p50(x):
    """Middle value for odd n, mean of the two central values for even n."""
    x = np.sort(np.asarray(x, dtype=float))
    x = x[~np.isnan(x)]
    n = x.size
    if n == 0:
        return float("nan")
    return float(x[n // 2]) if n % 2 else float((x[n // 2 - 1] + x[n // 2]) / 2.0)


def selftest():
    cases = {  # hand-computed prctile(x, 50), MATLAB definition
        "odd n=1": ([7.0], 7.0), "odd n=3": ([9.0, 1.0, 4.0], 4.0),
        "odd n=5": ([30.0, 10.0, 50.0, 20.0, 40.0], 30.0), "even n=2": ([10.0, 20.0], 15.0),
        "even n=4": ([4.0, 1.0, 3.0, 2.0], 2.5), "even n=6": ([12.5, 3.0, 8.0, 20.0, 1.5, 9.0], 8.5),
        "ties even": ([5.0, 5.0, 7.0, 7.0], 6.0), "negatives": ([-3.0, -1.0, 2.0, -5.0], -2.0)}
    ok = True
    for name, (x, want) in cases.items():
        a, b = median_p50(x), prctile_matlab(x, 50)
        good = a == want and b == want and a == float(np.median(x))
        ok &= good
        print(f"{'OK  ' if good else 'FAIL'} {name}: median_p50={a} prctile={b} expected={want}")
    rng = np.random.default_rng(0)
    for n in range(1, 41):
        x = rng.normal(20, 8, n)
        ok &= bool(np.isclose(median_p50(x), prctile_matlab(x, 50), rtol=0, atol=1e-12))
    print("random n=1..40 vs prctile:", "OK" if ok else "FAIL")
    return ok


# ------------------------------------------------------------------------- background per episode
def episode_backgrounds(t, half=HALF, min_valid=MIN_VALID_BG):
    """One row per dust episode (block of consecutive dust days) of the daily station frame `t`."""
    dust, sin, ep = t["dust"].to_numpy(), t["sin"].to_numpy(float), t["episode"].to_numpy()
    n, rows, i = len(t), [], 0
    while i < n:
        if not dust[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and dust[j + 1]:
            j += 1
        days = [k for k in list(range(i - half, i)) + list(range(j + 1, j + 1 + half)) if 0 <= k < n]
        vals = np.array([sin[k] for k in days if not dust[k] and not np.isnan(sin[k])])
        rows.append({"episode": int(ep[i]), "start": t.index[i], "end": t.index[j],
                     "n_window_days": len(days), "n_valid": int(vals.size),
                     "background": median_p50(vals) if vals.size >= min_valid else np.nan})
        i = j + 1
    return pd.DataFrame(rows)


def add_short_window(s, folder):
    """Add pm, short-window background and the two variants' error columns to the frozen samples."""
    region = ar._read_region(next(pathlib.Path(folder).glob("Supplementary net dust*.xlsx")), "NE Iberia")
    s = s.copy()
    for col in ("pm", "bg_short", "n_valid_short", "n_window_days"):
        s[col] = np.nan
    s["ep_id"] = s["episode"].str.split("-").str[1].astype(float).astype(int)
    audit = {}
    for code, name in ar.STATIONS.items():
        t = ar.station_series(region, name)
        audit[code] = {"sin_present_pm_missing": int((t["sin"].notna() & t["pm"].isna()).sum()),
                       "series": [str(t.index.min().date()), str(t.index.max().date())]}
        bgs = episode_backgrounds(t).set_index("episode")
        m = s["station"] == code
        s.loc[m, "pm"] = t["pm"].reindex(pd.DatetimeIndex(s.loc[m, "date"])).values
        for c, src in (("bg_short", "background"), ("n_valid_short", "n_valid"),
                       ("n_window_days", "n_window_days")):
            s.loc[m, c] = s.loc[m, "ep_id"].map(bgs[src]).values
    s[f"e_q50_w{ar.WINDOW}"] = s[f"net_q50_w{ar.WINDOW}"] - s["MM"]  # frozen column, as in run_analysis
    s["net_short"] = s["pm"] - s["bg_short"]
    s["e_short"] = s["net_short"] - s["MM"]                        # PRINCIPAL: negatives kept
    s["e_short_diapason"] = s["e_short"].where(~(s["net_short"] < 0))  # SENSITIVITY: PM10 < background out
    return s, audit


# ------------------------------------------------------------------------- statistics
def run_contrast(df, ycol):
    """analysis_real.contrast on the full sample frame, exactly as the frozen contrasts (window7 included):
    rows without a value stay as (possibly empty) bootstrap clusters; delta_fe ignores their NaN."""
    r = ar.contrast(df, ycol, n_boot=ar.N_BOOT)
    return {"y": ycol, "n": {k: int(v) for k, v in r["n"].items()}, "delta": r["delta"],
            "ci90": list(r["ci90"]), "ci95": list(r["ci95"]), "valid_boot": r["valid_boot"],
            "valid_boot_frac": r["valid_boot"] / ar.N_BOOT, "decision": r["decision"]}


def gate(s, samples_csv):
    """Phase D: frozen e_q50_w31 through the new machinery must give the frozen Delta and CI90."""
    r = run_contrast(s, f"e_q50_w{ar.WINDOW}")
    dd = abs(r["delta"] - GATE["delta"])
    dl = max(abs(a - b) for a, b in zip(r["ci90"], GATE["ci90"]))
    froz = pd.read_csv(samples_csv)
    key = ["station", "date"]
    a = s.assign(date=pd.to_datetime(s["date"]).dt.strftime("%Y-%m-%d")).set_index(key)[f"e_q50_w{ar.WINDOW}"]
    b = froz.set_index(key)[f"e_q50_w{ar.WINDOW}"]
    same_col = a.index.equals(b.index) and bool(np.allclose(a.values, b.values, rtol=0, atol=1e-12, equal_nan=True))
    ok = dd <= 1e-12 and dl <= 1e-12 and same_col
    return ok, {"result": r, "abs_diff_delta": dd, "abs_diff_ci90": dl, "samples_column_identical": same_col,
                "expected": {"delta": GATE["delta"], "ci90": list(GATE["ci90"])}}


# ------------------------------------------------------------------------- counts and outputs
def strata_counts(s):
    rows = []
    for (st, sr), g in s[s["stratum"].isin(["high", "low"])].groupby(["station", "stratum"]):
        has = g["bg_short"].notna()
        neg = has & (g["net_short"] < 0)
        eps_all, eps_bg = g["episode"].nunique(), g.loc[has, "episode"].nunique()
        rows.append({"station": st, "stratum": sr, "samples": int(len(g)), "episodes": int(eps_all),
                     "samples_with_background": int(has.sum()), "episodes_with_background": int(eps_bg),
                     "samples_lost": int((~has).sum()), "episodes_lost": int(eps_all - eps_bg),
                     "samples_pm10_below_background": int(neg.sum()),
                     "episodes_with_pm10_below_background": int(g.loc[neg, "episode"].nunique()),
                     "samples_diapason": int((has & ~neg).sum()),
                     "episodes_diapason": int(g.loc[has & ~neg, "episode"].nunique())})
    return rows


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def fmt(r):
    return (f"{r['delta']:.3f} [{r['ci90'][0]:.3f}, {r['ci90'][1]:.3f}] "
            f"[{r['ci95'][0]:.3f}, {r['ci95'][1]:.3f}]")


def write_summary(path, counts, res, audit):
    L = ["# Ventana corta ±3 días: análisis secundario (filas 62 y 82)", "",
         "Implementación propia, no reproducción verificada del método de Barnaba et al. (2017). "
         "Las categorías «no concluyente» se informan como tales: no se concluye equivalencia ni efecto.", "",
         "## Muestras y episodios por estación y estrato de f", "",
         "| Estación | Estrato | Muestras | Episodios | Muestras sin fondo | Episodios perdidos | "
         "Muestras PM10 < fondo | Muestras sensibilidad | Episodios sensibilidad |",
         "|---|---|---|---|---|---|---|---|---|"]
    for c in counts:
        L.append(f"| {c['station']} | {c['stratum']} | {c['samples']} | {c['episodes']} | {c['samples_lost']} | "
                 f"{c['episodes_lost']} | {c['samples_pm10_below_background']} | {c['samples_diapason']} | "
                 f"{c['episodes_diapason']} |")
    L += ["", "Un episodio perdido es el que tiene menos de 2 días válidos sin polvo entre sus 6 días de "
          "ventana (no se amplía). Un episodio puede tener muestras en ambos estratos y contarse en los dos.", "",
          "## Resultados (Δ, IC 90 %, IC 95 %; µg/m³ por día con polvo)", "",
          "| Variante | n alto / bajo | Δ [IC90] [IC95] | Réplicas válidas | Decisión |", "|---|---|---|---|---|"]
    for name, r in res.items():
        L.append(f"| {name} | {r['n'].get('high', 0)} / {r['n'].get('low', 0)} | {fmt(r)} | "
                 f"{r['valid_boot']} ({100 * r['valid_boot_frac']:.1f} %) | {r['decision']} |")
    L += ["", "## Nota sobre la sensibilidad «DIAPASON fiel»", "",
          "La variante excluye los días con PM10 < fondo del episodio, es decir, una selección hecha sobre "
          "la propia carga neta: solo quedan los días con carga ≥ 0. Esa selección puede desplazar Δ y "
          "afecta de forma desigual a los estratos (ver «Muestras PM10 < fondo» arriba, con más exclusiones "
          "en Montseny con f baja). Se informa como sensibilidad, no como estimador alternativo; no se "
          "interpreta como efecto ni como corrección del método. Los días excluidos no se ponen a cero.", "",
          "## Control", "",
          f"Puerta D superada: `e_q50_w31` congelada reproduce Δ = {GATE['delta']} e IC90 {list(GATE['ci90'])}.", "",
          "Días con SIN NAF presente y PM10 ausente (debe ser 0): "
          + ", ".join(f"{k} {v['sin_present_pm_missing']}" for k, v in audit.items()) + ".", ""]
    pathlib.Path(path).write_text("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(ROOT / "data/raw/querol"))
    ap.add_argument("--out", default=str(ROOT / "results/short_window"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--gate-only", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not selftest():
        sys.exit("Phase B failed: median test")
    start = START_COMMIT  # departure commit; HEAD moves once this analysis is committed
    for f, h in (("results/stage2/results.json", FROZEN_RESULTS_SHA), ("results/stage2/samples.csv", FROZEN_SAMPLES_SHA)):
        if sha256(ROOT / f) != h:
            sys.exit(f"Phase A failed: sha256 of {f} differs")
    s, audit = add_short_window(ar.build_samples(a.data), a.data)
    if any(v["sin_present_pm_missing"] for v in audit.values()):
        sys.exit("Unexpected days with SIN NAF present and PM10 missing: default A2 no longer holds")
    ok, g = gate(s, ROOT / "results/stage2/samples.csv")
    print("GATE D:", "OK" if ok else "FAIL", json.dumps(g, default=float))
    if not ok:
        sys.exit("Phase D failed: frozen contrast not reproduced")
    if a.gate_only:
        return
    res = {"principal": run_contrast(s, "e_short"), "diapason_fiel": run_contrast(s, "e_short_diapason")}
    for name, r in res.items():
        print(name, fmt(r), r["valid_boot"], r["decision"])
        if r["valid_boot_frac"] < MIN_VALID_BOOT_FRAC:
            sys.exit(f"Phase E stop: valid bootstrap fraction {r['valid_boot_frac']:.3f} < 0.90 in {name}")
    counts = strata_counts(s)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps({"variants": res, "strata_counts": counts, "gate_D": g}, indent=2, default=float))
    used = sorted(pathlib.Path(a.data).glob("*.xlsx"))
    prov = {"start_commit": start, "seed": ar.SEED, "n_boot": ar.N_BOOT, "sesoi": ar.SESOI,
            "script_sha256": sha256(__file__), "analysis_real_sha256": sha256(ROOT / "analysis_real.py"),
            "inputs_sha256": {p.name: sha256(p) for p in used},
            "frozen_inputs_sha256": {"results/stage2/results.json": FROZEN_RESULTS_SHA,
                                     "results/stage2/samples.csv": FROZEN_SAMPLES_SHA},
            "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__},
            "data_audit": audit}
    (out / "provenance.json").write_text(json.dumps(prov, indent=2))
    write_summary(out / "resumen.md", counts, res, audit)
    print("written", out)


if __name__ == "__main__":
    main()
