"""DECISIONES row 73: conditional regional transfer test for a Ti-based MM reference."""
import hashlib
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import analysis_real as ar

RAW = ROOT / "data/raw/querol"
BOOK = RAW / "Supplementary net dust contributions Spain.xlsx"
FROZEN = {
    "results/stage2/results.json": "128e860c4278562f67c89b2431ccf35fda288860620be0dfcb066c10dd42aec2",
    "results/stage2/samples.csv": "d8a3d0b1dd5d1cac1dccd685d2700f25e51515e34d234c6b4ce0718587eb573c",
}
OUT = ROOT / "results/ti_viability"
ERROR = "e_q50_w31"
STRATA = ("high", "low", "mid", "unclassified")
N_BOOT = 10000
SEED = 20261015


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def number_status(raw):
    numeric = pd.to_numeric(raw, errors="coerce")
    labelled = raw.astype("string").str.strip().str.contains(
        r"^(?:<|≤|ND\b|BDL\b|BQL\b|LOD\b|LOQ\b)", flags=re.I, regex=True, na=False)
    status = pd.Series("valid", index=raw.index)
    status.loc[~np.isfinite(numeric)] = "non_numeric_or_non_finite"
    status.loc[np.isfinite(numeric) & numeric.lt(0)] = "negative"
    status.loc[labelled] = "below_limit_or_censored"
    status.loc[raw.isna()] = "missing"
    return numeric.where(status.eq("valid")), status


def elemental_sheet(path):
    # Background requires valid element values, regardless of availability of Al.
    frame = pd.read_excel(path, sheet_name="PM10", header=2)
    frame.columns = frame.columns.str.strip()
    dates = pd.to_datetime(frame["Date"], errors="coerce").dt.normalize()
    frame = frame.assign(date=dates).dropna(subset=["date"]).drop_duplicates("date")
    return frame.set_index("date")[["Ti", "Fe"]]


def prepare(code, daily, path, frozen):
    elemental = elemental_sheet(path)
    chemistry = ar.load_chemistry(RAW, code)
    # Apply the original MM to dust-day training rows, including those without f.
    t = daily.reindex(chemistry.index)
    train = chemistry[["MM"]].join(t[["dust"]])
    train = train.loc[train.dust.eq(True)].drop(columns="dust")
    receiver = frozen.loc[frozen.station.eq(code)].set_index("date")
    train = train.join(receiver[["stratum"]])
    train["stratum"] = train.stratum.fillna("unclassified")
    backgrounds = {}
    for element in ("Ti", "Fe"):
        valid, status = number_status(elemental[element])
        marks = daily.reindex(elemental.index)
        nondust = marks.valid.eq(True) & marks.dust.eq(False)
        source = valid.loc[nondust]
        grouped = source.groupby(source.index.month)
        counts = grouped.count().reindex(range(1, 13), fill_value=0)
        medians = grouped.median().reindex(counts.index).where(counts.ge(5))
        backgrounds[element] = {
            "months": [{"month": int(m), "valid_samples": int(counts[m]),
                        "median": float(medians[m]) if pd.notna(medians[m]) else None}
                       for m in counts.index],
            "non_dust_quality": status.loc[nondust].value_counts().to_dict(),
        }
        for frame in (train, receiver):
            values = valid.reindex(frame.index)
            bg = pd.Series(frame.index.month.map(medians), index=frame.index)
            frame[element] = values - bg
            frame[element + "_status"] = status.reindex(frame.index).fillna("missing")
            frame.loc[values.notna() & bg.isna(), element + "_status"] = "insufficient_background"
    return train, receiver, backgrounds


def quality(frame, features, receiver=False):
    stages = pd.Series("usable", index=frame.index)
    for element in features:
        status = frame[element + "_status"]
        bad = stages.eq("usable") & status.ne("valid")
        stages.loc[bad] = element + ":" + status.loc[bad]
    stages.loc[stages.eq("usable") & ~np.isfinite(frame.MM)] = "invalid_MM"
    if receiver:
        stages.loc[stages.eq("usable") & ~np.isfinite(frame[ERROR])] = "non_finite_MM_error"
    per_stratum = {s: stages[frame.stratum.eq(s)].value_counts().to_dict() for s in STRATA}
    per_element = {
        element: {s: frame.loc[frame.stratum.eq(s), element + "_status"].value_counts().to_dict()
                  for s in STRATA}
        for element in features
    }
    return stages.eq("usable"), {"sequential": per_stratum, "element_flags": per_element}


def contrast(frame, name):
    value = ar.delta_fe(frame, name)
    return float(value) if np.isfinite(value) else None


def bootstrap(test):
    cols = ["r", ERROR, "e_proxy"]
    # Episode totals reproduce row-weighted means after sampling whole episodes.
    groups = []
    for _, group in test.groupby("episode", sort=True):
        by_stratum = [group.loc[group.stratum.eq(s), cols] for s in ("high", "low")]
        groups.append([[len(d), *d.sum().to_list()] for d in by_stratum])
    groups = np.asarray(groups)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(len(groups), size=(N_BOOT, len(groups)))
    totals = groups[draws].sum(axis=1)
    totals = totals[(totals[:, :, 0] > 0).all(axis=1)]
    differences = totals[:, 0, 1:] / totals[:, 0, :1] - totals[:, 1, 1:] / totals[:, 1, :1]
    differences = differences[np.isfinite(differences).all(axis=1)]
    ci = np.percentile(differences, [5, 95], axis=0).T.tolist() if len(differences) else [None] * 3
    return len(differences), dict(zip(("D_r", "delta_MM", "delta_proxy"), ci))


def direction(train, receiver, features):
    train_ok, train_quality = quality(train, features)
    test_ok, test_quality = quality(receiver, features, receiver=True)
    prediction_ok, _ = quality(receiver, features)
    fit = train.loc[train_ok]
    eligible = receiver.loc[test_ok].copy()
    prediction_rows = receiver.loc[prediction_ok]
    out = {
        "training_quality": train_quality, "receiver_quality": test_quality,
        "training_n": len(fit), "receiver_n": len(eligible),
        "decision": "not_evaluable",
        "delta_MM_before_restriction": contrast(receiver.loc[np.isfinite(receiver[ERROR])], ERROR),
        "delta_MM_after_restriction": contrast(eligible, ERROR),
    }
    x = np.column_stack([np.ones(len(fit)), fit[features].to_numpy()])
    coefficients, _, rank, _ = np.linalg.lstsq(x, fit.MM.to_numpy(), rcond=None)
    if rank != x.shape[1]:
        return {**out, "reason": "rank_deficient_training_design"}
    predicted = pd.Series(coefficients[0] + prediction_rows[features].to_numpy() @ coefficients[1:],
                          index=prediction_rows.index)
    eligible["r"] = predicted.reindex(eligible.index) - eligible.MM
    eligible["e_proxy"] = eligible[ERROR] - eligible.r
    if not np.isfinite(eligible[["r", "e_proxy"]]).all(axis=None):
        raise ValueError("Non-finite prediction or residual")
    out.update({
        "coefficients": dict(zip(["intercept", *features], coefficients.tolist())),
        "predicted_n": len(predicted),
        "negative_predictions": int((predicted < 0).sum()),
        "extrapolation": {
            e: {"training_min": float(fit[e].min()), "training_max": float(fit[e].max()),
                "below": int(prediction_rows[e].lt(fit[e].min()).sum()),
                "above": int(prediction_rows[e].gt(fit[e].max()).sum())}
            for e in features
        },
        "rmse": float(np.sqrt(np.mean(eligible.r ** 2))) if len(eligible) else None,
        "bias": float(eligible.r.mean()) if len(eligible) else None,
        "D_r": contrast(eligible, "r"),
        "delta_proxy": contrast(eligible, "e_proxy"),
        "strata": {s: {"rows": int(eligible.stratum.eq(s).sum()),
                       "episodes": int(eligible.loc[eligible.stratum.eq(s), "episode"].nunique())}
                   for s in STRATA},
    })
    if not eligible.empty:
        out["valid_replicates"], out["ci90"] = bootstrap(eligible)
    else:
        out.update(valid_replicates=0, ci90=dict.fromkeys(("D_r", "delta_MM", "delta_proxy")))
    if min(out["strata"][s]["episodes"] for s in ("high", "low")) < 5:
        return {**out, "reason": "fewer_than_five_episodes_in_a_stratum"}
    if out["valid_replicates"] < 9500:
        return {**out, "reason": "fewer_than_95_percent_valid_bootstrap_replicates"}
    lo, hi = out["ci90"]["D_r"]
    out["decision"] = "pass" if -2.5 < lo and hi < 2.5 else "equivalence_not_demonstrated"
    return out


def main():
    for name, expected in FROZEN.items():
        if sha(ROOT / name) != expected:
            raise ValueError("Frozen input mismatch: " + name)
    frozen_code = subprocess.check_output(
        ["git", "-C", str(ROOT), "show", "analysis-real-v1.0:analysis_real.py"])
    if frozen_code != Path(ar.__file__).read_bytes():
        raise ValueError("Imported analysis_real.py differs from analysis-real-v1.0")
    results_frozen = json.loads((ROOT / "results/stage2/results.json").read_text())
    files = {code: next(RAW.glob(f"{code} PM_speciation*.xlsx")) for code in ar.STATIONS}
    for path in (BOOK, *files.values()):
        if sha(path) != results_frozen["provenance"]["data_sha256"][path.name]:
            raise ValueError("Querol source mismatch: " + path.name)
    frozen = pd.read_csv(ROOT / "results/stage2/samples.csv", parse_dates=["date"])
    region = ar._read_region(BOOK, "NE Iberia")
    prepared = {code: prepare(code, ar.station_series(region, name), files[code], frozen)
                for code, name in ar.STATIONS.items()}
    results = {
        "rule": "DECISIONES row 73", "seed": SEED, "replicates": N_BOOT,
        "notes": [
            "Stage 2 validation rows and episode IDs are taken directly from the frozen samples CSV.",
            "Calibration includes all dated dust-day chemistry rows with valid MM and predictors, irrespective of f.",
            "Source element values must be finite and non-negative. Explicitly censored values are excluded. No additional detection limits are inferred.",
            "Ti uses the source unit ng/m³; Fe and MM use µg/m³.",
            "Bootstrap conditions on fitted coefficients and monthly backgrounds. Eligible mid-only episodes can be drawn and contribute no rows to either contrast stratum.",
            "Sensitivity with Fe is non-decisional.",
        ],
        "backgrounds": {k: v[2] for k, v in prepared.items()},
        "transfers": {},
    }
    for a, b in (("MSY", "MSC"), ("MSC", "MSY")):
        results["transfers"][a + "_to_" + b] = {
            "Ti": direction(prepared[a][0], prepared[b][1], ["Ti"]),
            "Ti_Fe_sensitivity": direction(prepared[a][0], prepared[b][1], ["Ti", "Fe"]),
        }
    results["joint_decision"] = (
        "pass" if all(t["Ti"]["decision"] == "pass" for t in results["transfers"].values())
        else "regional_viability_not_demonstrated")
    # Row 73, point 5: the urban check only applies if the regional test passes.
    results["Elche"] = (
        "pending_independent_urban_transferability_check" if results["joint_decision"] == "pass"
        else "excluded_from_primary_analysis_under_row_73")

    def show(x):
        return "—" if x is None else f"{x:.3f}"

    summary = [
        "# Prueba de viabilidad regional con Ti · DECISIONES, fila 73", "",
        "| Transferencia | D_r (µg/m³) | IC 90 % | Episodios alta/baja | Réplicas válidas | Decisión |",
        "|---|---:|---|---|---:|---|",
    ]
    names = {"MSY_to_MSC": "Montseny → Montsec", "MSC_to_MSY": "Montsec → Montseny"}
    labels = {"pass": "Supera", "equivalence_not_demonstrated": "Equivalencia no demostrada",
              "not_evaluable": "No evaluable"}
    for key, transfer in results["transfers"].items():
        t = transfer["Ti"]
        ci = t.get("ci90", {}).get("D_r")
        interval = f"[{show(ci[0])}, {show(ci[1])}]" if ci else "—"
        episodes = "/".join(str(t.get("strata", {}).get(s, {}).get("episodes", "—")) for s in ("high", "low"))
        summary.append(f"| {names[key]} | {show(t.get('D_r'))} | {interval} | {episodes} | "
                       f"{t.get('valid_replicates', '—')} | {labels[t['decision']]} |")
    joint = "Supera la prueba regional" if results["joint_decision"] == "pass" else "Viabilidad regional no demostrada"
    elche = ("Elche queda pendiente de una comprobación independiente de trasladabilidad urbana."
             if results["joint_decision"] == "pass"
             else "Elche Centro queda fuera del análisis principal conforme a la regla preespecificada (fila 73).")
    summary += ["", f"**Decisión conjunta.** {joint}.", elche,
                "", "El IC es condicional al fondo mensual y a los coeficientes ajustados. "
                "Los diagnósticos y la sensibilidad con Fe se detallan en `results.json`."]

    OUT.mkdir(parents=True, exist_ok=True)
    provenance = {
        "entries_sha256": {str(path.relative_to(ROOT)): sha(path) for path in
                           [*(ROOT / name for name in FROZEN), BOOK, *files.values(), Path(ar.__file__), Path(__file__)]},
        "analysis_real_tag": "analysis-real-v1.0", "python": platform.python_version(),
        "numpy": np.__version__, "pandas": pd.__version__,
    }
    for name, value in (("results.json", results), ("provenance.json", provenance)):
        (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                               encoding="utf-8")
    report = "\n".join(summary) + "\n"
    (OUT / "resumen.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
