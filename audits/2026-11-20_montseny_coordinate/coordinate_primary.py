"""Reproduce the frozen Stage 3 primary contrasts, then substitute Montseny only."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

AUDIT = Path(__file__).resolve().parent
ROOT = AUDIT.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

import analysis_modeled as am
import modeled_loader as ml
import modeled_tables as mt

STATION = "Montseny"
COORDINATES = {"A_exacto": [41.76, 2.5833333333333335], "B": [41.766667, 2.35]}
PRIMARY_FIELDS = ("n", "delta", "ci90", "ci95", "decision", "valid_boot", "y", "month_fe")


def verified(path, digests, expected=None):
    digest = ml.sha256(path)
    if expected is not None and digest != expected:
        raise ValueError(f"SHA-256 inesperado para {path}")
    digests[path.relative_to(ROOT).as_posix()] = digest
    return path


def run_primary(model, table_path, daily_path, coordinate, draws):
    table = pd.read_parquet(table_path)
    mask = table["station"].eq(STATION)
    original = table.loc[mask]
    if set(table["station"]) != set(ml.STATIONS.values()) or len(original) != ml.N_DAYS:
        raise ValueError(f"{model}: tabla inesperada de siete estaciones")

    with daily_path.open(newline="") as file:
        rows = csv.reader(file)
        header = [next(rows) for _ in range(3)]
    if header != [
        ["", "A", "A", "B", "B"],
        ["", "pm10", "dust", "pm10", "dust"],
        ["date", "", "", "", ""],
    ]:
        raise ValueError(f"{model}: encabezados inesperados en {daily_path}")
    series_columns = {"A": [0, 1, 2], "B": [0, 3, 4]}
    points = pd.read_csv(
        daily_path, index_col=0, header=None, skiprows=3, usecols=series_columns[coordinate],
        names=["date", "pm10_a", "dust_a", "pm10_b", "dust_b"], parse_dates=True,
        float_precision="round_trip",
    ).set_axis(["pm10", "dust"], axis="columns")
    if not points.index.equals(pd.DatetimeIndex(original["date"])):
        raise ValueError(f"{model} {coordinate}: fechas distintas de la tabla congelada")
    if not np.isfinite(points[["pm10", "dust"]].to_numpy()).all():
        raise ValueError(f"{model} {coordinate}: concentraciones no finitas")
    points.index = points.index.astype(original["date"].dtype)
    points = points.reset_index()
    points["dust_gt_pm10"] = points["dust"] > points["pm10"] + ml.TOL

    share, = original["share_official"].unique()
    rebuilt = mt.build_station(points, share).rename_axis("date").reset_index()
    rebuilt.insert(0, "station", STATION)
    rebuilt.insert(0, "model", model)
    rebuilt = rebuilt[table.columns]
    rebuilt.index = original.index

    if coordinate == "A":
        pd.testing.assert_frame_equal(rebuilt, original, check_exact=True)

    combined = pd.concat([table.loc[~mask], rebuilt]).sort_index()
    pd.testing.assert_frame_equal(combined.loc[~mask], table.loc[~mask], check_exact=True)
    result = am.contrast(am.with_errors(combined), am.Y, draws)
    return {
        "primary": json.loads(json.dumps(result, allow_nan=False)),
        "montseny_official_share": float(share),
        "montseny_dust_threshold": float(rebuilt["thr"].iloc[0]),
    }


def run_phase(pool, paths, coordinate, draws):
    jobs = {
        model: pool.submit(run_primary, model, *paths[model], coordinate, draws)
        for model in ml.MODELS
    }
    return {model: jobs[model].result() for model in ml.MODELS}


def format_interval(bounds):
    if bounds is None:
        return "—"
    return f"[{bounds[0]:.6f}, {bounds[1]:.6f}]"


def print_table(models):
    print("| Modelo | Coordenada | n alta/baja | Δ | IC 90 % | IC 95 % | Categoría | Δ B−A |")
    print("|---|---|---:|---:|---:|---:|---|---:|")
    for model, comparisons in models.items():
        for label in ("A_congelado", "B"):
            result = comparisons[label]
            n = result["n"]
            delta = result.get("delta")
            delta_text = "—" if delta is None else f"{delta:.6f}"
            change = comparisons["delta_B_minus_A"]
            change_text = f"{change:+.6f}" if label == "B" and change is not None else "—"
            print(
                f"| {model} | {label} | {n.get('high', 0)}/{n.get('low', 0)} | {delta_text} | "
                f"{format_interval(result.get('ci90'))} | {format_interval(result.get('ci95'))} | "
                f"{result['decision']} | {change_text} |"
            )


def main():
    digests = {}
    verified(Path(__file__).resolve(), digests)
    frozen_path = verified(
        ROOT / "results/stage3/results.json",
        digests,
        "fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf",
    )
    frozen = json.loads(frozen_path.read_text())
    prov = frozen["provenance"]
    tables = json.loads(verified(
        ml.OUT_DIR / "day_tables_provenance.json", digests, prov["day_tables_provenance_sha256"]
    ).read_text())
    points = json.loads(verified(
        ml.OUT_DIR / "points_provenance.json", digests, tables["points_provenance_sha256"]
    ).read_text())
    for name, expected in (
        ("analysis_modeled.py", prov["code_sha256"]),
        ("analysis_real.py", prov["analysis_real_sha256"]),
        ("modeled_tables.py", tables["code_sha256"]),
        ("modeled_loader.py", points["code_sha256"]),
    ):
        verified(ROOT / name, digests, expected)

    bootstrap = {
        "n_boot": am.ar.N_BOOT,
        "seed": am.ar.SEED,
        "n_blocks": len(am.BLOCKS),
        "min_valid_share": am.MIN_VALID_SHARE,
    }
    if any(value != prov[key] for key, value in bootstrap.items()):
        raise ValueError("Parámetros de remuestreo distintos de los congelados")
    versions = {"numpy": np.__version__, "pandas": pd.__version__}
    print(f"Remuestreo mensual: {bootstrap}. Versiones: {versions}.", flush=True)

    paths = {}
    for model in ml.MODELS:
        name = f"day_table_{model}.parquet"
        table_path = verified(ml.OUT_DIR / name, digests, tables["outputs"][name])
        daily_path = verified(AUDIT / f"exact_{model}_daily.csv", digests)
        paths[model] = (table_path, daily_path)
    manifest = "".join(f"{digest}  {name}\n" for name, digest in digests.items())
    (AUDIT / "coordinate_primary_inputs.sha256").write_text(manifest)
    draws = am.make_draws(bootstrap["n_boot"], bootstrap["seed"])

    models = {}
    gate_passed = True
    with ProcessPoolExecutor(max_workers=len(ml.MODELS)) as pool:
        print("A_exacto: reconstrucción y contraste principal de los cuatro modelos.", flush=True)
        actual_a = run_phase(pool, paths, "A", draws)
        for model in ml.MODELS:
            reference = frozen["models"][model]["primary"]
            actual = actual_a[model]["primary"]
            differences = {
                key: {"congelado": reference.get(key), "A_exacto": actual.get(key)}
                for key in PRIMARY_FIELDS if actual.get(key) != reference.get(key)
            }
            models[model] = {
                "A_congelado": reference,
                "A_exacto": actual,
                "diferencias_puerta": differences,
                "montseny_official_share": actual_a[model]["montseny_official_share"],
                "montseny_dust_threshold_A": actual_a[model]["montseny_dust_threshold"],
            }
            gate_passed &= not differences
            print(f"{model}: {differences if differences else 'igualdad exacta'}", flush=True)

        if gate_passed:
            print("Puerta superada en los cuatro modelos. Inicio de B.", flush=True)
            actual_b = run_phase(pool, paths, "B", draws)
            for model, result in models.items():
                result["B"] = actual_b[model]["primary"]
                result["montseny_dust_threshold_B"] = actual_b[model]["montseny_dust_threshold"]
                delta_a = result["A_congelado"]["delta"]
                delta_b = result["B"]["delta"]
                result["delta_B_minus_A"] = (
                    None if delta_a is None or delta_b is None else delta_b - delta_a
                )

    output = {
        "coordinates": COORDINATES,
        "bootstrap": bootstrap,
        "versions": versions,
        "gate_passed": gate_passed,
        "models": models,
    }
    (AUDIT / "coordinate_primary_results.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )
    if not gate_passed:
        sys.exit("Puerta fallida. Ejecución detenida al terminar A_exacto.")
    print_table(models)


if __name__ == "__main__":
    main()
