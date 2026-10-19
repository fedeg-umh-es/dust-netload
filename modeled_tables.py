"""Stage 3, piece 1: daily tables for the modeled world. Computes NO error, bias or Delta.

For every (model, station): a threshold on the model's daily dust, calibrated so that the share of
dust days equals the station's official share of 2001-2016 (protocol v1.0, "Definiciones"), gives the
dust-day mark. f, episodes, background of the non-dust days and net load use the definitions of
analysis_real.station_series, applied to model data.
Column "dust" is the boolean dust-day mark (same name as in station_series); column "D" is the
dust concentration of the model, and "pm" is the model PM10.
"""
import json
import pathlib

import numpy as np
import pandas as pd

import analysis_real as ar
import modeled_loader as ml

OUT_DIR = ml.OUT_DIR
REAL = {  # label -> (sheet of the Querol workbook, name accepted by analysis_real._col)
    "Viznar": ("SE Iberia", "Viznar"),
    "Alcornocales": ("SE Iberia", "Alcornocales"),
    "Nijar": ("SE Iberia", "Nijar"),
    "Zarra": ("E Iberia", "Zarra"),
    "El Pinos": ("E Iberia", "El Pinos"),
    "Montseny": ("NE Iberia", "Montseny"),
    "Montsec": ("NE Iberia", "Montsec"),
}


def real_series():
    regions, out = {}, {}
    for label, (sheet, name) in REAL.items():
        if sheet not in regions:
            regions[sheet] = ar._read_region(ml.LEGEND_XLSX, sheet)
        out[label] = ar.station_series(regions[sheet], name)
    return out


def official_shares(real):
    return {k: float(t["dust"].sum() / t["valid"].sum()) for k, t in real.items()}


def derive(t):
    """Copy of the derivations of analysis_real.station_series (f, episode, net loads).
    t needs columns pm, sin, valid, dust and a daily DatetimeIndex."""
    t = t.copy()
    v = t["valid"].astype(float).rolling(ar.WINDOW, center=True, min_periods=1).sum()
    d = t["dust"].astype(float).rolling(ar.WINDOW, center=True, min_periods=1).sum()
    t["f"] = np.where(v >= ar.MIN_VALID_F, d / v.replace(0, np.nan), np.nan)
    t["episode"] = (t["dust"] != t["dust"].shift()).cumsum()
    for q in (ar.Q_PRIMARY,) + ar.Q_SECONDARY:
        bg = t["sin"].rolling(ar.WINDOW, center=True, min_periods=ar.MIN_ND).quantile(q)
        t[f"net_q{int(q * 100)}_w{ar.WINDOW}"] = np.where(t["dust"], t["pm"] - bg, np.nan)
    bg7 = t["sin"].rolling(ar.WINDOW_SENS, center=True, min_periods=ar.MIN_ND_SENS).quantile(ar.Q_PRIMARY)
    t[f"net_q{int(ar.Q_PRIMARY * 100)}_w{ar.WINDOW_SENS}"] = np.where(t["dust"], t["pm"] - bg7, np.nan)
    return t


def build_station(pts, share):
    d = pts.sort_values("date").reset_index(drop=True)
    thr = float(np.quantile(d["dust"].values, 1.0 - share))
    mark = d["dust"].values > thr
    t = pd.DataFrame({"pm": d["pm10"].values, "valid": True, "dust": mark},
                     index=pd.DatetimeIndex(d["date"]))
    t["sin"] = t["pm"].where(~t["dust"])
    t = derive(t)
    t["D"] = d["dust"].values
    t["dust_gt_pm10"] = d["dust_gt_pm10"].values
    t["thr"] = thr
    t["share_official"] = share
    t["month"] = t.index.month
    t["block"] = t.index.strftime("%Y-%m")
    f = t["f"]
    t["stratum"] = np.select([f >= ar.F_HIGH, f <= ar.F_LOW], ["high", "low"], "mid")
    t["stratum"] = t["stratum"].where(f.notna(), None)
    return t


def main():
    real = real_series()
    share = official_shares(real)
    prov = {"code_sha256": ml.sha256(pathlib.Path(__file__)),
            "analysis_real_sha256": ml.sha256(pathlib.Path(ar.__file__)),
            "points_provenance_sha256": ml.sha256(OUT_DIR / "points_provenance.json"),
            "official_share": {k: round(v, 5) for k, v in share.items()},
            "thresholds": {}, "outputs": {}}
    for model in ml.MODELS:
        pts = pd.read_parquet(OUT_DIR / f"points_{model}.parquet")
        frames = []
        for st in REAL:
            t = build_station(pts[pts["station"] == st], share[st])
            prov["thresholds"][f"{model}/{st}"] = round(float(t["thr"].iloc[0]), 4)
            t.index.name = "date"
            t = t.reset_index()
            t.insert(0, "station", st)
            t.insert(0, "model", model)
            frames.append(t)
        out = OUT_DIR / f"day_table_{model}.parquet"
        pd.concat(frames, ignore_index=True).to_parquet(out, index=False)
        prov["outputs"][out.name] = ml.sha256(out)
        print(model, "written")
    with open(OUT_DIR / "day_tables_provenance.json", "w") as fh:
        json.dump(prov, fh, indent=2)


if __name__ == "__main__":
    main()
