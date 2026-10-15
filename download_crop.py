"""Download the CAMS European air-quality reanalysis (surface PM10 and PM10 dust) month by month,
crop it to the Iberian Peninsula, store UTC daily means as compressed NetCDF, log provenance
(sha256 of the raw zip and of the output) in a manifest, and delete the raw download.

Protocol: 'Protocolo: sesgo del descuento de polvo africano' v0.1 (validated 2026-10-15).
No bias is computed here: this script only acquires and reduces data.

Usage:
  python download_crop.py --check data/raw/ads_test/europe_dust_ensemble_201907.zip
  python download_crop.py                          # full run, resumable
  python download_crop.py --models emep --years 2018 --months 1
"""
import argparse
import calendar
import hashlib
import json
import logging
import pathlib
import shutil
import tempfile
import time
import zipfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import xarray as xr

DATASET = "cams-europe-air-quality-reanalyses"
MODELS = ("emep", "chimere", "silam", "lotos")
VARIABLES = ("particulate_matter_10um", "dust")
SHORT = {"particulate_matter_10um": "pm10", "dust": "dust"}
YEARS = tuple(range(2018, 2025))
LAT = (35.0, 44.5)
LON = (-10.0, 5.0)
ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "cams_eu_tmp"
OUT = ROOT / "data" / "derived" / "cams_eu_iberia_daily"
MANIFEST = OUT / "manifest.jsonl"
RETRY_WAIT_S = (60, 300, 900)

log = logging.getLogger("download_crop")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_client():
    import cdsapi
    rc = pathlib.Path("~/.adsapirc").expanduser().read_text().splitlines()
    cfg = dict(line.split(": ", 1) for line in rc if ": " in line)
    return cdsapi.Client(url=cfg["url"].strip(), key=cfg["key"].strip(), quiet=True, progress=False)


def _find(names, *prefixes):
    for n in names:
        if str(n).lower().startswith(prefixes):
            return n
    return None


def standardise(da, year=None, month=None):
    """Return DataArray with dims (time, lat, lon): lon in [-180, 180) ascending, lat ascending."""
    names = list(da.dims) + list(da.coords)
    ren = {}
    for target, prefixes in (("lat", ("lat",)), ("lon", ("lon",)), ("time", ("time", "valid_time"))):
        src = _find(names, *prefixes)
        if src is not None and src != target:
            ren[src] = target
    da = da.rename(ren)
    for d in list(da.dims):
        if d not in ("time", "lat", "lon"):
            if da.sizes[d] != 1:
                raise ValueError(f"unexpected non-singleton dimension {d}={da.sizes[d]}")
            da = da.squeeze(d, drop=True)
    if not np.issubdtype(da["time"].dtype, np.datetime64):
        # Fallback: hourly steps from the first hour of the requested month.
        if year is None:
            raise ValueError("time not decodable and no year/month given")
        n_expected = calendar.monthrange(year, month)[1] * 24
        if da.sizes["time"] != n_expected:
            raise ValueError(f"time not decodable and {da.sizes['time']} steps != {n_expected}")
        log.warning("time axis not decodable; assuming hourly steps from %04d-%02d-01T00", year, month)
        da = da.assign_coords(time=pd.date_range(f"{year}-{month:02d}-01", periods=n_expected, freq="h"))
    lon = da["lon"]
    if float(lon.max()) > 180:
        da = da.assign_coords(lon=((lon + 180) % 360) - 180)
    return da.sortby("lon").sortby("lat").transpose("time", "lat", "lon")


def reduce_zip(zip_path, year=None, month=None):
    """Open every NetCDF inside the zip, crop to Iberia, return UTC daily means."""
    with tempfile.TemporaryDirectory(dir=zip_path.parent) as tmp:
        with zipfile.ZipFile(zip_path) as zf:
            members = [m for m in zf.namelist() if m.endswith(".nc")]
            if not members:
                raise ValueError(f"no .nc inside {zip_path.name}: {zf.namelist()}")
            zf.extractall(tmp, members)
        parts, meta = [], {}
        for m in members:
            with xr.open_dataset(pathlib.Path(tmp) / m) as ds:
                cand = [v for v in ds.data_vars if ds[v].ndim >= 3]
                if len(cand) != 1:
                    raise ValueError(f"expected 1 gridded variable in {m}, found {cand}")
                raw = ds[cand[0]]
                meta = {"source_var": cand[0], "units": raw.attrs.get("units", ""),
                        "raw_dims": {str(k): int(v) for k, v in raw.sizes.items()}}
                da = standardise(raw.load(), year, month)
                parts.append(da.sel(lat=slice(*LAT), lon=slice(*LON)))
        da = xr.concat(parts, dim="time").sortby("time") if len(parts) > 1 else parts[0]
        n_hours = da.sizes["time"]
        daily = da.resample(time="1D").mean(skipna=True)
        counts = da["time"].resample(time="1D").count()
        daily = daily.where(counts >= 18)  # require >= 18 of 24 hourly values
        meta.update({"hours": int(n_hours), "days": int(daily.sizes["time"]),
                     "grid": [int(daily.sizes["lat"]), int(daily.sizes["lon"])]})
        return daily.astype("float32"), meta


def write_daily(daily, path, attrs):
    daily = daily.rename(attrs["short"])
    daily.attrs.update({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in attrs.items()})
    tmp = path.with_suffix(".nc.part")
    daily.to_netcdf(tmp, encoding={attrs["short"]: {"zlib": True, "complevel": 4}})
    tmp.replace(path)


def done_keys():
    if not MANIFEST.exists():
        return set()
    keys = set()
    for line in MANIFEST.read_text().splitlines():
        rec = json.loads(line)
        if pathlib.Path(rec["out_path"]).exists():
            keys.add((rec["model"], rec["variable"], rec["year"], rec["month"]))
    return keys


def retrieve(client, model, variable, year, month, target):
    req = {"variable": [variable], "model": [model], "level": ["0"],
           "type": ["validated_reanalysis"], "year": [str(year)], "month": [f"{month:02d}"]}
    for attempt, wait in enumerate((0,) + RETRY_WAIT_S):
        if wait:
            log.warning("retry %d in %d s", attempt, wait)
            time.sleep(wait)
        try:
            client.retrieve(DATASET, req, str(target))
            return req
        except Exception as exc:  # network/queue errors from the data store
            log.error("download failed (%s %s %d-%02d): %s", model, variable, year, month, exc)
    raise RuntimeError("download failed after retries")


def check(zip_path):
    daily, meta = reduce_zip(pathlib.Path(zip_path), 2019, 7)
    vals = daily.values
    print("source variable :", meta["source_var"], "| units:", meta["units"])
    print("raw dims        :", meta["raw_dims"])
    print("hours / days    :", meta["hours"], "/", meta["days"])
    print("Iberia grid     :", meta["grid"], "lat", float(daily.lat.min()), "->", float(daily.lat.max()),
          "| lon", float(daily.lon.min()), "->", float(daily.lon.max()))
    print("first/last day  :", str(daily.time.values[0])[:10], str(daily.time.values[-1])[:10])
    print("NaN fraction    :", round(float(np.isnan(vals).mean()), 4))
    print("CHECK OK")


def run(models, variables, years, months):
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    free_gb = shutil.disk_usage(RAW).free / 1e9
    if free_gb < 5:
        raise SystemExit(f"only {free_gb:.1f} GB free; need >= 5 GB for one raw file plus extraction")
    client = make_client()
    todo = [(m, v, y, mo) for m in models for v in variables for y in years for mo in months]
    skip = done_keys()
    failures = []
    for i, (m, v, y, mo) in enumerate(todo, 1):
        if (m, v, y, mo) in skip:
            continue
        out_path = OUT / m / f"{m}_{SHORT[v]}_{y}{mo:02d}_iberia_daily.nc"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        raw_zip = RAW / f"{m}_{SHORT[v]}_{y}{mo:02d}.zip"
        t0 = time.time()
        try:
            req = retrieve(client, m, v, y, mo, raw_zip)
            raw_sha, raw_bytes = sha256(raw_zip), raw_zip.stat().st_size
            daily, meta = reduce_zip(raw_zip, y, mo)
            attrs = {"short": SHORT[v], "dataset": DATASET, "model": m, "variable": v,
                     "request": req, "raw_sha256": raw_sha, "crop_lat": list(LAT), "crop_lon": list(LON),
                     "daily_mean": "UTC days, >=18 hourly values", "units": meta["units"],
                     "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            write_daily(daily, out_path, attrs)
            rec = {"model": m, "variable": v, "year": y, "month": mo, "raw_bytes": raw_bytes,
                   "raw_sha256": raw_sha, "out_path": str(out_path), "out_sha256": sha256(out_path),
                   **{k: meta[k] for k in ("source_var", "units", "hours", "days", "grid")},
                   "seconds": round(time.time() - t0), "utc": attrs["created_utc"]}
            with MANIFEST.open("a") as fh:
                fh.write(json.dumps(rec) + "\n")
            log.info("[%d/%d] OK %s %s %d-%02d  %.0f MB  %d s", i, len(todo), m, SHORT[v], y, mo,
                     raw_bytes / 1e6, rec["seconds"])
        except Exception as exc:
            failures.append((m, v, y, mo))
            log.error("[%d/%d] FAILED %s %s %d-%02d: %s", i, len(todo), m, SHORT[v], y, mo, exc)
        finally:
            raw_zip.unlink(missing_ok=True)
    log.info("finished: %d requested, %d failed %s", len(todo), len(failures), failures)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", metavar="ZIP", help="process an already downloaded zip and print a summary")
    ap.add_argument("--models", nargs="+", default=list(MODELS))
    ap.add_argument("--variables", nargs="+", default=list(VARIABLES))
    ap.add_argument("--years", nargs="+", type=int, default=list(YEARS))
    ap.add_argument("--months", nargs="+", type=int, default=list(range(1, 13)))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.check:
        check(args.check)
    else:
        run(args.models, args.variables, args.years, args.months)


if __name__ == "__main__":
    main()
