"""C4 v0.6. Default: identity check. --scenarios additionally computes A and gated B.

Run with .venv/bin/python analysis_c4.py --out <new output directory>.
--amended-period applies the B date exclusions under DECISIONES row 69.
All stations undergo the identity check before any scenario is evaluated.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

import analysis_real as ar
from validation_external.pipeline import netload

ROOT = Path(__file__).resolve().parent
BOOK = "data/raw/querol/Supplementary net dust contributions Spain.xlsx"
RESULTS = "results/stage2/results.json"
EXPECTED = {
    BOOK: "45ec917871e1ba046cce141c123d1d325c2474a154ac8afbcc0a0bdf22fe74eb",
    RESULTS: "128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2",
    "notas/aclaracion_C4_v0.6.md": "e81b6d4bf988e2095f54e060dd8ee6ddf5826905789e5fc0d2fb0465ee635178",
    "analysis_real.py": "e995dd3f97045e77acad080c181030023dbf9a9ec53c1504182ea1b4e2d7f4c2",
    "validation_external/pipeline.py": "b3c3ed4ef1ca849b1363b547f9c7c7245f36e3c9a5397735fb36df8717aa0324",
}
SHEETS = {
    "SE Iberia": {"Víznar": "Viznar PM10", "Níjar": "Níjar", "Alcornocales": "Alcornocales"},
    "E Iberia": {"Zarra": "Zarra PM10", "El Pinós": "El Pinós PM10"},
}
PERIOD = pd.date_range("2001-01-01", "2016-12-31", freq="D")
RESTRICTED_STATIONS = {"Víznar", "Níjar", "Zarra"}


def identity_period(daily, station, amended):
    """Select target dates after windows were built on the original calendar."""
    if amended and station in RESTRICTED_STATIONS:
        return daily.loc[~daily.index.year.isin([2004, 2005, 2006])]
    return daily


def load_station(region, name):
    # Compute both moving windows on the whole sheet before selecting target dates.
    daily = ar.station_series(region, name)[["pm", "dust", "f"]].copy()
    daily["published"] = region[("Net dust load", name)]
    _, daily["rebuilt"] = netload(daily.pm, daily.dust, clip=True)
    daily = daily.reindex(PERIOD)
    daily["dust"] = daily.dust.eq(True)
    return daily


def identity(daily):
    dust = daily.loc[daily.dust, ["published", "rebuilt"]].copy()
    comparable = dust.notna().all(axis=1)
    diff = (dust.published - dust.rebuilt).abs()
    same = comparable & diff.le(1e-6)
    n, hits = int(comparable.sum()), int(same.sum())
    return {
        "dust": len(dust), "comparable": n, "identical": hits, "different": n - hits,
        "missing_published": int(dust.published.isna().sum()),
        "missing_rebuilt": int(dust.rebuilt.isna().sum()),
        "pass_B": n > 0 and 10 * hits >= 9 * n,
    }, dust.loc[~same].assign(abs_diff=diff)


def scenarios(daily, passed, frozen, b_daily=None):
    if b_daily is None:
        b_daily = daily
    eligible = daily.loc[daily.pm.notna() & daily.f.notna()]
    high = eligible.dust & eligible.f.ge(ar.F_HIGH)
    share = float(high.mean()) if len(high) else None
    a = {"calendar_days": len(daily), "pm_valid": int(daily.pm.notna().sum()),
         "eligible": len(eligible), "high": int(high.sum()),
         "N_high": None if share is None else 365 * share,
         "scenarios": [{"delta": d, "annual_change": None if share is None else -d * share}
                       for d in frozen["primary"]["ci90"]]}
    a["years"] = []
    for year, calendar in daily.groupby(daily.index.year):
        valid = calendar.pm.notna()
        calculable = valid & calendar.f.notna()
        a["years"].append({"year": int(year), "calendar_days": len(calendar),
                           "pm_valid": int(valid.sum()), "f_calculable": int(calculable.sum()),
                           "coverage": float(calculable.mean()),
                           "high": int((calculable & calendar.dust & calendar.f.ge(ar.F_HIGH)).sum())})
    if not passed:
        return {"A": a, "B": {"status": "identity_gate_failed"}}
    eligible = b_daily.loc[b_daily.pm.notna() & b_daily.f.notna()]
    high = eligible.dust & eligible.f.ge(ar.F_HIGH)
    base = eligible.published.where(eligible.dust, 0.0).dropna()
    pm = eligible.pm.loc[base.index]
    reference = base.clip(upper=pm).clip(lower=0)
    ref_above = (pm - reference).gt(45)
    b = {"status": "computed", "eligible": len(base), "calendar_days": len(b_daily),
         "coverage": len(base) / len(b_daily),
         "missing_dust_discount": int((eligible.dust & eligible.published.isna()).sum()),
         "reference_exceedances": int(ref_above.sum()),
         "clipped_reference": int((base != reference).sum()), "scenarios": []}
    for d in frozen["secondary"]["q40"]["ci90"]:
        shifted = base.where(~high.loc[base.index], base - d).clip(upper=pm).clip(lower=0)
        changes = (pm - shifted).gt(45).astype(int) - ref_above.astype(int)
        years = []
        for year, calendar in b_daily.groupby(b_daily.index.year):
            obs = changes.loc[changes.index.year == year]
            complete = 10 * len(obs) >= 9 * len(calendar)
            years.append({"year": int(year), "eligible": len(obs), "calendar_days": len(calendar),
                          "coverage": len(obs) / len(calendar),
                          "pm_valid": int(calendar.pm.notna().sum()),
                          "f_calculable": int((calendar.pm.notna() & calendar.f.notna()).sum()),
                          "observed_change": int(obs.sum()),
                          "complete": complete, "change": int(obs.sum()) if complete else None})
        qualified = [y["change"] for y in years if y["complete"]]
        total = int(changes.sum())
        b["scenarios"].append({
            "delta": d, "change": total, "per_365": 365 * total / len(base) if len(base) else None,
            "increase": max((v for v in qualified if v > 0), default=None),
            "reduction": min((v for v in qualified if v < 0), default=None), "years": years,
        })
    return {"A": a, "B": b}


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True,
                        help="new directory in results/c4 or outside repository")
    parser.add_argument("--scenarios", action="store_true")
    parser.add_argument("--amended-period", action="store_true",
                        help="apply row-69 B date exclusions to identity and scenarios; A stays 2001-2016")
    args = parser.parse_args()
    out = args.out.resolve()
    if out.exists() or (out.is_relative_to(ROOT) and
                        not out.is_relative_to(ROOT / "results/c4")):
        parser.error("select a new directory in results/c4 or outside the repository")
    for name, expected in EXPECTED.items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Input hash mismatch: {name}")
    stations, checks, exceptions = {}, {}, []
    for sheet, mapping in SHEETS.items():
        region = ar._read_region(ROOT / BOOK, sheet)
        for station, name in mapping.items():
            stations[station] = load_station(region, name)
            target = identity_period(stations[station], station, args.amended_period)
            checks[station], detail = identity(target)
            exceptions.append(detail.assign(station=station))
    out.mkdir(parents=True)
    table = pd.DataFrame.from_dict(checks, orient="index").rename_axis("station")
    table.to_csv(out / "identity.csv")
    pd.concat(exceptions).to_csv(out / "identity_exceptions.csv", index_label="date")
    print(table.to_string())
    write_json(out / "provenance.json", {"inputs_sha256": EXPECTED, "rule_commit": "005da88",
               "source_commit": subprocess.check_output(
                   ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
               "amendment_decisiones_row": 69 if args.amended_period else None,
               "A_target_period": "2001-2016 for all five stations",
               "B_target_periods": {station: (["2001-2003", "2007-2016"]
                   if args.amended_period and station in RESTRICTED_STATIONS
                   else ["2001-2016"]) for station in stations},
               "window_context": "full original daily calendar before target-date selection",
               "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "python": sys.version, "numpy": np.__version__, "pandas": pd.__version__,
               "phase": "scenarios" if args.scenarios else "identity"})
    if args.scenarios:
        frozen = json.loads((ROOT / RESULTS).read_text())
        write_json(out / "scenarios.json", {s: scenarios(
                   t, checks[s]["pass_B"], frozen, identity_period(t, s, args.amended_period))
                                              for s, t in stations.items()})


if __name__ == "__main__":
    main()
