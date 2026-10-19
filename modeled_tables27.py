"""Stage 3, piece 4b: daily tables and contrasts for the preregistered 27-station sensitivity
(DECISIONES 2026-10-19). Per model: primary contrast and April-September contrast, with station fixed
effects, the same month-block draws as the main analysis, plus the 3-of-4 robustness criterion.
Tables are built in memory (no errors stored). analysis_modeled imports this module lazily inside main()."""
import numpy as np
import pandas as pd

import analysis_real as ar
import analysis_modeled as am
import modeled_loader as ml
import modeled_points27 as mp27
import modeled_sensitivities as sens
import stations27 as s27


def official_shares27():
    _, shares = s27.real_counts_and_shares()
    return shares


def build_tables27(shares=None):
    shares = shares or official_shares27()
    out = {}
    for model in ml.MODELS:
        pts = pd.read_parquet(mp27.OUT_DIR / f"points27_{model}.parquet")
        frames = []
        for label, *_ in s27.STATIONS27:
            d = sens.prep(pts[pts["station"] == label])
            thr = float(np.quantile(d["dust"].values, 1.0 - shares[label]))
            t = sens.build_station_marks(d, d["dust"].values > thr)
            t.insert(0, "station", label)
            t["thr"] = thr
            t["share_official"] = shares[label]
            frames.append(t)
        tab = pd.concat(frames).reset_index()
        tab.insert(0, "model", model)
        out[model] = tab
    return out


def run_27(tabs27, draws, log=print):
    per_model = {}
    for m in ml.MODELS:
        d = am.with_errors(tabs27[m])
        warm = d[d["month"].isin(list(ar.WARM_MONTHS))]
        r = {"primary": am.contrast(d, am.Y, draws), "warm_season": am.contrast(warm, am.Y, draws)}
        r["primary_and_warm_agree"] = bool(r["primary"]["decision"] == r["warm_season"]["decision"])
        per_model[m] = r
        log(f"  27 stations {m}: primary {r['primary']['decision']}, warm {r['warm_season']['decision']}")
    return {"n_stations": len(s27.STATIONS27), "models": per_model, "robustness": am.robustness(per_model)}
