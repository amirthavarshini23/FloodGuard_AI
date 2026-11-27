"""
FloodGuard AI - Real Telemetry Data Preprocessor
Processes real Tamil Nadu hourly rainfall and river water-level datasets from NWIC / India-WRIS.
Resamples to continuous 1-hour grids, performs spatial matching between river gauges and rain gauges,
engineers leakage-free time-series features, and assigns strict chronological train/val/test splits.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Tuple, Optional

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("FloodGuard.RealDataPreprocessor")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate geodesic distance in kilometers between two lat/lon points."""
    r_lat1, r_lon1, r_lat2, r_lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = r_lat2 - r_lat1
    dlon = r_lon2 - r_lon1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(r_lat1) * np.cos(r_lat2) * np.sin(dlon / 2.0) ** 2
    return float(6367.0 * 2 * np.arcsin(np.sqrt(a)))


def load_raw_datasets(
    raw_dir: Optional[Path] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw rainfall and river water-level CSVs."""
    r_dir = raw_dir or RAW_DIR
    rain_path = r_dir / "rainfall.csv"
    river_path = r_dir / "river_water.csv"

    if not rain_path.exists():
        raise FileNotFoundError(f"Rainfall file not found: {rain_path}")
    if not river_path.exists():
        raise FileNotFoundError(f"River water file not found: {river_path}")

    logger.info(f"Loading rainfall data from {rain_path}...")
    df_rain = pd.read_csv(rain_path, low_memory=False)
    logger.info(f"Rainfall loaded: {len(df_rain)} records, {len(df_rain.columns)} columns.")

    logger.info(f"Loading river water data from {river_path}...")
    df_river = pd.read_csv(river_path, low_memory=False)
    logger.info(f"River water loaded: {len(df_river)} records, {len(df_river.columns)} columns.")

    return df_rain, df_river


def clean_rainfall_data(df_rain: pd.DataFrame) -> pd.DataFrame:
    """
    Clean rainfall telemetry:
    - Standardize column names
    - Parse timestamps (%d-%m-%Y %H:%M)
    - Deduplicate (station, timestamp)
    - Filter sensor glitch spikes (> 250 mm/h clipped to 250 mm/h)
    """
    df = df_rain.copy()
    col_map = {
        "Station": "station",
        "District": "district",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "Data Acquisition Time": "timestamp_str",
        "Telemetry Hourly Rainfall (mm)": "rainfall_mm",
    }
    df = df.rename(columns=col_map)
    df["timestamp"] = pd.to_datetime(df["timestamp_str"], format="%d-%m-%Y %H:%M", errors="coerce")
    df = df.dropna(subset=["timestamp", "rainfall_mm"])

    # Sensor glitch clipping: physical world record for peninsular India is ~250mm/hr
    outlier_count = (df["rainfall_mm"] > 250.0).sum()
    if outlier_count > 0:
        logger.info(f"Capping {outlier_count} rainfall telemetry glitch spikes (> 250 mm/h) to 250 mm/h.")
        df["rainfall_mm"] = df["rainfall_mm"].clip(0.0, 250.0)

    # Deduplicate station-time
    initial_len = len(df)
    df = df.sort_values("timestamp").drop_duplicates(subset=["station", "timestamp"], keep="last")
    if len(df) < initial_len:
        logger.info(f"Removed {initial_len - len(df)} duplicate rainfall observations.")

    return df[["station", "district", "latitude", "longitude", "timestamp", "rainfall_mm"]]


def clean_river_water_data(df_river: pd.DataFrame) -> pd.DataFrame:
    """
    Clean river water-level telemetry:
    - Standardize column names
    - Parse timestamps (%d-%m-%Y %H:%M)
    - Deduplicate (station, timestamp)
    - Validate positive water level readings
    """
    df = df_river.copy()
    col_map = {
        "Station": "station",
        "District": "district",
        "River": "river",
        "Basin": "basin",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "RL_of_zeroGauge": "rl_zero_gauge",
        "MeanSeaLevel": "mean_sea_level",
        "Data Acquisition Time": "timestamp_str",
        "River Water Level Telemetry Hourly (meter)": "water_level_m",
    }
    df = df.rename(columns=col_map)
    df["timestamp"] = pd.to_datetime(df["timestamp_str"], format="%d-%m-%Y %H:%M", errors="coerce")
    df = df.dropna(subset=["timestamp", "water_level_m"])

    # Basic physical sanity check (water level > 0 and < 150m for Tamil Nadu rivers)
    df["water_level_m"] = df["water_level_m"].clip(0.0, 150.0)

    # Deduplicate station-time
    initial_len = len(df)
    df = df.sort_values("timestamp").drop_duplicates(subset=["station", "timestamp"], keep="last")
    if len(df) < initial_len:
        logger.info(f"Removed {initial_len - len(df)} duplicate river water-level observations.")

    return df[
        [
            "station",
            "district",
            "river",
            "basin",
            "latitude",
            "longitude",
            "rl_zero_gauge",
            "mean_sea_level",
            "timestamp",
            "water_level_m",
        ]
    ]


def match_river_to_rainfall_stations(
    df_river_clean: pd.DataFrame, df_rain_clean: pd.DataFrame
) -> Dict[str, Dict]:
    """Find the closest rainfall station for each river station and verify defensibility."""
    river_stns = df_river_clean[["station", "district", "latitude", "longitude"]].drop_duplicates("station")
    rain_stns = df_rain_clean[["station", "district", "latitude", "longitude"]].drop_duplicates("station")

    matches = {}
    for _, r in river_stns.iterrows():
        min_dist = float("inf")
        best_match = None

        for _, p in rain_stns.iterrows():
            d = haversine_km(r["latitude"], r["longitude"], p["latitude"], p["longitude"])
            if d < min_dist:
                min_dist = d
                best_match = p

        matches[r["station"]] = {
            "river_station": r["station"],
            "river_district": r["district"],
            "rain_station": best_match["station"],
            "rain_district": best_match["district"],
            "distance_km": round(min_dist, 2),
            "matched_defensible": bool(min_dist <= 25.0),
        }
        logger.info(
            f"Matched River '{r['station']}' -> Rain '{best_match['station']}' "
            f"({min_dist:.2f} km, Defensible: {min_dist <= 25.0})"
        )

    return matches


def build_station_features(
    station_name: str,
    df_river_clean: pd.DataFrame,
    df_rain_clean: pd.DataFrame,
    station_match: Dict,
    horizon_hours: int = 6,
) -> pd.DataFrame:
    """
    Construct continuous 1-hour time series for a single station with leakage-free lag features.
    Samples crossing telemetry gaps are excluded by requiring continuous 24h history and t+6 target.
    """
    r_sub = df_river_clean[df_river_clean["station"] == station_name].sort_values("timestamp")
    if r_sub.empty:
        return pd.DataFrame()

    # Resample river stage to 1-hour intervals (take last reading in each hour)
    r_hourly = (
        r_sub.set_index("timestamp")["water_level_m"]
        .resample("1h")
        .last()
    )

    # Rainfall alignment
    rain_stn_name = station_match["rain_station"]
    p_sub = df_rain_clean[df_rain_clean["station"] == rain_stn_name].sort_values("timestamp")
    if not p_sub.empty:
        # Sum rainfall within the hour; missing hours in tipping-bucket telemetry = 0.0 mm
        p_hourly = (
            p_sub.set_index("timestamp")["rainfall_mm"]
            .resample("1h")
            .sum()
            .fillna(0.0)
        )
    else:
        p_hourly = pd.Series(0.0, index=r_hourly.index)

    # Align on full date range
    start_dt = r_hourly.index.min()
    end_dt = r_hourly.index.max()
    full_idx = pd.date_range(start_dt, end_dt, freq="1h")

    aligned_wl = r_hourly.reindex(full_idx)
    aligned_rain = p_hourly.reindex(full_idx).fillna(0.0)

    df = pd.DataFrame(index=full_idx)
    df["station"] = station_name
    df["timestamp"] = full_idx
    df["water_level_m"] = aligned_wl
    df["rainfall_mm"] = aligned_rain

    # Target: stage horizon_hours ahead
    df["target_stage_6h"] = df["water_level_m"].shift(-horizon_hours)

    # Persistence baseline feature: current water level W_t
    df["wl_lag_0"] = df["water_level_m"]

    # Autoregressive Lags
    for lag in [1, 2, 3, 6, 12, 24]:
        df[f"wl_lag_{lag}"] = df["water_level_m"].shift(lag)

    # Momentum & Rate of Stage Change
    df["wl_diff_1h"] = df["water_level_m"] - df["water_level_m"].shift(1)
    df["wl_diff_2h"] = df["water_level_m"] - df["water_level_m"].shift(2)
    df["wl_diff_3h"] = df["water_level_m"] - df["water_level_m"].shift(3)
    df["wl_diff_6h"] = df["water_level_m"] - df["water_level_m"].shift(6)
    df["wl_diff_12h"] = df["water_level_m"] - df["water_level_m"].shift(12)
    df["wl_diff_24h"] = df["water_level_m"] - df["water_level_m"].shift(24)

    # Velocity & Acceleration
    df["rate_of_rise_1h"] = df["wl_diff_1h"]
    df["rate_of_rise_3h"] = df["wl_diff_3h"] / 3.0
    df["rate_of_rise_6h"] = df["wl_diff_6h"] / 6.0
    df["wl_accel_1h"] = df["wl_diff_1h"] - df["wl_diff_1h"].shift(1)
    df["wl_accel_3h"] = df["rate_of_rise_1h"] - df["rate_of_rise_3h"]

    # Rolling statistics strictly looking backward over 3h, 6h, 12h, 24h
    for w in [3, 6, 12, 24]:
        df[f"wl_mean_{w}h"] = df["water_level_m"].rolling(w).mean()
        df[f"wl_std_{w}h"] = df["water_level_m"].rolling(w).std()
        df[f"wl_max_{w}h"] = df["water_level_m"].rolling(w).max()
        df[f"wl_min_{w}h"] = df["water_level_m"].rolling(w).min()
        df[f"wl_spread_{w}h"] = df[f"wl_max_{w}h"] - df[f"wl_min_{w}h"]

    # Cyclical temporal features
    hour = df.index.hour
    month = df.index.month
    df["hour"] = hour
    df["month"] = month
    df["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)
    df["month_sin"] = np.sin(2 * np.pi * month / 12.0)
    df["month_cos"] = np.cos(2 * np.pi * month / 12.0)

    # Rainfall antecedent features
    for lag in [0, 1, 2, 3]:
        df[f"rain_lag_{lag}"] = df["rainfall_mm"].shift(lag)
    df["rain_sum_3h"] = df["rainfall_mm"].rolling(3).sum()
    df["rain_sum_6h"] = df["rainfall_mm"].rolling(6).sum()
    df["rain_sum_12h"] = df["rainfall_mm"].rolling(12).sum()
    df["rain_sum_24h"] = df["rainfall_mm"].rolling(24).sum()
    df["rain_diff_1h"] = df["rainfall_mm"] - df["rainfall_mm"].shift(1)

    # Binary indicators & regime flags
    df["is_rising_1h"] = (df["wl_diff_1h"] > 0.005).astype(float)
    df["is_rising_3h"] = (df["wl_diff_3h"] > 0.010).astype(float)
    df["has_rain_6h"] = (df["rain_sum_6h"] > 0.1).astype(float)
    df["has_rain_24h"] = (df["rain_sum_24h"] > 0.1).astype(float)

    # Metadata columns
    df["latitude"] = r_sub["latitude"].iloc[0]
    df["longitude"] = r_sub["longitude"].iloc[0]
    df["district"] = r_sub["district"].iloc[0]
    df["river"] = r_sub["river"].iloc[0]
    df["basin"] = r_sub["basin"].iloc[0]

    # Drop any row with NaN in features or target (drops gap boundaries and tail)
    clean_df = df.dropna().copy()

    # Chronological Split: 70% Train, 15% Validation, 15% Test with 6h Purge Embargo
    n = len(clean_df)
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)

    split_col = np.array(["train"] * n, dtype=object)
    # Purge 6-hour embargo window prior to validation to prevent target overlap
    split_col[n_train - horizon_hours : n_train] = "embargo_train_val"
    split_col[n_train : n_train + n_val - horizon_hours] = "val"
    # Purge 6-hour embargo window prior to test
    split_col[n_train + n_val - horizon_hours : n_train + n_val] = "embargo_val_test"
    split_col[n_train + n_val :] = "test"
    clean_df["split"] = split_col

    logger.info(
        f"Station '{station_name}': {len(clean_df)} valid chronological records "
        f"(Train: {n_train}, Val: {n_val}, Test: {n - n_train - n_val})"
    )

    return clean_df


def run_pipeline() -> Tuple[pd.DataFrame, Dict]:
    """Execute complete preprocessing and save artifacts."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df_rain_raw, df_river_raw = load_raw_datasets()
    df_rain_clean = clean_rainfall_data(df_rain_raw)
    df_river_clean = clean_river_water_data(df_river_raw)

    # Spatial matching
    matches = match_river_to_rainfall_stations(df_river_clean, df_rain_clean)

    # Build features for each river station
    all_stations_dfs = []
    metadata = {}

    stations = df_river_clean["station"].unique().tolist()
    for stn in stations:
        stn_df = build_station_features(stn, df_river_clean, df_rain_clean, matches[stn])
        if not stn_df.empty:
            all_stations_dfs.append(stn_df)
            r_sub = df_river_clean[df_river_clean["station"] == stn]
            metadata[stn] = {
                "station_name": stn,
                "district": r_sub["district"].iloc[0],
                "river": r_sub["river"].iloc[0],
                "basin": r_sub["basin"].iloc[0],
                "latitude": float(r_sub["latitude"].iloc[0]),
                "longitude": float(r_sub["longitude"].iloc[0]),
                "rl_zero_gauge": float(r_sub["rl_zero_gauge"].iloc[0]),
                "mean_sea_level": float(r_sub["mean_sea_level"].iloc[0]),
                "raw_readings_count": int(len(r_sub)),
                "valid_forecast_samples": int(len(stn_df)),
                "min_water_level_m": round(float(stn_df["water_level_m"].min()), 3),
                "median_water_level_m": round(float(stn_df["water_level_m"].median()), 3),
                "p90_water_level_m": round(float(stn_df["water_level_m"].quantile(0.90)), 3),
                "p99_water_level_m": round(float(stn_df["water_level_m"].quantile(0.99)), 3),
                "max_water_level_m": round(float(stn_df["water_level_m"].max()), 3),
                "date_start": str(stn_df["timestamp"].min()),
                "date_end": str(stn_df["timestamp"].max()),
                "nearest_rain_station": matches[stn]["rain_station"],
                "rain_station_dist_km": matches[stn]["distance_km"],
                "train_samples": int((stn_df["split"] == "train").sum()),
                "val_samples": int((stn_df["split"] == "val").sum()),
                "test_samples": int((stn_df["split"] == "test").sum()),
            }

    combined_df = pd.concat(all_stations_dfs, ignore_index=True)

    # Save outputs
    clean_river_path_csv = PROCESSED_DIR / "cleaned_river_water.csv"
    clean_river_path_parquet = PROCESSED_DIR / "cleaned_river_water.parquet"
    features_path_csv = PROCESSED_DIR / "cleaned_station_features.csv"
    features_path_parquet = PROCESSED_DIR / "cleaned_station_features.parquet"
    metadata_path = PROCESSED_DIR / "station_metadata.json"

    logger.info(f"Saving cleaned river water to {clean_river_path_csv} and {clean_river_path_parquet}...")
    df_river_clean.to_csv(clean_river_path_csv, index=False)
    df_river_clean.to_parquet(clean_river_path_parquet, index=False)

    logger.info(f"Saving engineered station features to {features_path_csv} and {features_path_parquet}...")
    combined_df.to_csv(features_path_csv, index=False)
    combined_df.to_parquet(features_path_parquet, index=False)

    logger.info(f"Saving station metadata to {metadata_path}...")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    logger.info(
        f"Pipeline complete! Processed {len(combined_df)} samples across {len(stations)} stations. "
        f"Artifacts saved in {PROCESSED_DIR}."
    )
    return combined_df, metadata


if __name__ == "__main__":
    run_pipeline()
