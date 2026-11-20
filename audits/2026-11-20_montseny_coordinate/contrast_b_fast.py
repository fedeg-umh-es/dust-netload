"""Exploratory primary CAMS contrast with only Montseny moved to B."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
import analysis_modeled as am
import modeled_loader as ml
import modeled_tables as mt


def verified(path, expected, digests):
    value = ml.sha256(path)
    if expected is not None and value != expected:
        raise ValueError(f"Hash mismatch: {path}")
    digests[str(path.relative_to(ROOT))] = value
    return path


def primary_contrast(df, ycol, draws):
    """Apply the frozen month draws to sufficient statistics for station FE OLS."""
    sub = df[df.stratum.isin(["high", "low"])].dropna(subset=[ycol])
    assert np.isfinite(sub[ycol]).all()
    stations = sorted(df.station.unique())
    index = pd.MultiIndex.from_product([am.BLOCKS, stations, ["low", "high"]],
                                      names=["block", "station", "stratum"])
    stats = sub.groupby(["block", "station", "stratum"])[ycol].agg(["size", "sum"])
    assert stats.index.isin(index).all()
    arrays = stats.reindex(index, fill_value=0).to_numpy().reshape(len(am.BLOCKS), len(stations), 2, 2)
    multiplicity = np.array([np.bincount(row, minlength=len(am.BLOCKS)) for row in draws])
    by_run = (multiplicity @ arrays.reshape(len(am.BLOCKS), -1)).reshape(-1, len(stations), 2, 2)
    low_n, high_n = by_run[:, :, 0, 0], by_run[:, :, 1, 0]
    low_sum, high_sum = by_run[:, :, 0, 1], by_run[:, :, 1, 1]
    total = low_n + high_n
    safe_total = np.where(total > 0, total, 1)
    numer = ((low_n * high_sum - high_n * low_sum) / safe_total).sum(axis=1)
    denom = (low_n * high_n / safe_total).sum(axis=1)
    boot = numer[denom > 0] / denom[denom > 0]
    est = float(am.ar.delta_fe(df, ycol))
    n = {k: int(v) for k, v in sub.groupby("stratum").size().items()}
    base = {"y": ycol, "month_fe": False, "n": n, "delta": est, "valid_boot": len(boot)}
    assert np.isfinite(est) and len(boot) >= am.MIN_VALID_SHARE * len(draws)
    ci90 = np.percentile(boot, [5, 95]).tolist()
    ci95 = np.percentile(boot, [2.5, 97.5]).tolist()
    return {**base, "ci90": ci90, "ci95": ci95, "decision": am.ar.decide(est, ci95, ci90)}


def run(model, table_path, csv_path, primary, draws):
    tab = pd.read_parquet(table_path)
    mask = tab.station.eq("Montseny")
    old = tab.loc[mask]
    assert tab.station.nunique() == 7 and len(old) == ml.N_DAYS
    daily = pd.read_csv(csv_path, header=[0, 1], index_col=0,
                        parse_dates=True, float_precision="round_trip")
    assert daily.index.equals(pd.DatetimeIndex(old.date))
    for var, col in (("pm10", "pm"), ("dust", "D")):
        assert np.array_equal(daily[("A", var)].to_numpy(), old[col].to_numpy())
    b = daily["B"].reset_index()
    b["dust_gt_pm10"] = b["dust"] > b["pm10"] + ml.TOL
    share, = old.share_official.unique()
    rebuilt = mt.build_station(b, share).rename_axis("date").reset_index()
    rebuilt.insert(0, "station", "Montseny")
    rebuilt.insert(0, "model", model)
    rebuilt = rebuilt[tab.columns]
    rebuilt.index = old.index
    changed = pd.concat([tab.loc[~mask], rebuilt]).sort_index()
    pd.testing.assert_frame_equal(changed.loc[~mask], tab.loc[~mask], check_exact=True)
    a_result = primary_contrast(am.with_errors(tab), am.Y, draws)
    expected = json.loads(json.dumps(a_result))
    for key in ("delta", "ci90", "ci95"):
        np.testing.assert_allclose(expected[key], primary[key], rtol=0, atol=1e-12)
    for key in ("n", "decision", "valid_boot", "y", "month_fe"):
        assert expected[key] == primary[key], (model, key)
    print(f"{model}: A control passed; running B", flush=True)
    b_result = primary_contrast(am.with_errors(changed), am.Y, draws)
    return model, {"A_frozen": primary, "A_reproduced": a_result, "B": b_result,
                   "delta_B_minus_A": b_result["delta"] - primary["delta"],
                   "Montseny_official_share": float(share),
                   "Montseny_threshold_A": float(old.thr.iloc[0]),
                   "Montseny_threshold_B": float(rebuilt.thr.iloc[0])}


def main():
    digests = {}
    frozen = json.loads(verified(ROOT / "results/stage3/results.json",
        "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf", digests).read_text())
    prov = frozen["provenance"]
    tables = json.loads(verified(ml.OUT_DIR / "day_tables_provenance.json",
        prov["day_tables_provenance_sha256"], digests).read_text())
    points = json.loads(verified(ml.OUT_DIR / "points_provenance.json",
        tables["points_provenance_sha256"], digests).read_text())
    for name, digest in (("analysis_modeled.py", prov["code_sha256"]),
                         ("analysis_real.py", prov["analysis_real_sha256"]),
                         ("modeled_tables.py", tables["code_sha256"]),
                         ("modeled_loader.py", points["code_sha256"])):
        verified(ROOT / name, digest, digests)
    assert len(am.BLOCKS) == prov["n_blocks"]
    assert am.MIN_VALID_SHARE == prov["min_valid_share"]
    draws = am.make_draws(prov["n_boot"], prov["seed"])
    tasks = []
    for model in ml.MODELS:
        name = f"day_table_{model}.parquet"
        table = verified(ml.OUT_DIR / name, tables["outputs"][name], digests)
        daily = verified(OUT / f"exact_{model}_daily.csv", None, digests)
        tasks.append((model, table, daily, frozen["models"][model]["primary"], draws))
    with (OUT / "contrast_b_fast_inputs.sha256").open("x") as file:
        for name, digest in digests.items():
            print(f"{digest}  {name}", file=file)
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = dict(f.result() for f in [pool.submit(run, *task) for task in tasks])
    output = {"coordinates_B": [41.766667, 2.35],
              "bootstrap": {k: prov[k] for k in ("n_boot", "seed", "n_blocks", "min_valid_share")},
              "versions": {"numpy": np.__version__, "pandas": pd.__version__}, "models": results,
              "robustness_A": am.robustness({m: {"primary": r["A_frozen"]} for m, r in results.items()}),
              "robustness_B": am.robustness({m: {"primary": r["B"]} for m, r in results.items()})}
    with (OUT / "contrast_b_results.json").open("x") as file:
        json.dump(output, file, indent=2, allow_nan=False)
    for model, result in results.items():
        print(model, json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
