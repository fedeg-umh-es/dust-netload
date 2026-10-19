"""Stage 3, piece 4a: bilinear point series (PM10 and dust) for the 27 stations, one parquet per model.
Same method as modeled_loader (coordinates rounded to 4 decimals, bilinear interpolation). Computes no error."""
import json
import pathlib

import numpy as np
import pandas as pd
import scipy
import xarray as xr

import modeled_loader as ml
import stations27 as s27

OUT_DIR = ml.ROOT / "data/derived/cams_points27"


def main():
    st = s27.read_stations27()
    counts, shares = s27.real_counts_and_shares()
    _, idx = ml.load_index()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prov = {"manifest_sha256": ml.sha256(ml.MANIFEST),
            "code_sha256": {"modeled_points27.py": ml.sha256(pathlib.Path(__file__)),
                            "stations27.py": ml.sha256(ml.ROOT / "stations27.py"),
                            "modeled_loader.py": ml.sha256(ml.ROOT / "modeled_loader.py")},
            "stations_lat_lon": {n: [round(a, 4), round(b, 4)] for n, (a, b) in st.items()},
            "official_counts_valid_dust": {k: list(v) for k, v in counts.items()},
            "official_share": {k: round(v, 5) for k, v in shares.items()},
            "versions": {"numpy": np.__version__, "pandas": pd.__version__,
                         "xarray": xr.__version__, "scipy": scipy.__version__},
            "outputs": {}}
    for model in ml.MODELS:
        df = ml.build_model(model, idx, st)
        out = OUT_DIR / f"points27_{model}.parquet"
        df.to_parquet(out, index=False)
        prov["outputs"][out.name] = ml.sha256(out)
        print(model, len(df), "rows")
    with open(OUT_DIR / "points27_provenance.json", "w") as fh:
        json.dump(prov, fh, indent=2)


if __name__ == "__main__":
    main()
