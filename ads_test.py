"""Smoke test: ADS credentials + size of one month of the European reanalysis."""
import hashlib
import pathlib
import time

import cdsapi

rc = pathlib.Path("~/.adsapirc").expanduser().read_text().splitlines()
cfg = dict(line.split(": ", 1) for line in rc if ": " in line)
client = cdsapi.Client(url=cfg["url"].strip(), key=cfg["key"].strip())

out = pathlib.Path("data/raw/ads_test")
requests = {
    "eac4_iberia_20190701.zip": ("cams-global-reanalysis-eac4", {
        "variable": ["particulate_matter_10um", "dust_aerosol_optical_depth_550nm"],
        "date": ["2019-07-01/2019-07-01"],
        "time": ["00:00", "03:00", "06:00", "09:00", "12:00", "15:00", "18:00", "21:00"],
        "area": [44, -10, 35, 5],
        "data_format": "netcdf_zip",
    }),
    "europe_dust_ensemble_201907.zip": ("cams-europe-air-quality-reanalyses", {
        "variable": ["dust"], "model": ["ensemble"], "level": ["0"],
        "type": ["validated_reanalysis"], "year": ["2019"], "month": ["07"],
    }),
}
for name, (dataset, req) in requests.items():
    t0 = time.time()
    target = out / name
    client.retrieve(dataset, req, str(target))
    digest = hashlib.sha256(target.read_bytes()).hexdigest()[:16]
    print(f"OK {name}: {target.stat().st_size / 1e6:.1f} MB, "
          f"{time.time() - t0:.0f} s, sha256 {digest}")
