"""Render the Montseny audit README from the recorded run, without running the audit."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "audits/2026-11-20_montseny_coordinate"
EXPECTED = {
    "coordinate_primary_inputs.sha256": "ed91df4f68a71b1b284ad6559f574f7bcf84de4d18c87ebaec90346b302e292e",
    "coordinate_primary_output.txt": "1220f80add008e0233545af6814bce85401b5918d4a46269ece905f4752d5e95",
    "coordinate_primary_results.json": "688b385be0e623ebdbe5b7b7ce94f8f3b864a4243f8f538d80a5a0fc86026738",
}


def read_verified(path, expected):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path}")
    return content.decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=AUDIT)
    args = parser.parse_args()
    sources = {name: read_verified(AUDIT / name, digest) for name, digest in EXPECTED.items()}
    report = json.loads(sources["coordinate_primary_results.json"])
    if not report["gate_passed"] or not all(
        row["A_exacto"] == row["A_congelado"] for row in report["models"].values()
    ):
        raise ValueError("The archived run did not pass the exact A gate")

    log = sources["coordinate_primary_output.txt"]
    gate = "\n".join(line for line in log.splitlines() if "igualdad exacta" in line
                     or "Puerta superada" in line)
    table = "\n".join(line for line in log.splitlines() if line.startswith("|"))
    maximum = max(report["models"].items(), key=lambda item: abs(item[1]["delta_B_minus_A"]))
    model, result = maximum
    if any(row["A_congelado"]["decision"] != row["B"]["decision"]
           for row in report["models"].values()):
        raise ValueError("The archived run contains a change in category")
    manifest = sources["coordinate_primary_inputs.sha256"].rstrip()
    report_hashes = "\n".join(
        f"{digest}  {name}" for name, digest in EXPECTED.items()
    )

    readme = f"""# Auditoría de la coordenada de Montseny

Contraste exploratorio del 20 de noviembre de 2026 sobre el contraste principal de la etapa 3, con siete estaciones. A_exacto usa la coordenada de Legend (41.76, 2.5833333333333335). B usa la de EBAS, ES1778R (41.766667, 2.35).

## Comprobación exacta de A

El controlador reconstruyó la serie diaria de Montseny usando las columnas A de los cuatro CSV. Se verificó la igualdad exacta de sus tablas diarias y del contraste principal frente a `results/stage3/results.json` en Δ, IC del 90 % y del 95 %, n alta/baja y categoría. También coincidieron el número de réplicas válidas, la variable de error y la especificación de efectos fijos.

```text
{gate}
```

Una vez superada la puerta en los cuatro modelos, el controlador sustituyó las series de PM10 y polvo de Montseny por las de B. Aplicó la regla y la fracción oficial de la etapa 3 para recalibrar el umbral de cada modelo, y reconstruyó la marca de polvo, las ventanas, los estratos y los errores. Las otras seis estaciones se conservaron. A y B usaron los mismos 10.000 remuestreos de los 84 meses de 2018–2024, con semilla `20261015`.

## Contraste principal

{table}

Δ, los IC y Δ B−A se expresan en µg m⁻³. Las diferencias se calcularon antes del redondeo de la tabla.

## Conclusión exploratoria

La coordenada EBAS conserva las categorías de los cuatro modelos en el contraste principal de siete estaciones. El mayor cambio absoluto de Δ es {abs(result["delta_B_minus_A"]):.6f} µg m⁻³ en {model.upper()} (Δ B−A = {result["delta_B_minus_A"]:+.6f} µg m⁻³). La comprobación se limita a este cambio de coordenada y a este contraste.

## Ejecución archivada y SHA-256

Comando utilizado desde la raíz del repositorio para la ejecución archivada.

```bash
set -o pipefail
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -Bu \\
  audits/2026-11-20_montseny_coordinate/coordinate_primary.py 2>&1 | \\
  tee audits/2026-11-20_montseny_coordinate/coordinate_primary_output.txt
```

Los resultados completos, los umbrales de Montseny y la comprobación exacta figuran en [el JSON del controlador](coordinate_primary_results.json). [La salida archivada](coordinate_primary_output.txt) conserva la secuencia de ejecución. [El manifiesto de extracción](exact_inputs.sha256) identifica los archivos previos a los CSV diarios.

Huellas del controlador y de sus entradas, con rutas relativas a la raíz del repositorio.

```text
{manifest}
```

Huellas de los archivos que usa el generador de este README, con rutas relativas a la carpeta de auditoría.

```text
{report_hashes}
```

Para reproducir solo la documentación a partir de la salida archivada, ejecutar `python3 -B figures/make_montseny_audit_readme.py --out-dir <carpeta-temporal>`.
"""
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "README.md").write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    main()
