"""Stage 3 point loader for the modeled world (protocol v1.0 + clarifications of 2026-10-19).

Reads the daily CAMS regional reanalysis crops listed in the manifest, rounds lat/lon to
4 decimals (LOTOS and SILAM store float32 coordinates), interpolates PM10 and dust
bilinearly to the exact station coordinates (Legend sheet of the Querol supplementary
workbook) and writes one parquet per model. It computes no bias, no error and no Delta.
"""
import hashlib
import json
import pathlib
import re
import unicodedata

import numpy as np
import pandas as pd
import scipy
import xarray as xr

ROOT = pathlib.Path(__file__).resolve().parent
MANIFEST = ROOT / "data/derived/cams_eu_iberia_daily/manifest.jsonl"
LEGEND_XLSX = ROOT / "data/raw/querol/Supplementary net dust contributions Spain.xlsx"
OUT_DIR = ROOT / "data/derived/cams_points"
MODELS = ("emep", "chimere", "silam", "lotos")
VARS = ("pm10", "dust")   # manifest "source_var" equals the variable name inside each file
TOL = 0.01                # ug/m3, tolerance for the dust > PM10 flag
N_DAYS = 2557             # 2018-01-01 .. 2024-12-31
STATIONS = {              # accent-stripped lower-case Legend name -> label
    "viznar": "Viznar",
    "alcornocales": "Alcornocales",
    "nijar": "Nijar",
    "zarra": "Zarra",
    "el pinos": "El Pinos",
    "montseny (la castanya)": "Montseny",
    "montsec (oam)": "Montsec",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def _dms(s):
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(s))]
    d, m, sec = (nums + [0.0, 0.0, 0.0])[:3]
    hem = re.findall(r"[NSEW]", str(s).upper())
    sign = -1.0 if hem and hem[-1] == "W" else 1.0
    return sign * (d + m / 60.0 + sec / 3600.0)


def read_stations():
    leg = pd.read_excel(LEGEND_XLSX, sheet_name="Legend", header=None)
    st = {}
    for _, r in leg.iterrows():
        key = _norm(r[0])
        if key in STATIONS and pd.notna(r[1]):
            st[STATIONS[key]] = (_dms(r[2]), _dms(r[3]))
    missing = set(STATIONS.values()) - set(st)
    assert not missing, f"stations missing in Legend: {missing}"
    return st


def load_index():
    rows = [json.loads(line) for line in open(MANIFEST)]
    idx = {(r["model"], r["source_var"], r["year"], r["month"]): pathlib.Path(r["out_path"])
           for r in rows}
    assert len(idx) == len(rows) == 672, (len(idx), len(rows))
    return rows, idx


def _open(path):
    ds = xr.open_dataset(path)
    ds = ds.assign_coords(lat=np.round(ds["lat"].values, 4), lon=np.round(ds["lon"].values, 4))
    assert ds.indexes["lat"].is_monotonic_increasing and ds.indexes["lon"].is_monotonic_increasing
    return ds


def point_series(path, var, st):
    names = list(st)
    ds = _open(path)
    da = ds[var].astype("float64").load()
    out = da.interp(
        lat=xr.DataArray([st[n][0] for n in names], dims="station"),
        lon=xr.DataArray([st[n][1] for n in names], dims="station"),
        method="linear",
    ).transpose("time", "station")
    vals = out.values
    assert not np.isnan(vals).any(), f"NaN after interpolation in {path}"
    t = pd.DatetimeIndex(ds["time"].values).normalize()
    ds.close()
    return pd.DataFrame(vals, index=t, columns=names)


def build_model(model, idx, st):
    months = sorted({(y, mo) for (m, v, y, mo) in idx if m == model})
    frames = []
    for y, mo in months:
        pm = point_series(idx[(model, "pm10", y, mo)], "pm10", st)
        du = point_series(idx[(model, "dust", y, mo)], "dust", st)
        assert pm.index.equals(du.index), (model, y, mo)
        long = pd.concat({"pm10": pm.stack(), "dust": du.stack()}, axis=1)
        long.index.names = ["date", "station"]
        frames.append(long.reset_index())
    df = pd.concat(frames, ignore_index=True)
    df.insert(0, "model", model)
    df["dust_gt_pm10"] = df["dust"] > df["pm10"] + TOL
    return df.sort_values(["station", "date"]).reset_index(drop=True)


def main():
    st = read_stations()
    _, idx = load_index()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prov = {
        "manifest_sha256": sha256(MANIFEST),
        "code_sha256": sha256(pathlib.Path(__file__)),
        "stations_lat_lon": {n: [round(a, 4), round(b, 4)] for n, (a, b) in st.items()},
        "tol_dust_gt_pm10": TOL,
        "versions": {"numpy": np.__version__, "pandas": pd.__version__,
                     "xarray": xr.__version__, "scipy": scipy.__version__},
        "outputs": {},
    }
    for model in MODELS:
        df = build_model(model, idx, st)
        out = OUT_DIR / f"points_{model}.parquet"
        df.to_parquet(out, index=False)
        prov["outputs"][out.name] = sha256(out)
        print(model, len(df), "rows")
    with open(OUT_DIR / "points_provenance.json", "w") as f:
        json.dump(prov, f, indent=2)


if __name__ == "__main__":
    main()
