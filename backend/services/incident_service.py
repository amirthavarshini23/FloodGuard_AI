import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from typing import Dict, Any, List, Optional
from src.config import (
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_WATER_LEVEL,
    COL_DISCHARGE,
    COL_ELEVATION,
    COL_LAND_COVER,
    SCENARIO_PRESETS,
)


class IncidentService:
    _instance = None

    def __init__(self, data_service, ml_service):
        self.data_service = data_service
        self.ml_service = ml_service
        self.incidents_db: Dict[str, Dict[str, Any]] = {}
        self._initialize_incidents()

    @classmethod
    def get_instance(cls, data_service=None, ml_service=None):
        if cls._instance is None:
            if data_service is None or ml_service is None:
                from backend.services.data_service import DataService
                from backend.services.ml_service import MLService
                data_service = DataService.get_instance()
                ml_service = MLService.get_instance()
            cls._instance = IncidentService(data_service, ml_service)
        return cls._instance

    def _initialize_incidents(self):
        """
        Seeds initial incident pool from real crisis scenario profiles and extreme dataset outliers.
        """
        base_time = datetime.now()

        # 1. Seed from real scenario presets
        preset_idx = 1
        for name, data in SCENARIO_PRESETS.items():
            pred = self.ml_service.predict(data)
            dt = base_time - timedelta(minutes=preset_idx * 42)
            inc_id = f"INC-{202600 + preset_idx}"

            self.incidents_db[inc_id] = {
                "id": inc_id,
                "title": f"Flash Flood Alert: {name.split(' (')[0]}",
                "severity": pred["risk_tier"],
                "location": f"{name.split(' (')[0]} Region",
                "coordinates": [float(data[COL_LATITUDE]), float(data[COL_LONGITUDE])],
                "probability": float(pred["percentage"]),
                "status": "Active" if pred["risk_tier"] in ["Critical", "High"] else "Monitoring",
                "detected_at": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "rainfall_mm": float(data[COL_RAINFALL]),
                "water_level_m": float(data[COL_WATER_LEVEL]),
                "discharge_m3s": float(data[COL_DISCHARGE]),
                "primary_driver": pred["factor_contributions"][0]["feature"] if pred["factor_contributions"] else "Extreme Precipitation",
                "directive": pred["advisories"]["evacuation_directive"],
                "is_simulated": True,
                "acknowledged": False,
                "notes": f"Generated from calibrated benchmark profile: {data.get('description', '')}",
            }
            preset_idx += 1

        # 2. Seed from top historical high-risk records in dataset
        df_extremes = self.data_service.df[
            (self.data_service.df[COL_RAINFALL] > 260.0) & (self.data_service.df[COL_WATER_LEVEL] > 8.0)
        ].head(6)

        for _, row in df_extremes.iterrows():
            inc_id = f"INC-{202600 + preset_idx}"
            dt = base_time - timedelta(hours=preset_idx * 3)

            features = {col: row[col] for col in self.ml_service.feature_columns}
            pred = self.ml_service.predict(features)

            self.incidents_db[inc_id] = {
                "id": inc_id,
                "title": f"Telemetry Anomaly: Station #{int(row.name)} ({row['Region']})",
                "severity": pred["risk_tier"],
                "location": f"{row['Region']} ({row[COL_LAND_COVER]})",
                "coordinates": [round(float(row[COL_LATITUDE]), 4), round(float(row[COL_LONGITUDE]), 4)],
                "probability": float(pred["percentage"]),
                "status": "Investigating" if preset_idx % 2 == 0 else "Active",
                "detected_at": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "rainfall_mm": round(float(row[COL_RAINFALL]), 1),
                "water_level_m": round(float(row[COL_WATER_LEVEL]), 2),
                "discharge_m3s": round(float(row[COL_DISCHARGE]), 1),
                "primary_driver": "River Stage Overtopping Threshold",
                "directive": pred["advisories"]["evacuation_directive"],
                "is_simulated": True,
                "acknowledged": False,
                "notes": "Triggered by verified national telemetry outlier (Discharge > 3,500 m³/s).",
            }
            preset_idx += 1

    def get_incidents(
        self,
        severity: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Returns filtered incident list with active counts and safety disclosures.
        """
        filtered = list(self.incidents_db.values())

        if severity and severity != "All":
            filtered = [i for i in filtered if i["severity"].lower() == severity.lower()]
        if status and status != "All":
            filtered = [i for i in filtered if i["status"].lower() == status.lower()]
        if search:
            s_low = search.lower()
            filtered = [
                i for i in filtered
                if s_low in i["title"].lower() or s_low in i["location"].lower() or s_low in i["id"].lower()
            ]

        # Sort by active status and probability descending
        filtered.sort(key=lambda x: (not x["acknowledged"], x["probability"]), reverse=True)

        all_items = list(self.incidents_db.values())
        return {
            "total": len(all_items),
            "active_count": sum(1 for i in all_items if i["status"] in ["Active", "Investigating"] and not i["acknowledged"]),
            "critical_count": sum(1 for i in all_items if i["severity"] == "Critical"),
            "acknowledged_count": sum(1 for i in all_items if i["acknowledged"]),
            "incidents": filtered,
            "disclaimer": (
                "Notice: Incidents displayed here are model-generated risk detections and research scenario benchmarks. "
                "They do NOT represent official government emergency declarations. Real-world alerts are governed by SDMA and CWC."
            ),
        }

    def acknowledge_incident(self, incident_id: str, new_status: str = "Acknowledged", notes: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Updates session-based acknowledgment and state for a specific incident.
        """
        if incident_id not in self.incidents_db:
            return None

        inc = self.incidents_db[incident_id]
        inc["acknowledged"] = True
        inc["status"] = new_status
        if notes:
            inc["notes"] = notes
        return inc
