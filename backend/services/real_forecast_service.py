"""
FloodGuard AI - Real Water-Level Forecasting Service
Serves real telemetry observations, 6-hour ahead ML water-level forecasts,
and empirical benchmark comparisons against the persistence baseline.
"""

import os
os.environ["LOKY_MAX_CPU_COUNT"] = "2"
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

logger = logging.getLogger("FloodGuard.RealForecastService")

MODEL_PATH = BASE_DIR / "models" / "real_water_level_model.joblib"
METRICS_PATH = BASE_DIR / "models" / "real_model_metrics.json"
FEATURES_PARQUET = BASE_DIR / "data" / "processed" / "cleaned_station_features.parquet"
FEATURES_CSV = BASE_DIR / "data" / "processed" / "cleaned_station_features.csv"
METADATA_PATH = BASE_DIR / "data" / "processed" / "station_metadata.json"


class RealForecastService:
    _instance = None

    def __init__(self):
        self.model_bundle: Optional[Dict[str, Any]] = None
        self.metrics: Optional[Dict[str, Any]] = None
        self.metadata: Optional[Dict[str, Any]] = None
        self.features_df: Optional[pd.DataFrame] = None
        self._load_artifacts()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = RealForecastService()
        return cls._instance

    def _load_artifacts(self):
        """Load trained real-data model bundle, evaluation metrics, and processed data."""
        # Check if artifacts exist; if not, train them
        if not MODEL_PATH.exists() or not METRICS_PATH.exists() or not METADATA_PATH.exists():
            logger.info("Real forecasting artifacts missing. Executing preprocessing and training...")
            from src.real_data_preprocessor import run_pipeline
            from src.real_model_trainer import train_and_evaluate

            run_pipeline()
            train_and_evaluate()

        try:
            logger.info(f"Loading real-data model bundle from {MODEL_PATH}...")
            self.model_bundle = joblib.load(MODEL_PATH)
        except Exception as e:
            logger.warning(f"Failed to unpickle model bundle with current environment: {e}. Retraining in-place...")
            try:
                from src.real_model_trainer import train_and_evaluate
                train_and_evaluate()
                self.model_bundle = joblib.load(MODEL_PATH)
            except Exception as train_err:
                logger.error(f"In-place retrain failed: {train_err}. Falling back to baseline mode.")
                self.model_bundle = None

        logger.info(f"Loading evaluation metrics from {METRICS_PATH}...")
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            self.metrics = json.load(f)

        logger.info(f"Loading station metadata from {METADATA_PATH}...")
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        logger.info("Loading preprocessed station observations...")
        if FEATURES_PARQUET.exists():
            self.features_df = pd.read_parquet(FEATURES_PARQUET)
        elif FEATURES_CSV.exists():
            self.features_df = pd.read_csv(FEATURES_CSV)
        else:
            self.features_df = pd.DataFrame()

        if not self.features_df.empty:
            self.features_df["timestamp"] = pd.to_datetime(self.features_df["timestamp"])

    def get_stations(self) -> List[Dict[str, Any]]:
        """Return list of all 4 real telemetry stations with location and metadata."""
        if not self.metadata:
            return []

        station_list = []
        for stn_name, meta in self.metadata.items():
            best_info = (
                self.metrics.get("stations", {}).get(stn_name, {}).get("best_model", {})
                if self.metrics
                else {}
            )
            base_info = (
                self.metrics.get("stations", {}).get(stn_name, {}).get("models", {}).get("persistence_baseline", {})
                if self.metrics
                else {}
            )

            station_list.append(
                {
                    "station_name": stn_name,
                    "district": meta.get("district"),
                    "river": meta.get("river"),
                    "basin": meta.get("basin"),
                    "latitude": meta.get("latitude"),
                    "longitude": meta.get("longitude"),
                    "date_start": meta.get("date_start"),
                    "date_end": meta.get("date_end"),
                    "valid_samples_count": meta.get("valid_forecast_samples"),
                    "historical_stats": {
                        "min_m": meta.get("min_water_level_m"),
                        "median_m": meta.get("median_water_level_m"),
                        "p90_m": meta.get("p90_water_level_m"),
                        "p99_m": meta.get("p99_water_level_m"),
                        "max_m": meta.get("max_water_level_m"),
                        "unit": "meters",
                    },
                    "nearest_rain_gauge": {
                        "name": meta.get("nearest_rain_station"),
                        "distance_km": meta.get("rain_station_dist_km"),
                    },
                    "model_summary": {
                        "best_algorithm": best_info.get("algorithm_name", "Best Calibrated Model"),
                        "best_rmse_m": best_info.get("rmse_meters"),
                        "baseline_rmse_m": base_info.get("rmse_meters"),
                        "improved_on_baseline": best_info.get("improved_on_persistence", False),
                    },
                    "official_thresholds_available": False,
                    "threshold_source": "None published in NWIC / India-WRIS portal for this site",
                }
            )
        return station_list

    def get_station_history(self, station_name: str, hours: int = 168) -> Dict[str, Any]:
        """
        Return the latest observed time series for a station up to `hours` duration.
        """
        if self.features_df is None or self.features_df.empty:
            return {"error": "Features data not loaded", "observations": []}

        sub = self.features_df[self.features_df["station"] == station_name].sort_values("timestamp")
        if sub.empty:
            return {"error": f"Station '{station_name}' not found", "observations": []}

        recent = sub.tail(min(len(sub), max(12, hours)))

        observations = []
        for _, row in recent.iterrows():
            observations.append(
                {
                    "timestamp": row["timestamp"].strftime("%Y-%m-%d %H:%M"),
                    "water_level_m": round(float(row["water_level_m"]), 3),
                    "rainfall_mm": round(float(row["rainfall_mm"]), 2),
                    "diff_1h": round(float(row.get("wl_diff_1h", 0.0)), 3),
                    "diff_6h": round(float(row.get("wl_diff_6h", 0.0)), 3),
                }
            )

        meta = self.metadata.get(station_name, {})
        return {
            "station_name": station_name,
            "district": meta.get("district"),
            "river": meta.get("river"),
            "count": len(observations),
            "observations": observations,
            "historical_p90_m": meta.get("p90_water_level_m"),
            "historical_p99_m": meta.get("p99_water_level_m"),
            "historical_max_m": meta.get("max_water_level_m"),
        }

    def forecast_stage(self, station_name: str) -> Dict[str, Any]:
        """
        Generate 6-hour ahead water-level forecast for a station using the latest observed window.
        """
        if self.features_df is None or self.features_df.empty:
            return {"error": "Telemetry features not loaded"}

        sub = self.features_df[self.features_df["station"] == station_name].sort_values("timestamp")
        if sub.empty:
            return {"error": f"Station '{station_name}' not found"}

        if len(sub) < 24:
            return {
                "status": "unavailable",
                "error": f"Insufficient historical telemetry: station '{station_name}' has only {len(sub)} observations (minimum 24 hours required for autoregressive lags)",
                "station_name": station_name,
            }

        latest_row = sub.iloc[-1]
        latest_ts = latest_row["timestamp"]
        forecast_ts = latest_ts + pd.Timedelta(hours=6)

        stn_model_data = (
            self.model_bundle.get("station_models", {}).get(station_name)
            if self.model_bundle
            else None
        )
        feature_cols = self.model_bundle.get("feature_columns", []) if self.model_bundle else []

        if feature_cols and latest_row[feature_cols].isna().any():
            missing_cols = [c for c in feature_cols if pd.isna(latest_row[c])]
            return {
                "status": "unavailable",
                "error": f"Incomplete feature telemetry: missing values detected in latest observation window ({missing_cols})",
                "station_name": station_name,
            }

        current_stage = float(latest_row["wl_lag_0"])
        persistence_forecast = current_stage

        if not stn_model_data or not stn_model_data.get("improved_on_persistence", True):
            predicted_stage = persistence_forecast
            expected_rmse = float(stn_model_data["metrics"]["rmse_meters"]) if stn_model_data else 0.45
            expected_mae = float(stn_model_data["metrics"]["mae_meters"]) if stn_model_data else 0.25
            algorithm_key = "persistence_baseline"
            algorithm_display = "Persistence Baseline (W_{t+6} = W_t)"
            improved_flag = False
        else:
            model = stn_model_data.get("model")
            try:
                X_input = pd.DataFrame([latest_row[feature_cols]])
                predicted_stage = float(model.predict(X_input)[0])
                expected_rmse = float(stn_model_data["metrics"]["rmse_meters"])
                expected_mae = float(stn_model_data["metrics"]["mae_meters"])
                algorithm_key = stn_model_data.get("algorithm_key", "ridge_regression")
                algorithm_display = stn_model_data["metrics"].get("algorithm", "Calibrated ML Estimator")
                improved_flag = True
            except Exception as inf_err:
                logger.warning(f"Inference warning for {station_name}: {inf_err}. Defaulting to persistence.")
                predicted_stage = persistence_forecast
                expected_rmse = float(stn_model_data["metrics"].get("rmse_meters", 0.45))
                expected_mae = float(stn_model_data["metrics"].get("mae_meters", 0.25))
                algorithm_key = "persistence_baseline"
                algorithm_display = "Persistence Baseline (W_{t+6} = W_t)"
                improved_flag = False

        meta = self.metadata.get(station_name, {})
        p90 = meta.get("p90_water_level_m", 0.0)
        p99 = meta.get("p99_water_level_m", 0.0)
        hist_max = meta.get("max_water_level_m", 0.0)

        # Stage change trend
        predicted_change = predicted_stage - current_stage
        if abs(predicted_change) < 0.05:
            trend = "Stationary / Stable"
        elif predicted_change > 0:
            trend = f"Rising (+{predicted_change:.2f} m in 6h)"
        else:
            trend = f"Receding ({predicted_change:.2f} m in 6h)"

        # Compare against historical percentiles
        percentile_context = "Within normal historical range"
        if predicted_stage >= p99:
            percentile_context = "Exceeds historical 99th percentile crest level"
        elif predicted_stage >= p90:
            percentile_context = "Exceeds historical 90th percentile elevated level"

        return {
            "status": "available",
            "telemetry_source": "archival_telemetry",
            "station_name": station_name,
            "district": meta.get("district"),
            "river": meta.get("river"),
            "basin": meta.get("basin"),
            "latitude": meta.get("latitude"),
            "longitude": meta.get("longitude"),
            "observation_timestamp": latest_ts.strftime("%Y-%m-%d %H:%M"),
            "forecast_timestamp": forecast_ts.strftime("%Y-%m-%d %H:%M"),
            "forecast_horizon_hours": 6,
            "units": "meters",
            "current_water_level_m": round(current_stage, 3),
            "forecasted_water_level_m": round(predicted_stage, 3),
            "persistence_baseline_m": round(persistence_forecast, 3),
            "predicted_change_m": round(predicted_change, 3),
            "trend": trend,
            "model_metadata": {
                "algorithm": algorithm_key,
                "algorithm_display": algorithm_display,
                "expected_mae_m": round(expected_mae, 4),
                "expected_rmse_m": round(expected_rmse, 4),
                "confidence_interval_68_pct": [
                    round(predicted_stage - expected_rmse, 3),
                    round(predicted_stage + expected_rmse, 3),
                ],
                "improved_on_persistence": improved_flag,
            },
            "historical_context": {
                "median_m": meta.get("median_water_level_m"),
                "p90_m": p90,
                "p99_m": p99,
                "max_recorded_m": hist_max,
                "percentile_context": percentile_context,
                "historical_reference_note": "P90 and P99 percentiles are descriptive statistical reference levels from historical observations, not official statutory danger thresholds.",
            },
            "official_threshold_notice": (
                "Statutory warning/danger marks are not published in official portal records for this hydrometric site. "
                "Forecast displays projected physical stage (m) with historical quantile context. "
                "Official evacuation or flood declaration must follow State Disaster Management Authority (TNSDMA) alerts."
            ),
        }

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Return the complete evaluation metrics dictionary."""
        return self.metrics or {}
