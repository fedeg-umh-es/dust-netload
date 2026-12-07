"""Apply the DECISIONES row 61 MERRA-2 classification gate in Spain.

Run from the repository root with:
    python -m validation_external.calibrate_merra2_spain RAW_DIRECTORY OUTPUT_JSON
"""
import argparse
import json
from fractions import Fraction
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
import xarray as xr

import analysis_real as real
import modeled_loader as modeled
from modeled_tables import REAL


MONTHS = pd.period_range("2001-01", "2016-12", freq="M")
THRESHOLDS = np.arange(1, 101) / 2
GATE = Fraction(3, 5)
BOOK_SHA256 = "45ec917871e1ba046cce141c123d1d325c2474a154ac8afbcc0a0bdf22fe74eb"


def load_official_flags():
    regions = {sheet: real._read_region(modeled.LEGEND_XLSX, sheet)
               for sheet in sorted({sheet for sheet, _ in REAL.values()})}
    flags = {}
    for station, (sheet, label) in REAL.items():
        region = regions[sheet]
        pm = real._col(region, ("España EMEP", "España FR"), label)
        sin_naf = real._col(region, ("SIN NAF",), label)
        flags[station] = sin_naf.loc[pm.notna()].isna().loc["2001":"2016"]
    return flags


def daily_dust(path, month, coordinates):
    names = list(coordinates)
    target = {
        axis: xr.DataArray([coordinates[name][index] for name in names], dims="station")
        for index, axis in enumerate(("lat", "lon"))
    }
    expected = pd.date_range(month.start_time + pd.Timedelta(minutes=30),
                             periods=24 * month.days_in_month, freq="h")
    with xr.open_dataset(path) as dataset:
        if not pd.DatetimeIndex(dataset.time.values).equals(expected):
            raise ValueError(f"{path}: expected every UTC hour centred at :30")
        var = dataset["DUSMASS"]
        if var.attrs.get("units") != "kg m-3":
            raise ValueError(f"{path}: unexpected DUSMASS units")
        for axis in target:
            grid = dataset[axis].values
            if not np.all(np.diff(grid) > 0) or not np.all((grid[0] <= target[axis]) &
                                                         (target[axis] <= grid[-1])):
                raise ValueError(f"{path}: {axis} grid does not enclose all stations")
        grid_dust = var.values
        if not np.isfinite(grid_dust).all() or (grid_dust < 0).any():
            raise ValueError(f"{path}: invalid DUSMASS grid values")
        hourly = var.astype("float64").interp(target).transpose("time", "station").values
    if not np.isfinite(hourly).all():
        raise ValueError(f"{path}: invalid interpolated DUSMASS")
    daily = hourly.reshape(month.days_in_month, 24, len(names)).mean(axis=1) * 1e9
    return pd.DataFrame(daily, index=expected[::24].normalize(), columns=names)


def station_agreement(official, modelled):
    tp = int(np.count_nonzero(official & modelled))
    tn = int(np.count_nonzero(~official & ~modelled))
    fp = int(np.count_nonzero(~official & modelled))
    fn = int(np.count_nonzero(official & ~modelled))
    denominator = (tp + fp) * (fp + tn) + (tp + fn) * (fn + tn)
    if not denominator:
        raise ValueError("Undefined Cohen’s kappa")
    kappa = Fraction(2 * (tp * tn - fp * fn), denominator)
    return kappa, {"tp": tp, "tn": tn, "fp": fp, "fn": fn, "kappa": float(kappa)}


def calibrate(raw):
    book = modeled.LEGEND_XLSX
    if modeled.sha256(book) != BOOK_SHA256:
        raise ValueError(f"Unexpected Querol workbook: {book}")
    coordinates = modeled.read_stations()
    official_flags = load_official_flags()
    frames, hashes = [], {}
    for month in MONTHS:
        path = raw / f"dusmass_spain_{month.year:04d}{month.month:02d}.nc"
        frames.append(daily_dust(path, month, coordinates))
        hashes[path.name] = modeled.sha256(path)
    dust = pd.concat(frames, verify_integrity=True)
    station_days = {
        name: (official.to_numpy(), dust.loc[official.index, name].to_numpy())
        for name, official in official_flags.items()
    }

    grid = []
    best = None
    for threshold in THRESHOLDS:
        details = {}
        scores = []
        for name, (official, values) in station_days.items():
            score, details[name] = station_agreement(official, values > threshold)
            scores.append(score)
        mean = sum(scores) / len(scores)
        grid.append({"threshold_ug_m3": float(threshold), "mean_kappa": float(mean)})
        if best is None or mean > best[0]:
            best = mean, float(threshold), details

    score, threshold, details = best
    return {
        "decision_reference": "DECISIONES row 61, 2026-11-11",
        "scope": "Spain dust-day classification only, with no PM10 subtraction or Cyprus data",
        "merra2_product": "M2T1NXAER 5.12.4, DUSMASS",
        "period_utc": ["2001-01-01", "2016-12-31"],
        "querol_workbook_sha256": BOOK_SHA256,
        "code_sha256": {file.name: modeled.sha256(file) for file in (
            Path(__file__), Path(real.__file__), Path(modeled.__file__),
            Path(__file__).resolve().parents[1] / "modeled_tables.py"
        )},
        "versions": {"numpy": np.__version__, "pandas": pd.__version__, "xarray": xr.__version__},
        "monthly_inputs_sha256": hashes,
        "coordinates_lat_lon": coordinates,
        "gate_minimum_mean_kappa": float(GATE),
        "gate_passed": score >= GATE,
        "best_threshold_ug_m3": threshold,
        "best_at_grid_endpoint": threshold in (THRESHOLDS[0], THRESHOLDS[-1]),
        "best_mean_kappa": float(score),
        "best_threshold_stations": details,
        "threshold_grid": grid,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = calibrate(args.raw)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=args.output.parent, delete=False, encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
        temporary = Path(handle.name)
    temporary.replace(args.output)


if __name__ == "__main__":
    main()
