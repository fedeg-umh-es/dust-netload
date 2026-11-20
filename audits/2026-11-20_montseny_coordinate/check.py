"""Read-only extraction, with an exact reproduction gate before point B."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
import modeled_loader as ml

A = (41.76, 2.5833)
B = (41.766667, 2.35)
hashes = (OUT / "inputs.sha256").open("w", encoding="utf-8")


def verify(path, expected=None):
    actual = ml.sha256(path)
    print(f"{actual}  {path.relative_to(ROOT)}", file=hashes, flush=True)
    if expected is not None and actual != expected:
        raise SystemExit(f"SHA-256 mismatch: {path}")


def metadata(path, expected=None):
    verify(path, expected)
    return json.loads(path.read_text())


def extract(model, point, index):
    return ml.build_model(model, index, {"Montseny": point}).set_index("date")


def bounds(axis, target):
    i = int(np.searchsorted(axis, target))
    return tuple(float(v) for v in axis[i-1:i+1])


stage = metadata(ROOT / "results/stage3/results.json",
                 "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf")
days = metadata(ml.OUT_DIR / "day_tables_provenance.json",
                stage["provenance"]["day_tables_provenance_sha256"])
points = metadata(ml.OUT_DIR / "points_provenance.json", days["points_provenance_sha256"])
verify(ROOT / "modeled_loader.py", points["code_sha256"])
verify(ml.MANIFEST, points["manifest_sha256"])
assert tuple(points["stations_lat_lon"]["Montseny"]) == A
rows, index = ml.load_index()
for row in rows:
    verify(Path(row["out_path"]), row["out_sha256"])
print(f"Verified {len(rows)} monthly NetCDF source hashes.")
a = {}
passed = True
for model in ml.MODELS:
    point_file = ml.OUT_DIR / f"points_{model}.parquet"
    day_file = ml.OUT_DIR / f"day_table_{model}.parquet"
    verify(point_file, points["outputs"][point_file.name])
    verify(day_file, days["outputs"][day_file.name])
    saved = pd.read_parquet(point_file).query("station == 'Montseny'").set_index("date").sort_index()
    used = pd.read_parquet(day_file).query("station == 'Montseny'").set_index("date").sort_index()
    a[model] = actual = extract(model, A, index)
    assert actual.index.equals(saved.index) and saved.index.equals(used.index)
    for var, daily_col in (("pm10", "pm"), ("dust", "D")):
        assert np.array_equal(saved[var], used[daily_col])
        diff = actual[var] - used[daily_col]
        n = int(diff.ne(0).sum())
        passed &= n == 0
        print(f"{model} {var}: {len(diff)} days, {n} unequal, max |A-frozen|={diff.abs().max():.12g}")
if not passed:
    raise SystemExit("STOP: A does not exactly reproduce stage 3. B was not extracted.")

for model in ml.MODELS:
    b = extract(model, B, index)
    assert b.index.equals(a[model].index)
    for var in ml.VARS:
        cells = set()
        for (m, v, _, _), path in index.items():
            if (m, v) == (model, var):
                with ml._open(path) as ds:
                    cells.add(tuple((bounds(ds.lat.values, lat), bounds(ds.lon.values, lon))
                                    for lat, lon in (A, B)))
        print(model, var, "A/B brackets (latitude, longitude):", sorted(cells))
        x, y = a[model][var], b[var]
        print(f"  mean B-A={(y-x).mean():.12g}, max |B-A|={(y-x).abs().max():.12g}, "
              f"Pearson r={x.corr(y):.12g}")
    print(model, "dust > PM10 + 0.01, A/B:",
          int(a[model].dust_gt_pm10.sum()), int(b.dust_gt_pm10.sum()))
    pd.concat({"A": a[model][["pm10", "dust"]], "B": b[["pm10", "dust"]]},
              axis=1).to_csv(OUT / f"{model}_daily.csv")
