# Auditoría de la coordenada de Montseny

Contraste exploratorio del 20 de noviembre de 2026 sobre el contraste principal de la etapa 3, con siete estaciones. A_exacto usa la coordenada de Legend (41.76, 2.5833333333333335). B usa la de EBAS, ES1778R (41.766667, 2.35).

## Comprobación exacta de A

El controlador reconstruyó la serie diaria de Montseny usando las columnas A de los cuatro CSV. Se verificó la igualdad exacta de sus tablas diarias y del contraste principal frente a `results/stage3/results.json` en Δ, IC del 90 % y del 95 %, n alta/baja y categoría. También coincidieron el número de réplicas válidas, la variable de error y la especificación de efectos fijos.

```text
emep: igualdad exacta
chimere: igualdad exacta
silam: igualdad exacta
lotos: igualdad exacta
Puerta superada en los cuatro modelos. Inicio de B.
```

Una vez superada la puerta en los cuatro modelos, el controlador sustituyó las series de PM10 y polvo de Montseny por las de B. Aplicó la regla y la fracción oficial de la etapa 3 para recalibrar el umbral de cada modelo, y reconstruyó la marca de polvo, las ventanas, los estratos y los errores. Las otras seis estaciones se conservaron. A y B usaron los mismos 10.000 remuestreos de los 84 meses de 2018–2024, con semilla `20261015`.

## Contraste principal

| Modelo | Coordenada | n alta/baja | Δ | IC 90 % | IC 95 % | Categoría | Δ B−A |
|---|---|---:|---:|---:|---:|---|---:|
| emep | A_congelado | 1429/860 | -0.803899 | [-1.993088, 0.354679] | [-2.210644, 0.590836] | equivalencia | — |
| emep | B | 1416/867 | -1.030994 | [-2.175597, 0.107218] | [-2.373236, 0.339711] | equivalencia | -0.227095 |
| chimere | A_congelado | 1733/648 | -4.813338 | [-6.911124, -2.829986] | [-7.375240, -2.461248] | no_concluyente | — |
| chimere | B | 1737/646 | -4.736262 | [-6.903050, -2.685543] | [-7.369038, -2.314315] | no_concluyente | +0.077076 |
| silam | A_congelado | 1793/769 | -3.923694 | [-7.116160, -0.807710] | [-7.813079, -0.128014] | no_concluyente | — |
| silam | B | 1803/764 | -3.896660 | [-7.112899, -0.759984] | [-7.746254, -0.087648] | no_concluyente | +0.027034 |
| lotos | A_congelado | 1760/751 | -1.113733 | [-1.850481, -0.456710] | [-1.994848, -0.331871] | efecto_pequeno | — |
| lotos | B | 1761/759 | -1.111637 | [-1.848305, -0.444183] | [-2.000615, -0.318443] | efecto_pequeno | +0.002095 |

Δ, los IC y Δ B−A se expresan en µg m⁻³. Las diferencias se calcularon antes del redondeo de la tabla.

## Conclusión exploratoria

La coordenada EBAS conserva las categorías de los cuatro modelos en el contraste principal de siete estaciones. El mayor cambio absoluto de Δ es 0.227095 µg m⁻³ en EMEP (Δ B−A = -0.227095 µg m⁻³). La comprobación se limita a este cambio de coordenada y a este contraste.

## Ejecución archivada y SHA-256

Comando utilizado desde la raíz del repositorio para la ejecución archivada.

```bash
set -o pipefail
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python -Bu \
  audits/2026-11-20_montseny_coordinate/coordinate_primary.py 2>&1 | \
  tee audits/2026-11-20_montseny_coordinate/coordinate_primary_output.txt
```

Los resultados completos, los umbrales de Montseny y la comprobación exacta figuran en [el JSON del controlador](coordinate_primary_results.json). [La salida archivada](coordinate_primary_output.txt) conserva la secuencia de ejecución. [El manifiesto de extracción](exact_inputs.sha256) identifica los archivos previos a los CSV diarios.

Huellas del controlador y de sus entradas, con rutas relativas a la raíz del repositorio.

```text
479d34197e0e8494c29fc48974abb21240c858d40d251caaf290b9564202ea60  audits/2026-11-20_montseny_coordinate/coordinate_primary.py
fae908c057fa1186d45b39cb3d0ef7930423af729cae0b6548b4ec65c9645abf  results/stage3/results.json
c11f397c3c4d358ebd80bf0d972d273995c3ed84e505de4714769ede4535c39f  data/derived/cams_points/day_tables_provenance.json
e8d9d63888bdeef69b67e7a8fbd3d7ab9dd46999166b539692a0e641e31fa95c  data/derived/cams_points/points_provenance.json
7a3e0e3928c2709454f3168899949f959cf9765f3408c024215957d845e900c7  analysis_modeled.py
e995dd3f97045e77acad080c181030023dbf9a9ec53c1504182ea1b4e2d7f4c2  analysis_real.py
2f022439a9f0358397e3ea74bee4fe0fbb5460870eced09897fac48696f55134  modeled_tables.py
60f127fb8ffb2784d40eda0c9662e544438c3738241c085a222814978cfd3366  modeled_loader.py
3ee1f82a058419083de5900e730217d3f11f11270e3de1dc048040b3d2ecd08f  data/derived/cams_points/day_table_emep.parquet
d9625970e86e8d0326c000d11c1078d53579cdafb0cb15a0d53ff5741d7f4915  audits/2026-11-20_montseny_coordinate/exact_emep_daily.csv
988c0e268ef845a8169da612b16d431fba991637e0bdb786d2b7fae9690f0b9e  data/derived/cams_points/day_table_chimere.parquet
f2e8b8d7eade84f4ac8b9487b8c609d2316fc5a2333834ba1bf1e976c74583b4  audits/2026-11-20_montseny_coordinate/exact_chimere_daily.csv
2b1344fd3b570e27ad34326305c060015ced370ca7c4d7cc1f25a379257a1116  data/derived/cams_points/day_table_silam.parquet
d9e119bc927e196971ab4e180aa0d05a3b8cc3f68315d5147376f6636f86a69f  audits/2026-11-20_montseny_coordinate/exact_silam_daily.csv
7c2cc05a6f8e3043c55536c8c269d1ec21e84173eb150de1095a2eabf77780f9  data/derived/cams_points/day_table_lotos.parquet
b2bb2960db990b494e0db53f13827d5bbbc74848fdf4606c202c07416b3661e7  audits/2026-11-20_montseny_coordinate/exact_lotos_daily.csv
```

Huellas de los archivos que usa el generador de este README, con rutas relativas a la carpeta de auditoría.

```text
ed91df4f68a71b1b284ad6559f574f7bcf84de4d18c87ebaec90346b302e292e  coordinate_primary_inputs.sha256
1220f80add008e0233545af6814bce85401b5918d4a46269ece905f4752d5e95  coordinate_primary_output.txt
688b385be0e623ebdbe5b7b7ce94f8f3b864a4243f8f538d80a5a0fc86026738  coordinate_primary_results.json
```

Para reproducir solo la documentación a partir de la salida archivada, ejecutar `python3 -B figures/make_montseny_audit_readme.py --out-dir <carpeta-temporal>`.
