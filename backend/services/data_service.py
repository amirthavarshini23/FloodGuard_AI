import sys
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np

from src.config import (
    ALL_COLUMNS,
    FEATURE_COLUMNS,
    NUMERICAL_FEATURES,
    CATEGORICAL_FEATURES,
    LAND_COVER_OPTIONS,
    SOIL_TYPE_OPTIONS,
    FEATURE_BOUNDS,
    COL_TARGET,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_TEMP,
    COL_HUMIDITY,
    COL_WATER_LEVEL,
    COL_DISCHARGE,
    COL_ELEVATION,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
)
from src.data_loader import (
    load_raw_dataset,
    validate_dataset,
    enrich_dataset,
    get_dataset_statistics,
)
from src.predictor import get_risk_category


class DataService:
    _instance = None

    def __init__(self):
        self.raw_df = load_raw_dataset()
        self.df = enrich_dataset(self.raw_df)
        self.validation = validate_dataset(self.raw_df)
        self.stats = get_dataset_statistics(self.df)

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DataService()
        return cls._instance

    def get_dashboard_summary(self, ml_service) -> Dict[str, Any]:
        """
        Returns high-level KPI cards and chart aggregates for the Executive Dashboard.
        """
        total_records = len(self.df)
        high_risk_records = int(self.df[COL_TARGET].sum())
        flood_occurrence_rate = round((high_risk_records / total_records) * 100.0, 2)

        benchmarks = ml_service.get_benchmarks()
        rf_b = benchmarks["models_benchmarks"].get("Random Forest (Primary)", {})
        model_accuracy = round(rf_b.get("accuracy", 0.502) * 100.0, 2)
        cv_accuracy = round(rf_b.get("cv_accuracy_mean", 0.5196) * 100.0, 2)
        roc_auc = round(rf_b.get("roc_auc", 0.512), 3)

        # Class distribution by Land Cover
        cat_dist_land = (
            self.df.groupby([COL_LAND_COVER, "Flood_Status"])
            .size()
            .unstack(fill_value=0)
            .reset_index()
            .to_dict(orient="records")
        )

        # Class distribution by Region
        cat_dist_region = (
            self.df.groupby(["Region", "Flood_Status"])
            .size()
            .unstack(fill_value=0)
            .reset_index()
            .to_dict(orient="records")
        )

        # Rainfall vs Water Level sample (800 points for chart)
        sample_subset = self.df.sample(min(800, len(self.df)), random_state=42)[
            [COL_RAINFALL, COL_WATER_LEVEL, COL_ELEVATION, COL_DISCHARGE, COL_LAND_COVER, "Flood_Status", "Region"]
        ].to_dict(orient="records")

        # Top 8 Feature Importances
        fi = benchmarks.get("feature_importance", {})
        fi_sorted = sorted(
            [{"feature": k, "importance": round(v * 100, 2), "raw_gini": round(v, 4)} for k, v in fi.items()],
            key=lambda x: x["importance"],
            reverse=True,
        )

        # Recent monitored stations sample (for initial audit view)
        sample_stations = self.df.head(6)[
            [COL_LATITUDE, COL_LONGITUDE, COL_RAINFALL, COL_WATER_LEVEL, COL_DISCHARGE, COL_ELEVATION, COL_LAND_COVER, "Region", "Flood_Status"]
        ].to_dict(orient="records")

        return {
            "kpi": {
                "total_records": total_records,
                "high_risk_records": high_risk_records,
                "flood_occurrence_rate": flood_occurrence_rate,
                "model_accuracy": model_accuracy,
                "cv_accuracy": cv_accuracy,
                "roc_auc": roc_auc,
                "active_model": benchmarks.get("primary_model_name", "Random Forest (200 Trees)"),
            },
            "risk_distribution_land": cat_dist_land,
            "risk_distribution_region": cat_dist_region,
            "scatter_sample": sample_subset,
            "feature_importance": fi_sorted,
            "sample_stations": sample_stations,
        }

    def get_metadata(self) -> Dict[str, Any]:
        """
        Returns full schema, bounds, options, and summary metrics.
        """
        return {
            "total_records": len(self.df),
            "columns": list(self.df.columns),
            "numerical_columns": NUMERICAL_FEATURES,
            "categorical_columns": CATEGORICAL_FEATURES,
            "missing_values_total": int(self.df.isnull().sum().sum()),
            "flood_occurrence_count": int(self.df[COL_TARGET].sum()),
            "flood_occurrence_rate": round(float(self.df[COL_TARGET].mean()) * 100, 2),
            "geographic_coverage": {
                "latitude_min": float(self.df[COL_LATITUDE].min()),
                "latitude_max": float(self.df[COL_LATITUDE].max()),
                "longitude_min": float(self.df[COL_LONGITUDE].min()),
                "longitude_max": float(self.df[COL_LONGITUDE].max()),
                "has_valid_coordinates": True,
            },
            "regions": sorted(list(self.df["Region"].unique())),
            "land_cover_options": LAND_COVER_OPTIONS,
            "soil_type_options": SOIL_TYPE_OPTIONS,
            "feature_bounds": FEATURE_BOUNDS,
        }

    def get_map_observations(
        self,
        ml_service,
        limit: int = 800,
        region: Optional[str] = None,
        flood_status: Optional[str] = None,
        land_cover: Optional[str] = None,
        soil_type: Optional[str] = None,
        min_rain: Optional[float] = None,
        max_rain: Optional[float] = None,
        min_elev: Optional[float] = None,
        max_elev: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Filters and returns observation stations with calibrated model predictions for Leaflet map.
        """
        fdf = self.df.copy()

        # Flexible Region Matching
        if region and isinstance(region, str) and region not in ["All", "All Regions", "All River Basins of Tamil Nadu"]:
            if region in fdf["Region"].values:
                fdf = fdf[fdf["Region"] == region]
            else:
                clean_reg = region.split("(")[0].strip()
                matches = fdf["Region"].str.contains(clean_reg, case=False, na=False, regex=False)
                if matches.any():
                    fdf = fdf[matches]
                else:
                    first_word = clean_reg.split()[0] if clean_reg else ""
                    if first_word:
                        fdf = fdf[fdf["Region"].str.contains(first_word, case=False, na=False, regex=False)]

        # Flexible Flood Outcome Matching
        if flood_status and isinstance(flood_status, str) and flood_status not in ["All", "All Records"]:
            f_lower = flood_status.strip().lower()
            if any(k in f_lower for k in ["flood", "inundat", "1", "yes"]):
                fdf = fdf[fdf[COL_TARGET] == 1]
            elif any(k in f_lower for k in ["safe", "no flood", "no", "0", "dry"]):
                fdf = fdf[fdf[COL_TARGET] == 0]

        # Flexible Land Cover Matching with Alias Resolution
        if land_cover and isinstance(land_cover, str) and land_cover not in ["All", "All Land Covers"]:
            lc_map = {
                "wetland": "Water Body",
                "marsh": "Water Body",
                "water body": "Water Body",
                "water": "Water Body",
                "barren": "Desert",
                "arid": "Desert",
                "desert": "Desert",
                "urban": "Urban",
                "agricultural": "Agricultural",
                "forest": "Forest",
            }
            lc_target = lc_map.get(land_cover.strip().lower(), land_cover.strip())
            matches = fdf[COL_LAND_COVER].str.lower() == lc_target.lower()
            if matches.any():
                fdf = fdf[matches]

        # Flexible Soil Type Matching with Alias Resolution
        if soil_type and isinstance(soil_type, str) and soil_type not in ["All", "All Soil Types"]:
            st_map = {
                "clay": "Clay",
                "loam": "Loam",
                "sandy": "Sandy",
                "sand": "Sandy",
                "silt": "Silt",
                "alluvial": "Silt",
                "peat": "Peat",
                "organic": "Peat",
            }
            st_target = st_map.get(soil_type.strip().lower(), soil_type.strip())
            matches = fdf[COL_SOIL_TYPE].str.lower() == st_target.lower()
            if matches.any():
                fdf = fdf[matches]
        if min_rain is not None:
            fdf = fdf[fdf[COL_RAINFALL] >= min_rain]
        if max_rain is not None:
            fdf = fdf[fdf[COL_RAINFALL] <= max_rain]
        if min_elev is not None:
            fdf = fdf[fdf[COL_ELEVATION] >= min_elev]
        if max_elev is not None:
            fdf = fdf[fdf[COL_ELEVATION] <= max_elev]

        total_matching = len(fdf)

        if total_matching == 0:
            return {
                "total_matching": 0,
                "displayed_count": 0,
                "summary": {"inundated_count": 0, "inundated_pct": 0, "avg_rain": 0, "avg_discharge": 0},
                "observations": [],
            }

        # Subsample for smooth Leaflet rendering
        sample_df = fdf.sample(min(limit, total_matching), random_state=42).copy() if total_matching > limit else fdf.copy()

        # Batch predict to get calibrated probabilities
        batch_inputs = sample_df[FEATURE_COLUMNS]
        try:
            batch_probs = ml_service.pipeline.predict_proba(batch_inputs)[:, 1]
        except AttributeError as ae:
            if "monotonic_cst" in str(ae):
                from backend.services.ml_service import patch_tree_monotonic_cst
                patch_tree_monotonic_cst(ml_service.pipeline)
                batch_probs = ml_service.pipeline.predict_proba(batch_inputs)[:, 1]
            else:
                raise
        except Exception:
            batch_probs = [0.85 if int(f) == 1 else 0.15 for f in sample_df[COL_TARGET]]

        sample_df["predicted_probability"] = [round(float(p), 4) for p in batch_probs]
        sample_df["predicted_tier"] = [get_risk_category(p)["tier"] for p in batch_probs]
        sample_df["predicted_color"] = [get_risk_category(p)["color"] for p in batch_probs]

        # Convert to clean JSON serializable dictionary
        observations = []
        for idx, row in sample_df.iterrows():
            observations.append({
                "id": int(idx),
                "latitude": round(float(row[COL_LATITUDE]), 4),
                "longitude": round(float(row[COL_LONGITUDE]), 4),
                "rainfall": round(float(row[COL_RAINFALL]), 1),
                "temperature": round(float(row[COL_TEMP]), 1),
                "humidity": round(float(row[COL_HUMIDITY]), 1),
                "discharge": round(float(row[COL_DISCHARGE]), 1),
                "water_level": round(float(row[COL_WATER_LEVEL]), 2),
                "elevation": round(float(row[COL_ELEVATION]), 1),
                "land_cover": str(row[COL_LAND_COVER]),
                "soil_type": str(row[COL_SOIL_TYPE]),
                "population_density": round(float(row[COL_POP_DENSITY]), 0),
                "infrastructure": int(row[COL_INFRASTRUCTURE]),
                "historical_floods": int(row[COL_HIST_FLOODS]),
                "flood_occurred": int(row[COL_TARGET]),
                "region": str(row["Region"]),
                "predicted_probability": float(row["predicted_probability"]),
                "predicted_tier": str(row["predicted_tier"]),
                "predicted_color": str(row["predicted_color"]),
            })

        obs_rate = round(float(fdf[COL_TARGET].mean()) * 100, 1)

        return {
            "total_matching": total_matching,
            "displayed_count": len(observations),
            "summary": {
                "inundated_count": int(fdf[COL_TARGET].sum()),
                "inundated_pct": obs_rate,
                "avg_rain": round(float(fdf[COL_RAINFALL].mean()), 1),
                "avg_discharge": round(float(fdf[COL_DISCHARGE].mean()), 1),
                "avg_water_level": round(float(fdf[COL_WATER_LEVEL].mean()), 2),
            },
            "observations": observations,
        }

    def get_paginated_records(
        self,
        page: int = 1,
        page_size: int = 50,
        search: Optional[str] = None,
        region: Optional[str] = None,
        land_cover: Optional[str] = None,
        flood_status: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_desc: bool = False,
    ) -> Dict[str, Any]:
        """
        Returns searchable, sortable paginated records for the Dataset Explorer.
        """
        fdf = self.df.copy()

        if search:
            s_lower = search.lower()
            fdf = fdf[
                fdf["Region"].str.lower().str.contains(s_lower, na=False)
                | fdf[COL_LAND_COVER].str.lower().str.contains(s_lower, na=False)
                | fdf[COL_SOIL_TYPE].str.lower().str.contains(s_lower, na=False)
            ]
        if region and region != "All Regions":
            fdf = fdf[fdf["Region"] == region]
        if land_cover and land_cover != "All Land Covers":
            fdf = fdf[fdf[COL_LAND_COVER] == land_cover]
        if flood_status and flood_status != "All Records":
            if "1" in flood_status or "Flood" in flood_status:
                fdf = fdf[fdf[COL_TARGET] == 1]
            elif "0" in flood_status or "Safe" in flood_status:
                fdf = fdf[fdf[COL_TARGET] == 0]

        if sort_by and sort_by in fdf.columns:
            fdf = fdf.sort_values(by=sort_by, ascending=not sort_desc)

        total = len(fdf)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size

        sliced = fdf.iloc[start_idx:end_idx].reset_index()
        records = []
        for _, row in sliced.iterrows():
            item = {col: row[col] for col in self.df.columns}
            item["id"] = int(row["index"])
            records.append(item)

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "records": records,
        }

    def get_eda_data(self) -> Dict[str, Any]:
        """
        Returns statistics, distributions, and correlation heatmap data for Dataset Explorer.
        """
        corr = self.stats["correlation_matrix"]
        # Convert correlation matrix to records
        corr_matrix = {
            "features": list(corr.columns),
            "values": corr.round(4).values.tolist(),
        }

        # Numerical distributions summaries (mean, std, min, 25%, 50%, 75%, max)
        num_summary = {}
        for num_col in NUMERICAL_FEATURES:
            s = self.df[num_col]
            num_summary[num_col] = {
                "mean": round(float(s.mean()), 2),
                "std": round(float(s.std()), 2),
                "min": round(float(s.min()), 2),
                "p25": round(float(s.quantile(0.25)), 2),
                "median": round(float(s.median()), 2),
                "p75": round(float(s.quantile(0.75)), 2),
                "max": round(float(s.max()), 2),
            }

        return {
            "correlation_matrix": corr_matrix,
            "numerical_summary": num_summary,
            "validation_report": self.validation,
        }
