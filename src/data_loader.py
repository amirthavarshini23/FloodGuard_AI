"""
FloodGuard AI - Data Loader & Validation Module
Handles safe ingestion, schema validation, and spatial enrichment of the India Flood Risk dataset.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, Tuple

from src.config import (
    DATA_PATH,
    ALL_COLUMNS,
    FEATURE_COLUMNS,
    NUMERICAL_FEATURES,
    CATEGORICAL_FEATURES,
    COL_TARGET,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_TEMP,
    COL_HUMIDITY,
    COL_DISCHARGE,
    COL_WATER_LEVEL,
    COL_ELEVATION,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    MACRO_REGIONS,
)


def load_raw_dataset(filepath: Path = DATA_PATH) -> pd.DataFrame:
    """
    Safely loads the India Flood Risk Prediction CSV dataset without modifying the source.
    """
    if not filepath.exists():
        raise FileNotFoundError(
            f"Dataset not found at expected path: {filepath}. Please ensure 'flood_risk_dataset_india.csv' is present."
        )

    # Read UTF-8 encoded dataset
    try:
        df = pd.read_csv(filepath, encoding="utf-8")
    except UnicodeDecodeError:
        # Fallback to CP1252 if UTF-8 fails
        df = pd.read_csv(filepath, encoding="cp1252")

    return df.copy()


def validate_dataset(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Validates schema integrity, data types, null counts, and value boundaries.
    """
    errors = []
    warnings = []

    # Check required columns
    missing_cols = [col for col in ALL_COLUMNS if col not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns in dataset: {missing_cols}")

    # Check row count
    rows, cols = df.shape
    if rows < 100:
        warnings.append(f"Small dataset detected ({rows} rows). Expected at least 1,000 records.")

    # Check null values
    null_counts = df.isnull().sum().to_dict()
    total_nulls = int(df.isnull().sum().sum())
    if total_nulls > 0:
        warnings.append(f"Dataset contains {total_nulls} missing values.")

    # Check target column
    target_dist = {}
    if COL_TARGET in df.columns:
        target_counts = df[COL_TARGET].value_counts().to_dict()
        total = len(df)
        target_dist = {
            "counts": target_counts,
            "proportions": {k: round(v / total, 4) for k, v in target_counts.items()},
        }
        if set(df[COL_TARGET].dropna().unique()) - {0, 1}:
            errors.append(f"Target column '{COL_TARGET}' contains values outside binary set {{0, 1}}.")
    else:
        errors.append(f"Target column '{COL_TARGET}' is missing from the dataset.")

    is_valid = len(errors) == 0

    return {
        "is_valid": is_valid,
        "rows": rows,
        "columns": cols,
        "null_counts": null_counts,
        "total_nulls": total_nulls,
        "target_distribution": target_dist,
        "errors": errors,
        "warnings": warnings,
    }


def assign_macro_region(lat: float, lon: float) -> str:
    """
    Maps geographic coordinates to Tamil Nadu river basins and hydrological zones for spatial analytics.
    """
    for region_name, bounds in MACRO_REGIONS.items():
        lat_min, lat_max = bounds["lat_range"]
        lon_min, lon_max = bounds["lon_range"]
        if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
            return region_name
    
    # Geographic fallbacks across Tamil Nadu
    if lat >= 12.5:
        return "Chennai Coastal Basin (Chennai, Tiruvallur, Chengalpattu)"
    elif lat >= 11.5:
        return "Vellar & Pennaiyar Basin (Cuddalore, Viluppuram, Kallakurichi)"
    elif lat >= 10.5 and lon >= 78.5:
        return "Cauvery Delta Basin (Thanjavur, Tiruvarur, Nagapattinam, Trichy)"
    elif lat >= 10.5:
        return "Kongu & Western Ghats Zone (Coimbatore, Tiruppur, Erode, Nilgiris, Salem)"
    elif lat >= 9.5 and lon >= 78.0:
        return "Gundar & Southern River Basin (Ramanathapuram, Sivaganga, Virudhunagar)"
    elif lat >= 9.5:
        return "Vaigai & Central Basin (Madurai, Dindigul, Theni)"
    elif lat >= 12.0 and lon < 79.0:
        return "Northern Inland Zone (Vellore, Ranipet, Tirupathur, Dharmapuri, Krishnagiri)"
    else:
        return "Tamirabarani & Deep South Basin (Thoothukudi, Tirunelveli, Tenkasi, Kanyakumari)"


def enrich_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enriches dataset with spatial tags and hydrological composite indicators for EDA.
    Does not modify the original data file.
    """
    df_enriched = df.copy()

    # Assign Macro-Region
    if COL_LATITUDE in df_enriched.columns and COL_LONGITUDE in df_enriched.columns:
        df_enriched["Region"] = [
            assign_macro_region(lat, lon)
            for lat, lon in zip(df_enriched[COL_LATITUDE], df_enriched[COL_LONGITUDE])
        ]

    # Hydrological Indices
    if COL_RAINFALL in df_enriched.columns and COL_ELEVATION in df_enriched.columns:
        # Runoff Potential: High rainfall on low elevation yields higher runoff potential
        df_enriched["Runoff_Index"] = df_enriched[COL_RAINFALL] / (df_enriched[COL_ELEVATION] + 50.0)

    if COL_DISCHARGE in df_enriched.columns and COL_WATER_LEVEL in df_enriched.columns:
        # Hydraulic Volume Load
        df_enriched["Hydraulic_Load"] = (df_enriched[COL_DISCHARGE] * df_enriched[COL_WATER_LEVEL]) / 1000.0

    if COL_RAINFALL in df_enriched.columns and COL_HUMIDITY in df_enriched.columns:
        # Atmospheric Saturation
        df_enriched["Moisture_Index"] = (df_enriched[COL_RAINFALL] * df_enriched[COL_HUMIDITY]) / 100.0

    # Risk Label
    if COL_TARGET in df_enriched.columns:
        df_enriched["Flood_Status"] = df_enriched[COL_TARGET].map({1: "Flood Occurred", 0: "No Flood"})

    return df_enriched


def get_dataset_statistics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Returns comprehensive descriptive statistics, correlations, and frequency distributions.
    """
    num_df = df.select_dtypes(include=[np.number])
    stats_df = num_df.describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]

    # Correlation matrix
    corr_matrix = num_df.corr().round(4)

    # Categorical distributions
    cat_dists = {}
    for cat_col in CATEGORICAL_FEATURES:
        if cat_col in df.columns:
            cat_dists[cat_col] = df[cat_col].value_counts().to_dict()

    return {
        "summary_table": stats_df,
        "correlation_matrix": corr_matrix,
        "categorical_distributions": cat_dists,
        "total_records": len(df),
    }
