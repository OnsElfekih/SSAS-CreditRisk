
import pandas as pd
import streamlit as st

from config.settings import FINAL_RESULTS_DIR


# ==================================================
# 1. Configuration
# ==================================================

VOLUMES = [1000, 10000, 100000, 1000000]

ENGINES = ["OLTP", "DW", "SSAS"]

CACHE_MODES = ["Warm", "Cold"]

ENGINE_LABELS = {
    "OLTP": "SQL OLTP",
    "DW": "SQL DW",
    "SSAS": "SSAS",
}

CACHE_LABELS = {
    "Warm": "Cache chaud",
    "Cold": "Cache froid",
}

VOLUME_LABELS = {
    1000: "1 000",
    10000: "10 000",
    100000: "100 000",
    1000000: "1 000 000",
}


BENCHMARK_FILES = {

    "raw": {
        "filename": "E02_Final_All_Volumes_Raw.csv",
        "expected_rows": 480,
        "columns": [
            "Experiment",
            "Engine",
            "Volume",
            "Cache",
            "Execution",
            "Position",
            "Time_ms",
            "Rows",
            "Columns",
        ],
        "numeric": [
            "Volume",
            "Execution",
            "Position",
            "Time_ms",
            "Rows",
            "Columns",
        ],
    },

    "statistics": {
        "filename": "E02_Final_All_Volumes_Statistics.csv",
        "expected_rows": 24,
        "columns": [
            "Engine",
            "Volume",
            "Cache",
            "N",
            "Mean_ms",
            "Median_ms",
            "Min_ms",
            "Max_ms",
            "StdDev_ms",
        ],
        "numeric": [
            "Volume",
            "N",
            "Mean_ms",
            "Median_ms",
            "Min_ms",
            "Max_ms",
            "StdDev_ms",
        ],
    },

    "comparison": {
        "filename": "E02_Final_All_Volumes_Comparison.csv",
        "expected_rows": 24,
        "columns": [
            "Experiment",
            "Volume",
            "Cache",
            "Baseline",
            "Target",
            "Baseline_ms",
            "Target_ms",
            "Difference_ms",
            "Speedup",
            "Gain_pct",
        ],
        "numeric": [
            "Volume",
            "Baseline_ms",
            "Target_ms",
            "Difference_ms",
            "Speedup",
            "Gain_pct",
        ],
    },

    "cache_effects": {
        "filename": "E02_Final_All_Volumes_CacheEffects.csv",
        "expected_rows": 12,
        "columns": [
            "Engine",
            "Volume",
            "Warm_Mean_ms",
            "Cold_Mean_ms",
            "Cache_Gain_pct",
        ],
        "numeric": [
            "Volume",
            "Warm_Mean_ms",
            "Cold_Mean_ms",
            "Cache_Gain_pct",
        ],
    },
}


# ==================================================
# 2. Chargement et validation d'un fichier
# ==================================================

def read_benchmark_file(file_key):

    if file_key not in BENCHMARK_FILES:

        raise ValueError(
            f"Type de fichier inconnu : {file_key}"
        )

    config = BENCHMARK_FILES[file_key]

    path = FINAL_RESULTS_DIR / config["filename"]

    if not path.is_file():

        raise FileNotFoundError(
            f"Fichier introuvable : {path}"
        )

    df = pd.read_csv(
        path,
        sep=",",
        decimal=",",
        encoding="utf-8-sig",
    )

    missing_columns = [
        column
        for column in config["columns"]
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Colonnes manquantes dans {path.name} : "
            f"{missing_columns}"
        )

    df = df[config["columns"]].copy()

    if len(df) != config["expected_rows"]:

        raise ValueError(
            f"Nombre de lignes incorrect dans {path.name} : "
            f"{len(df)} au lieu de "
            f"{config['expected_rows']}"
        )

    for column in config["numeric"]:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        )

    if df.isna().any().any():

        raise ValueError(
            f"Valeurs manquantes dans {path.name}"
        )

    if set(df["Volume"]) != set(VOLUMES):

        raise ValueError(
            f"Volumes incorrects dans {path.name}"
        )

    for column in ["Engine", "Baseline", "Target"]:

        if column in df.columns:

            if not set(df[column]).issubset(ENGINES):

                raise ValueError(
                    f"Moteur inconnu dans {path.name}"
                )

    if "Cache" in df.columns:

        if set(df["Cache"]) != set(CACHE_MODES):

            raise ValueError(
                f"Modes de cache incorrects dans {path.name}"
            )

    return df


# ==================================================
# 3. Chargement des résultats
# ==================================================

@st.cache_data(show_spinner=False)
def load_benchmark_data():

    return {
        key: read_benchmark_file(key)
        for key in BENCHMARK_FILES
    }


# ==================================================
# 4. Filtrage des résultats
# ==================================================

def filter_benchmark_data(
    df,
    volume=None,
    cache=None,
    engines=None,
):

    result = df.copy()

    if volume is not None:

        result = result[
            result["Volume"] == volume
        ]

    if cache is not None and "Cache" in result.columns:

        result = result[
            result["Cache"] == cache
        ]

    if engines is not None and "Engine" in result.columns:

        result = result[
            result["Engine"].isin(engines)
        ]

    return result.reset_index(drop=True)


# ==================================================
# 5. Comparaisons avec SSAS
# ==================================================

def get_ssas_comparisons(
    df,
    volume=None,
    cache=None,
):

    result = filter_benchmark_data(
        df,
        volume=volume,
        cache=cache,
    )

    result = result[
        (result["Target"] == "SSAS")
        & result["Baseline"].isin(["OLTP", "DW"])
    ]

    return result.reset_index(drop=True)
