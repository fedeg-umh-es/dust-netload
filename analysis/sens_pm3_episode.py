"""Run the preregistered ±3-day episode sensitivity on the frozen Stage 2 samples."""

import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import analysis_real as ar  # noqa: E402

TAG = "analysis-real-v1.0"
SAMPLES = "results/stage2/samples.csv"
STAGE2_RESULTS = "results/stage2/results.json"
WORKBOOK = "data/raw/querol/Supplementary net dust contributions Spain.xlsx"
INPUT_HASHES = {
    SAMPLES: "d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c",
    STAGE2_RESULTS: "128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2",
    WORKBOOK: "45ec917871e1ba046cce141c123d1d325c2474a154ac8afbcc0a0bdf22fe74eb",
}
OUT = ROOT / "results/sens_pm3_episode"
VARIANTS = ("keep_negative", "diapason_exclude")
RESULT_KEYS = ("n", "delta", "ci90", "ci95", "valid_boot", "decision")
GATE_ATOL = 1e-12


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def verified_provenance():
    module = Path(ar.__file__).resolve()
    if module != ROOT / "analysis_real.py" or module.read_bytes() != git("show", f"{TAG}:analysis_real.py"):
        raise ValueError(f"The imported analysis_real.py differs from {TAG}.")
    hashes = {name: ar.sha256(ROOT / name) for name in INPUT_HASHES}
    for name, expected in INPUT_HASHES.items():
        if hashes[name] != expected:
            raise ValueError(f"Unexpected SHA-256 for {name}: {hashes[name]}")
    return {
        "commit": git("rev-parse", "HEAD").decode().strip(),
        "analysis_real_tag_commit": git("rev-parse", f"{TAG}^{{commit}}").decode().strip(),
        "inputs_sha256": hashes,
        "analysis_real_sha256": ar.sha256(module),
        "script_sha256": ar.sha256(__file__),
        "seed": ar.SEED,
        "n_boot": ar.N_BOOT,
        "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__},
    }


def check_harness(samples, expected):
    actual = ar.contrast(samples, "e_q50_w31", n_boot=ar.N_BOOT)
    differences = {}
    for key in ("delta", "ci90", "ci95"):
        np.testing.assert_allclose(actual[key], expected[key], rtol=0, atol=GATE_ATOL, err_msg=key)
        differences[key] = float(np.max(np.abs(np.asarray(actual[key]) - expected[key])))
    for key in ("y", "month_fe", "n", "valid_boot", "decision"):
        if actual[key] != expected[key]:
            raise ValueError(f"Harness mismatch for {key}: {actual[key]} != {expected[key]}")
    return {"result": actual, "absolute_differences": differences, "atol": GATE_ATOL}


def episode_background(daily):
    """Return one background value per dust day using the frozen episode IDs."""
    dust_days = daily.loc[daily["dust"]]
    background = pd.Series(np.nan, index=dust_days.index, name="background")
    clean_pm = daily.loc[~daily["dust"] & np.isfinite(daily["sin"]), "sin"]
    for _, episode in dust_days.groupby("episode", sort=False):
        start, end = episode.index[0], episode.index[-1]
        if (end - start).days + 1 != len(episode):
            raise ValueError(f"The frozen episode starting {start.date()} is not consecutive.")
        before = pd.date_range(end=start - pd.Timedelta(days=1), periods=3, freq="D")
        after = pd.date_range(start=end + pd.Timedelta(days=1), periods=3, freq="D")
        values = clean_pm.reindex(before.append(after)).dropna()
        if len(values) >= 2:
            background.loc[episode.index] = np.median(values)
    return background


def add_episode_errors(samples, region):
    samples = samples.copy()
    samples["background"] = np.nan
    samples["net_load"] = np.nan
    episodes = {}
    for code, name in ar.STATIONS.items():
        # Use only the daily inputs and episode IDs from the frozen station loader.
        daily = ar.station_series(region, name)
        if (daily["sin"].notna() & ~daily["valid"]).any():
            raise ValueError(f"{code}: SIN NAF is present on a day without valid PM10.")
        mask = samples["station"].eq(code)
        sample_dates = pd.DatetimeIndex(samples.loc[mask, "date"])
        matched = daily.reindex(sample_dates)
        ids = code + "-" + matched["episode"].astype("Int64").astype("string")
        # Stage 2 serialized the integer Montsec IDs with a decimal suffix.
        frozen_ids = samples.loc[mask, "episode"].str.removesuffix(".0").to_numpy()
        if not matched["dust"].eq(True).all() or not ids.eq(frozen_ids).all():
            raise ValueError(f"{code}: the daily dust calendar or episode IDs differ from the frozen samples.")

        background = episode_background(daily).reindex(sample_dates)
        samples.loc[mask, "background"] = background.to_numpy()
        samples.loc[mask, "net_load"] = (matched["pm"] - background).to_numpy()
        episodes[code] = {
            "matching_samples": len(sample_dates),
            "matching_sampled_episodes": int(ids.nunique()),
            "sampled_episodes_without_background": int(ids[background.isna()].nunique()),
        }

    error = samples["net_load"] - samples["MM"]
    samples["keep_negative"] = error.where(np.isfinite(error))
    samples["diapason_excluded"] = samples["net_load"].lt(0)
    samples["diapason_exclude"] = samples["keep_negative"].mask(samples["diapason_excluded"])
    return samples, episodes


def sample_counts(samples):
    rows = []
    for (station, stratum), group in samples.groupby(["station", "stratum"]):
        missing = group["background"].isna()
        rows.append({
            "station": station,
            "stratum": stratum,
            "samples_total": len(group),
            "samples_without_background": int(missing.sum()),
            "episodes_without_background": group.loc[missing, "episode"].nunique(),
            "samples_excluded_diapason": int(group["diapason_excluded"].sum()),
        })
    return pd.DataFrame(rows)


def write_summary(results, counts, provenance):
    def number(value):
        return f"{value:.3f}".replace(".", ",").replace("-", "−")

    def interval(values):
        return "[" + " a ".join(map(number, values)) + "]"

    lines = [
        "# Ventana corta por episodio en Montseny y Montsec",
        "",
        "Análisis secundario de las filas 62 y 82 de DECISIONES, con MM como referencia. "
        "Cada episodio comparte la mediana de los días válidos sin polvo entre los tres "
        "anteriores y los tres posteriores. Se requieren al menos dos días válidos.",
        "",
        "Δ e intervalos en µg/m³ por día con polvo.",
        "",
        "| Variante | n alta/baja | Δ | IC 90 % | IC 95 % | Réplicas válidas | Categoría |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for name, r in results.items():
        lines.append(
            f"| `{name}` | {r['n']['high']}/{r['n']['low']} | {number(r['delta'])} | "
            f"{interval(r['ci90'])} | {interval(r['ci95'])} | {r['valid_boot']} | "
            f"{r['decision'].replace('_', ' ')} |"
        )
    lines += [
        "",
        "| Estación | Estrato | Muestras | Muestras sin fondo | Episodios sin fondo | Excluidas en DIAPASON |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in counts.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(map(str, row)) + " |")
    gate = provenance["harness"]["result"]
    n_matches = sum(item["matching_samples"] for item in provenance["episode_match"].values())
    lines += [
        "",
        "Cada episodio se cuenta una vez por estación y estrato en el que tiene muestras. "
        "Si aporta muestras a varios estratos, aparece en cada uno.",
        "",
        f"Los episodios diarios coinciden con los congelados en las {n_matches} muestras. "
        f"El control con `e_q50_w31` reprodujo Δ = {number(gate['delta'])} "
        f"e IC 90 % {interval(gate['ci90'])}.",
        "",
    ]
    (OUT / "resumen.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    provenance = verified_provenance()
    stage2 = json.loads((ROOT / STAGE2_RESULTS).read_text())
    samples = pd.read_csv(ROOT / SAMPLES, parse_dates=["date"], float_precision="round_trip")
    if set(samples["station"]) != set(ar.STATIONS):
        raise ValueError("The frozen samples do not contain exactly Montseny and Montsec.")
    provenance["harness"] = check_harness(samples, stage2["primary"])
    print("Frozen Stage 2 harness reproduced.", flush=True)

    region = ar._read_region(ROOT / WORKBOOK, "NE Iberia")
    samples, provenance["episode_match"] = add_episode_errors(samples, region)
    results = {}
    for name in VARIANTS:
        # Keep the frozen episode clusters in the frame and let contrast drop NaN errors.
        variant = ar.contrast(samples, name, n_boot=ar.N_BOOT)
        results[name] = {key: variant[key] for key in RESULT_KEYS}
        print(f"{name}: {results[name]}", flush=True)

    counts = sample_counts(samples)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    counts.to_csv(OUT / "counts.csv", index=False)
    (OUT / "provenance.json").write_text(json.dumps(provenance, indent=2, allow_nan=False) + "\n")
    write_summary(results, counts, provenance)


if __name__ == "__main__":
    main()
