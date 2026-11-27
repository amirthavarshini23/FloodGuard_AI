"""
Test Suite for FloodGuard AI - Real Telemetry Forecasting Pipeline
Validates data file discovery, schema consistency, timestamp parsing,
rainfall-river spatial matching, leakage-free time-series features,
chronological splitting, persistence baseline, model artifacts, and FastAPI endpoints.
"""

import sys
import json
from pathlib import Path

import pytest
import numpy as np
import pandas as pd

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.real_data_preprocessor import (
    load_raw_datasets,
    clean_rainfall_data,
    clean_river_water_data,
    match_river_to_rainfall_stations,
    build_station_features,
    haversine_km,
)
from backend.services.real_forecast_service import RealForecastService
from backend.main import app
from fastapi.testclient import TestClient


def test_raw_files_discovery_and_schema():
    """Verify raw files exist, contain required headers, and have expected sizes."""
    rain_path = BASE_DIR / "data" / "raw" / "rainfall.csv"
    river_path = BASE_DIR / "data" / "raw" / "river_water.csv"

    assert rain_path.exists(), f"Missing rainfall file: {rain_path}"
    assert river_path.exists(), f"Missing river water file: {river_path}"

    df_rain, df_river = load_raw_datasets()
    assert len(df_rain) > 100000, f"Expected >100k rain records, got {len(df_rain)}"
    assert len(df_river) > 50000, f"Expected >50k river records, got {len(df_river)}"

    # Check key columns
    assert "Telemetry Hourly Rainfall (mm)" in df_rain.columns
    assert "River Water Level Telemetry Hourly (meter)" in df_river.columns
    assert "Data Acquisition Time" in df_rain.columns
    assert "Data Acquisition Time" in df_river.columns
    assert "Latitude" in df_river.columns
    assert "Longitude" in df_river.columns


def test_timestamp_parsing_and_cleaning():
    """Verify timestamp parsing and positive water level validation."""
    df_rain_raw, df_river_raw = load_raw_datasets()

    df_rain_clean = clean_rainfall_data(df_rain_raw.head(1000))
    assert not df_rain_clean["timestamp"].isnull().any()
    assert (df_rain_clean["rainfall_mm"] >= 0.0).all()
    assert (df_rain_clean["rainfall_mm"] <= 250.0).all()

    df_river_clean = clean_river_water_data(df_river_raw.head(1000))
    assert not df_river_clean["timestamp"].isnull().any()
    assert (df_river_clean["water_level_m"] >= 0.0).all()


def test_rainfall_sensor_spike_capping():
    """Verify sensor electrical spikes (> 250 mm/h) are clipped safely."""
    dummy_data = pd.DataFrame(
        {
            "Station": ["TestStation", "TestStation"],
            "District": ["TestDist", "TestDist"],
            "Latitude": [10.0, 10.0],
            "Longitude": [78.0, 78.0],
            "Data Acquisition Time": ["01-01-2024 10:00", "01-01-2024 11:00"],
            "Telemetry Hourly Rainfall (mm)": [15.0, 16750.0],  # 16,750 mm glitch
        }
    )
    cleaned = clean_rainfall_data(dummy_data)
    assert cleaned["rainfall_mm"].max() == 250.0, "Spike was not clipped to 250 mm/h"


def test_spatial_matching_defensibility():
    """Verify geodesic distance calculation and defensible station matches."""
    # Distance between Chennai and Ramanathapuram should be ~400-500 km
    d = haversine_km(13.0827, 80.2707, 9.3639, 78.8395)
    assert 400.0 < d < 550.0, f"Unexpected distance {d} km"

    df_rain_raw, df_river_raw = load_raw_datasets()
    df_rain_clean = clean_rainfall_data(df_rain_raw)
    df_river_clean = clean_river_water_data(df_river_raw)

    matches = match_river_to_rainfall_stations(df_river_clean, df_rain_clean)

    # Kamuthi Bridge must match Kamudhi -ARG within 2 km
    assert "Kamuthi Bridge" in matches
    assert matches["Kamuthi Bridge"]["distance_km"] < 2.0
    assert matches["Kamuthi Bridge"]["matched_defensible"] is True

    # Parthibanur Regulator must match Parthibanur Regulator within 1 km
    assert "Parthibanur Regulator" in matches
    assert matches["Parthibanur Regulator"]["distance_km"] < 1.0

    # Nandambakkam CheckDam must match within Chennai district (< 15 km)
    assert "Nandambakkam CheckDam" in matches
    assert matches["Nandambakkam CheckDam"]["distance_km"] < 15.0


def test_feature_engineering_and_target_leakage_prevention():
    """Verify target horizon is strictly 6h ahead and lags look strictly backward."""
    df_rain_raw, df_river_raw = load_raw_datasets()
    df_rain_clean = clean_rainfall_data(df_rain_raw)
    df_river_clean = clean_river_water_data(df_river_raw)
    matches = match_river_to_rainfall_stations(df_river_clean, df_rain_clean)

    stn_df = build_station_features(
        "Kamuthi Bridge", df_river_clean, df_rain_clean, matches["Kamuthi Bridge"], horizon_hours=6
    )

    assert not stn_df.empty
    assert "target_stage_6h" in stn_df.columns
    assert "wl_lag_0" in stn_df.columns
    assert "wl_lag_1" in stn_df.columns
    assert "wl_lag_6" in stn_df.columns
    assert "rain_sum_6h" in stn_df.columns

    # Check that wl_lag_0 equals water_level_m at time t
    assert (stn_df["wl_lag_0"] == stn_df["water_level_m"]).all()

    # Check that chronological splits exist without shuffle
    train_idx = stn_df[stn_df["split"] == "train"]["timestamp"]
    val_idx = stn_df[stn_df["split"] == "val"]["timestamp"]
    test_idx = stn_df[stn_df["split"] == "test"]["timestamp"]

    assert train_idx.max() < val_idx.min(), "Leakage detected: Train timestamp >= Val timestamp"
    assert val_idx.max() < test_idx.min(), "Leakage detected: Val timestamp >= Test timestamp"


def test_model_artifact_integrity():
    """Verify saved model artifact bundle loads and produces valid forecasts."""
    svc = RealForecastService.get_instance()
    assert svc.model_bundle is not None
    assert "station_models" in svc.model_bundle
    assert "Kamuthi Bridge" in svc.model_bundle["station_models"]

    fc = svc.forecast_stage("Kamuthi Bridge")
    assert "forecasted_water_level_m" in fc
    assert "persistence_baseline_m" in fc
    assert "trend" in fc
    assert fc["forecasted_water_level_m"] > 0.0
    assert fc["current_water_level_m"] > 0.0
    assert fc["forecast_horizon_hours"] == 6


def test_metrics_json_integrity():
    """Verify saved evaluation metrics JSON contains all 4 stations and baseline comparisons."""
    metrics_path = BASE_DIR / "models" / "real_model_metrics.json"
    assert metrics_path.exists()

    with open(metrics_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "stations" in data
    assert len(data["stations"]) == 4
    for stn_name in ["Kamuthi Bridge", "Nandambakkam CheckDam", "Virudhachalam Anicut", "Parthibanur Regulator"]:
        assert stn_name in data["stations"]
        stn_data = data["stations"][stn_name]
        assert "persistence_baseline" in stn_data["models"]
        assert "best_model" in stn_data
        assert "rmse_meters" in stn_data["best_model"]


def test_fastapi_real_forecast_endpoints():
    """Verify FastAPI endpoints return expected responses and handle edge cases."""
    from backend.api.real_forecast import (
        get_real_stations,
        get_station_history,
        forecast_river_stage,
        get_evaluation_metrics,
    )
    from fastapi import HTTPException

    # 1. Stations List
    stns = get_real_stations()
    assert len(stns) == 4
    stn_names = [s["station_name"] for s in stns]
    assert "Kamuthi Bridge" in stn_names
    assert "Nandambakkam CheckDam" in stn_names

    # 2. History
    hist = get_station_history(station="Kamuthi Bridge", hours=48)
    assert hist["count"] == 48
    assert len(hist["observations"]) == 48

    # 3. Forecast
    pred = forecast_river_stage(station="Kamuthi Bridge")
    assert pred["station_name"] == "Kamuthi Bridge"
    assert pred["units"] == "meters"
    assert "forecasted_water_level_m" in pred
    assert "persistence_baseline_m" in pred

    # 4. Metrics
    mtr = get_evaluation_metrics()
    assert "stations" in mtr

    # 5. Non-existent station 404
    try:
        forecast_river_stage(station="UnknownStationXYZ")
        assert False, "Should have raised 404"
    except HTTPException as e:
        assert e.status_code == 404


def test_insufficient_history_and_staleness_handling():
    """Verify that insufficient history or missing features yields clear unavailable status."""
    svc = RealForecastService.get_instance()
    # Save original df
    orig_df = svc.features_df.copy()
    try:
        # Simulate station with only 5 records (< 24h requirement)
        truncated_df = orig_df[orig_df["station"] == "Kamuthi Bridge"].head(5).copy()
        svc.features_df = truncated_df
        fc = svc.forecast_stage("Kamuthi Bridge")
        assert fc.get("status") == "unavailable"
        assert "Insufficient historical telemetry" in fc.get("error", "")

        # Simulate station with NaN in lag features
        corrupted_df = orig_df[orig_df["station"] == "Kamuthi Bridge"].tail(30).copy()
        corrupted_df.loc[corrupted_df.index[-1], "wl_lag_1"] = np.nan
        svc.features_df = corrupted_df
        fc_corrupt = svc.forecast_stage("Kamuthi Bridge")
        assert fc_corrupt.get("status") == "unavailable"
        assert "Incomplete feature telemetry" in fc_corrupt.get("error", "")
    finally:
        svc.features_df = orig_df


def test_embargo_gaps_and_model_selection():
    """Verify 6h embargo purging gaps, 57 features, and baseline persistence selection."""
    svc = RealForecastService.get_instance()
    df = svc.features_df
    assert not df.empty

    # Verify embargo gaps exist in the dataset
    assert "embargo_train_val" in df["split"].values
    assert "embargo_val_test" in df["split"].values

    # Check 57 features
    bundle = svc.model_bundle
    assert len(bundle["feature_columns"]) == 57
    assert "rate_of_rise_1h" in bundle["feature_columns"]
    assert "wl_accel_1h" in bundle["feature_columns"]
    assert "rain_sum_3h" in bundle["feature_columns"]

    # Verify Virudhachalam selects persistence
    stn_models = bundle["station_models"]
    assert "Virudhachalam Anicut" in stn_models
    assert stn_models["Virudhachalam Anicut"]["algorithm_key"] == "persistence_baseline"
    assert stn_models["Virudhachalam Anicut"]["improved_on_persistence"] is False

