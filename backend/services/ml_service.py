import sys
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from typing import Dict, Any, List, Tuple
import pandas as pd
import numpy as np

from src.config import (
    FEATURE_COLUMNS,
    FEATURE_BOUNDS,
    SCENARIO_PRESETS,
    COL_TARGET,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_TEMP,
    COL_HUMIDITY,
    COL_DISCHARGE,
    COL_WATER_LEVEL,
    COL_ELEVATION,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
)
from src.model_trainer import load_or_train_pipeline
from src.predictor import predict_instance, get_risk_category, validate_input_features


def patch_tree_monotonic_cst(pipeline_or_model):
    """Ensure all sub-estimators in ensembles have monotonic_cst for scikit-learn 1.4+ cross-version compatibility."""
    if pipeline_or_model is None:
        return
    model = pipeline_or_model
    if hasattr(pipeline_or_model, "named_steps"):
        model = pipeline_or_model.named_steps.get("classifier", pipeline_or_model)
    if hasattr(model, "estimators_"):
        for sub_est in model.estimators_:
            if not hasattr(sub_est, "monotonic_cst"):
                try:
                    sub_est.monotonic_cst = None
                except Exception:
                    pass


class MLService:
    _instance = None

    def __init__(self):
        self.pipeline, self.metadata = load_or_train_pipeline()
        patch_tree_monotonic_cst(self.pipeline)
        self.feature_columns = self.metadata.get("feature_columns", FEATURE_COLUMNS)
        self.feature_metadata = self.metadata.get("feature_metadata", {})
        self.models_benchmarks = self.metadata.get("models_benchmarks", {})
        self.feature_importance = self.metadata.get("feature_importance", {})

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = MLService()
        return cls._instance

    def predict(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Runs calibrated ML prediction on the given input features.
        """
        res = predict_instance(
            input_features=input_features,
            pipeline=self.pipeline,
            feature_metadata=self.feature_metadata,
            feature_order=self.feature_columns,
        )
        return res

    def get_presets(self) -> List[Dict[str, Any]]:
        """
        Returns all predefined real-world crisis scenario presets.
        """
        presets_list = []
        for name, data in SCENARIO_PRESETS.items():
            desc = data.get("description", "")
            feat_copy = {k: v for k, v in data.items() if k != "description"}
            presets_list.append({
                "name": name,
                "description": desc,
                "features": feat_copy,
            })
        return presets_list

    def get_feature_metadata(self) -> Dict[str, Any]:
        """
        Returns schema, defaults, min, max, step, unit, and groups for all features.
        """
        return {
            "feature_columns": self.feature_columns,
            "feature_metadata": self.feature_metadata,
            "feature_bounds": FEATURE_BOUNDS,
        }

    def simulate_scenario(self, baseline_features: Dict[str, Any], modified_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Computes side-by-side What-If scenario simulation comparing baseline and modified parameters.
        """
        baseline_res = self.predict(baseline_features)
        modified_res = self.predict(modified_features)

        p_base = baseline_res["flood_probability"]
        p_mod = modified_res["flood_probability"]
        p_delta = round((p_mod - p_base) * 100, 2)

        tier_changed = baseline_res["risk_tier"] != modified_res["risk_tier"]

        # Calculate deltas for key numerical features
        deltas = {}
        for k in self.feature_columns:
            val_base = baseline_features.get(k)
            val_mod = modified_features.get(k)
            if isinstance(val_base, (int, float)) and isinstance(val_mod, (int, float)):
                deltas[k] = {
                    "baseline": val_base,
                    "modified": val_mod,
                    "delta": round(val_mod - val_base, 2),
                }
            else:
                deltas[k] = {
                    "baseline": val_base,
                    "modified": val_mod,
                    "changed": val_base != val_mod,
                }

        # Generate insightful analytical summary
        if p_delta > 0:
            summary = f"Simulated stress increases flood probability by +{p_delta}% (from {baseline_res['percentage']}% to {modified_res['percentage']}%)."
        elif p_delta < 0:
            summary = f"Simulated mitigation reduces flood probability by {p_delta}% (from {baseline_res['percentage']}% to {modified_res['percentage']}%)."
        else:
            summary = f"Simulated changes result in no net shift in estimated flood probability ({baseline_res['percentage']}%)."

        if tier_changed:
            summary += f" Risk tier escalated/shifted from {baseline_res['risk_tier']} to {modified_res['risk_tier']}."

        return {
            "baseline": baseline_res,
            "modified": modified_res,
            "probability_delta": p_delta,
            "risk_tier_changed": tier_changed,
            "summary": summary,
            "feature_deltas": deltas,
        }

    def get_benchmarks(self) -> Dict[str, Any]:
        """
        Returns empirical model benchmarks, cross-validation metrics, and ROC curves.
        """
        return {
            "primary_model_name": self.metadata.get("primary_model_name", "Random Forest (Primary)"),
            "models_benchmarks": self.models_benchmarks,
            "feature_importance": self.feature_importance,
            "train_samples": self.metadata.get("train_samples", 8000),
            "test_samples": self.metadata.get("test_samples", 2000),
            "total_samples": self.metadata.get("total_samples", 10000),
            "trained_at": self.metadata.get("trained_at", ""),
        }
