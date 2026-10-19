"""The 27 stations of the preregistered sensitivity (DECISIONES 2026-10-19): regional sheets with PM10 and a
SIN NAF column and more than one year of valid days; excluded: Risco Llano-S. Pablo de los Montes, the 6 Canary
stations (no SIN NAF) and the 6 stations covering only 2016."""
import numpy as np
import pandas as pd

import analysis_real as ar
import modeled_loader as ml

# label, sheet, name accepted by analysis_real._col, accent-stripped lower-case Legend name
STATIONS27 = [
    ("Barcarrota", "SW Iberia", "Barcarrota", "barcarrota"),
    ("Donana", "SW Iberia", "Donana", "donana"),
    ("Sierra Norte", "SW Iberia", "Sierra Norte", "sierra norte"),
    ("Viznar", "SE Iberia", "Viznar", "viznar"),
    ("Nijar", "SE Iberia", "Nijar", "nijar"),
    ("Alcornocales", "SE Iberia", "Alcornocales", "alcornocales"),
    ("Zarra", "E Iberia", "Zarra", "zarra"),
    ("Morella", "E Iberia", "Morella", "morella"),
    ("El Pinos", "E Iberia", "El Pinos", "el pinos"),
    ("Penausende", "Central Iberia", "Penausende", "penausende"),
    ("Campisabalos", "Central Iberia", "Campisabalos", "campisabalos"),
    ("Monfrague", "Central Iberia", "Monfrague", "monfrague"),
    ("El Atazar", "Central Iberia", "El Atazar", "el atazar"),
    ("O Savinao", "NW Iberia", "O Savinao", "o savinao"),
    ("Noia", "NW Iberia", "Noia", "noia"),
    ("Niembro", "N Iberia", "Niembro", "niembro"),
    ("Izki", "N Iberia", "Izki", "izki"),
    ("Valderejo", "N Iberia", "Valderejo", "valderejo"),
    ("Mundaka", "N Iberia", "Mundaka", "mundaka"),
    ("Pagoeta", "N Iberia", "Pagoeta", "pagoeta"),
    ("Els Torms", "NE Iberia", "Els Torms", "els torms"),
    ("Cabo de Creus", "NE Iberia", "Cabo de Creus", "cabo de creus"),
    ("Monagrega", "NE Iberia", "Monagrega", "monagrega"),
    ("Montseny", "NE Iberia", "Montseny", "montseny (la castanya)"),
    ("Montsec", "NE Iberia", "Montsec", "montsec (oam)"),
    ("Bellver", "Balearic Islds", "Bellver", "castillo de bellver"),
    ("Mahon", "Balearic Islds", "Mahon", "mahon"),
]
ORIGINAL7 = ["Viznar", "Alcornocales", "Nijar", "Zarra", "El Pinos", "Montseny", "Montsec"]

# (valid days, dust days) printed by the station listing of 2026-10-19 (analysis_real.station_series)
EXPECTED_COUNTS = {
    "Barcarrota": (5297, 1321), "Donana": (3097, 789), "Sierra Norte": (3938, 1032),
    "Viznar": (5455, 1733), "Nijar": (1935, 574), "Alcornocales": (2469, 797),
    "Zarra": (5584, 1268), "Morella": (3228, 708), "El Pinos": (2317, 509),
    "Penausende": (5408, 987), "Campisabalos": (5010, 946), "Monfrague": (3914, 722), "El Atazar": (3606, 676),
    "O Savinao": (5231, 482), "Noia": (2401, 186),
    "Niembro": (5262, 572), "Izki": (3824, 436), "Valderejo": (5249, 595), "Mundaka": (2783, 290),
    "Pagoeta": (3860, 396),
    "Els Torms": (5372, 885), "Cabo de Creus": (5194, 848), "Monagrega": (5558, 898),
    "Montseny": (4780, 775), "Montsec": (1531, 236),
    "Bellver": (4979, 1016), "Mahon": (2857, 467),
}


def read_stations27():
    leg = pd.read_excel(ml.LEGEND_XLSX, sheet_name="Legend", header=None)
    by_name = {}
    for _, r in leg.iterrows():
        key = ml._norm(r[0])
        if pd.notna(r[1]) and key not in by_name:
            by_name[key] = (ml._dms(r[2]), ml._dms(r[3]))
    out = {}
    for label, _, _, legend in STATIONS27:
        assert legend in by_name, f"{label}: '{legend}' not found in Legend"
        out[label] = by_name[legend]
    return out


def real_counts_and_shares():
    regions, counts, shares = {}, {}, {}
    for label, sheet, name, _ in STATIONS27:
        if sheet not in regions:
            regions[sheet] = ar._read_region(ml.LEGEND_XLSX, sheet)
        t = ar.station_series(regions[sheet], name)
        v, d = int(t["valid"].sum()), int(t["dust"].sum())
        counts[label] = (v, d)
        shares[label] = d / v
    return counts, shares
