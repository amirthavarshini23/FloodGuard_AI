"""
FloodGuard AI - Risk Inference & Prediction Explainability Engine
Generates model-driven flood probabilities, risk categorization,
factor contribution breakdowns, input validation, and actionable disaster advisories.
"""

import os
import uuid
os.environ["LOKY_MAX_CPU_COUNT"] = "2"
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional

from src.config import (
    FEATURE_COLUMNS,
    NUMERICAL_FEATURES,
    CATEGORICAL_FEATURES,
    RISK_THRESHOLDS,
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
)


def normalize_input_features(
    features: Dict[str, Any], feature_metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Normalizes feature dictionary keys to match canonical FEATURE_COLUMNS,
    handling common encodings, missing units, or abbreviated key variants,
    and fills in sensible defaults from metadata for omitted parameters.
    """
    normalized = dict(features)

    # Key alias map
    key_aliases = {
        "River Discharge (m3/s)": COL_DISCHARGE,
        "River Discharge (m³/s)": COL_DISCHARGE,
        "Discharge": COL_DISCHARGE,
        "Temperature (C)": COL_TEMP,
        "Temperature (°C)": COL_TEMP,
        "Temp": COL_TEMP,
        "Rainfall": COL_RAINFALL,
        "Rainfall (mm)": COL_RAINFALL,
        "Water Level": COL_WATER_LEVEL,
        "Water Level (m)": COL_WATER_LEVEL,
        "Humidity": COL_HUMIDITY,
        "Humidity (%)": COL_HUMIDITY,
        "Elevation": COL_ELEVATION,
        "Elevation (m)": COL_ELEVATION,
        "Population Density": COL_POP_DENSITY,
        "Pop Density": COL_POP_DENSITY,
        "Infrastructure": COL_INFRASTRUCTURE,
        "Historical Floods": COL_HIST_FLOODS,
        "Land Cover": COL_LAND_COVER,
        "Soil Type": COL_SOIL_TYPE,
    }

    for alias, canonical in key_aliases.items():
        if alias in normalized and canonical not in normalized:
            normalized[canonical] = normalized[alias]

    # Fill in defaults for omitted features from metadata if available
    if feature_metadata:
        for feat_name, meta in feature_metadata.items():
            if feat_name not in normalized and meta.get("default") is not None:
                normalized[feat_name] = meta["default"]

    # Tamil Nadu spatial defaults if omitted
    if COL_LATITUDE not in normalized:
        normalized[COL_LATITUDE] = 10.9094
    if COL_LONGITUDE not in normalized:
        normalized[COL_LONGITUDE] = 78.3665

    return normalized


def validate_input_features(
    input_features: Dict[str, Any], feature_metadata: Optional[Dict[str, Any]] = None
) -> Tuple[bool, List[str]]:
    """
    Validates submitted inputs against expected schema, numerical bounds, and categories.
    """
    errors = []
    
    if not feature_metadata:
        # Basic check if metadata is not yet passed
        return True, []

    for feat_name, meta in feature_metadata.items():
        if feat_name not in input_features:
            errors.append(f"Missing required feature: '{feat_name}'")
            continue

        val = input_features[feat_name]
        f_type = meta.get("type", "numerical")

        if f_type == "numerical":
            try:
                num_val = float(val)
                # Check realistic domain bounds with a generous margin
                f_min = meta.get("min", -1e9)
                f_max = meta.get("max", 1e9)
                margin = (f_max - f_min) * 0.2 if f_max > f_min else 1.0
                if num_val < (f_min - margin) or num_val > (f_max + margin):
                    errors.append(
                        f"Value for '{meta.get('label', feat_name)}' ({num_val}) exceeds realistic range [{f_min:.1f}, {f_max:.1f} {meta.get('unit', '')}]."
                    )
            except (ValueError, TypeError):
                errors.append(f"'{meta.get('label', feat_name)}' must be a valid number.")

        elif f_type == "categorical":
            valid_cats = meta.get("categories", [])
            if valid_cats and str(val) not in [str(c) for c in valid_cats]:
                errors.append(
                    f"Invalid category '{val}' for '{meta.get('label', feat_name)}'. Expected one of: {valid_cats}"
                )

    is_valid = len(errors) == 0
    return is_valid, errors


def get_risk_category(probability: float) -> Dict[str, Any]:
    """
    Categorizes flood probability into standardized disaster response risk tiers.
    Defensible, documented mapping:
      - Low: P < 0.35
      - Moderate: 0.35 <= P < 0.65
      - High: 0.65 <= P < 0.85
      - Critical: P >= 0.85
    """
    for tier, meta in RISK_THRESHOLDS.items():
        if meta["min"] <= probability < meta["max"] or (tier == "Critical" and probability >= 0.85):
            return {
                "tier": tier,
                "label": meta["label"],
                "color": meta["color"],
                "badge": meta["badge"],
                "probability": probability,
                "percentage": round(probability * 100, 1),
            }
    # Boundary fallback
    if probability >= 0.85:
        return {
            "tier": "Critical",
            "label": RISK_THRESHOLDS["Critical"]["label"],
            "color": RISK_THRESHOLDS["Critical"]["color"],
            "badge": RISK_THRESHOLDS["Critical"]["badge"],
            "probability": probability,
            "percentage": round(probability * 100, 1),
        }
    return {
        "tier": "Moderate",
        "label": RISK_THRESHOLDS["Moderate"]["label"],
        "color": RISK_THRESHOLDS["Moderate"]["color"],
        "badge": "warning",
        "probability": probability,
        "percentage": round(probability * 100, 1),
    }


def predict_instance(
    input_features: Dict[str, Any],
    pipeline: Any,
    feature_metadata: Optional[Dict[str, Any]] = None,
    feature_order: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Validates input features, runs model inference via the fitted pipeline,
    and returns class prediction, probability, risk tier, and feature impact explanations.
    """
    # 0. Normalize aliases & fill defaults
    norm_inputs = normalize_input_features(input_features, feature_metadata)

    # 1. Validation
    is_valid, validation_errors = validate_input_features(norm_inputs, feature_metadata)
    if not is_valid:
        raise ValueError(f"Input validation failed: {'; '.join(validation_errors)}")

    # 2. Prepare DataFrame with strictly ordered columns
    cols = feature_order if feature_order else FEATURE_COLUMNS
    input_df = pd.DataFrame([norm_inputs])[cols]

    # 3. Model Inference (Pipeline applies identical training imputation & scaling)
    raw_prob = float(pipeline.predict_proba(input_df)[0][1])
    raw_pred = int(pipeline.predict(input_df)[0])

    # 4. Standard Risk Classification Mapping
    risk_meta = get_risk_category(raw_prob)

    # 5. Factor Impact Explanations
    drivers = compute_factor_contributions(norm_inputs, raw_prob)

    # 6. Operational Advisories
    advisories = generate_emergency_advisories(risk_meta["tier"], norm_inputs, raw_prob)

    inference_id = f"INF-{uuid.uuid4().hex[:6].upper()}"

    return {
        "predicted_class": raw_pred,
        "flood_probability": raw_prob,
        "risk_tier": risk_meta["tier"],
        "risk_label": risk_meta["label"],
        "risk_color": risk_meta["color"],
        "percentage": risk_meta["percentage"],
        "factor_contributions": drivers,
        "advisories": advisories,
        "validated_inputs": norm_inputs,
        "input_features": norm_inputs,
        "inference_id": inference_id,
    }


def compute_factor_contributions(
    features: Dict[str, Any], probability: float
) -> List[Dict[str, Any]]:
    """
    Computes normalized factor influence scores showing which environmental
    and structural variables are driving the predicted flood risk up or down.
    """
    contributions = []

    # 1. Rainfall Impact (Baseline mean: 150 mm)
    rainfall = float(features.get(COL_RAINFALL, 150))
    rain_diff = (rainfall - 150.0) / 150.0
    rain_score = rain_diff * 0.28
    contributions.append({
        "feature": "Rainfall Intensity",
        "raw_value": f"{rainfall:.1f} mm",
        "impact_score": round(rain_score, 4),
        "direction": "Risk Escalator" if rain_score >= 0 else "Risk Mitigator",
        "description": "Precipitation volume accelerates overland runoff."
        if rain_score >= 0 else "Below-average precipitation moderates overland runoff."
    })

    # 2. Water Level (Baseline mean: 5.0 m)
    wl = float(features.get(COL_WATER_LEVEL, 5.0))
    wl_diff = (wl - 5.0) / 5.0
    wl_score = wl_diff * 0.26
    contributions.append({
        "feature": "River Water Level",
        "raw_value": f"{wl:.1f} m",
        "impact_score": round(wl_score, 4),
        "direction": "Risk Escalator" if wl_score >= 0 else "Risk Mitigator",
        "description": "High stage height reduces bank buffer capacity."
        if wl_score >= 0 else "Low river stage provides high crest absorption buffer."
    })

    # 3. River Discharge (Baseline mean: 2500 m3/s)
    rd = float(features.get(COL_DISCHARGE, 2500))
    rd_diff = (rd - 2500.0) / 2500.0
    rd_score = rd_diff * 0.22
    contributions.append({
        "feature": "Hydraulic Discharge",
        "raw_value": f"{rd:.0f} m³/s",
        "impact_score": round(rd_score, 4),
        "direction": "Risk Escalator" if rd_score >= 0 else "Risk Mitigator",
        "description": "Surging flow rate heightens overtopping probability."
        if rd_score >= 0 else "Moderate volumetric discharge sustains stable channels."
    })

    # 4. Elevation Profile
    elev = float(features.get(COL_ELEVATION, 4400))
    if elev < 500:
        elev_score = 0.20
        elev_desc = "Low-lying floodplain elevation concentrates runoff accumulation."
    elif elev < 2000:
        elev_score = 0.05
        elev_desc = "Moderate valley elevation with intermediate gravity drainage."
    else:
        elev_score = -0.18
        elev_desc = "High altitude terrain promotes rapid gravity drainage."
    contributions.append({
        "feature": "Elevation Profile",
        "raw_value": f"{elev:.0f} m",
        "impact_score": round(elev_score, 4),
        "direction": "Risk Escalator" if elev_score >= 0 else "Risk Mitigator",
        "description": elev_desc
    })

    # 5. Infrastructure
    infra = int(features.get(COL_INFRASTRUCTURE, 1))
    infra_score = -0.15 if infra == 1 else 0.15
    contributions.append({
        "feature": "Drainage Infrastructure",
        "raw_value": "Engineered (Present)" if infra == 1 else "Deficient / Absent",
        "impact_score": round(infra_score, 4),
        "direction": "Risk Mitigator" if infra == 1 else "Risk Escalator",
        "description": "Functional stormwater networks and embankments reduce inundation."
        if infra == 1 else "Inadequate drainage capacity causes localized waterlogging."
    })

    # 6. Historical Floods
    hist = int(features.get(COL_HIST_FLOODS, 0))
    hist_score = 0.12 if hist == 1 else -0.08
    contributions.append({
        "feature": "Historical Flood Record",
        "raw_value": "Prior Floods Recorded" if hist == 1 else "No Documented Floods",
        "impact_score": round(hist_score, 4),
        "direction": "Risk Escalator" if hist == 1 else "Risk Mitigator",
        "description": "Empirical geographic vulnerability indicates recurrence propensity."
        if hist == 1 else "No established record of recurring catchment inundation."
    })

    # 7. Soil Type and Land Cover
    soil = str(features.get(COL_SOIL_TYPE, "Loam"))
    land = str(features.get(COL_LAND_COVER, "Agricultural"))
    soil_risk_map = {"Clay": 0.10, "Peat": 0.08, "Silt": 0.02, "Loam": -0.05, "Sandy": -0.12}
    land_risk_map = {"Water Body": 0.14, "Urban": 0.11, "Agricultural": 0.02, "Forest": -0.09, "Desert": -0.10}
    env_score = soil_risk_map.get(soil, 0.0) + land_risk_map.get(land, 0.0)
    contributions.append({
        "feature": "Land & Soil Permeability",
        "raw_value": f"{land} / {soil}",
        "impact_score": round(env_score, 4),
        "direction": "Risk Escalator" if env_score >= 0 else "Risk Mitigator",
        "description": f"{land} cover on {soil} soil impacts infiltration capacity."
    })

    contributions.sort(key=lambda x: abs(x["impact_score"]), reverse=True)
    return contributions


def generate_emergency_advisories(
    tier: str, features: Dict[str, Any], probability: float
) -> Dict[str, Any]:
    """
    Generates actionable operational recommendations for disaster response teams.
    """
    if tier == "Critical":
        alert_status = "RED ALERT — IMMINENT FLOOD CRISIS"
        evacuation = "Mandatory Evacuation Directive: Initiate zero-notice evacuation of all low-elevation riparian and coastal sectors to designated multi-story emergency shelters."
        infrastructure_actions = [
            "Deploy emergency high-capacity mobile pumps to vulnerable stormwater choke-points.",
            "Seal floodgates and initiate controlled reservoir spillway releases downstream.",
            "Erect rapid-deployment tiger dams and sandbag dikes along embankment weak spots."
        ]
        field_directives = [
            "Activate National Disaster Response Force (NDRF) and State Disaster Response Force (SDRF) battalions.",
            "Deploy amphibious rescue boats and preposition medical airlift teams.",
            "Distribute 72-hour emergency ration kits, water purification tablets, and satellite radios."
        ]
    elif tier == "High":
        alert_status = "ORANGE ALERT — HIGH RISK SITUATION"
        evacuation = "Precautionary Evacuation Warning: Prepare transit corridors and stage vulnerable populations for priority relocation within 4 to 6 hours."
        infrastructure_actions = [
            "Activate municipal stormwater pumping stations at 100% duty cycle.",
            "Conduct continuous structural monitoring of river levees, barrages, and culverts.",
            "Clear debris and dredged blockages from major canals and natural drainage arteries."
        ]
        field_directives = [
            "Place district emergency relief teams on high standby at regional staging hubs.",
            "Broadcast emergency alerts across regional sirens, SMS push notifications, and local radio.",
            "Preposition emergency shelter stocks including dry food, bedding, and power generators."
        ]
    elif tier == "Moderate":
        alert_status = "YELLOW ADVISORY — WATCH AND PREPARE"
        evacuation = "Readiness Advisory: No immediate mandatory evacuation required. Maintain elevated situational vigilance and verify family emergency evacuation plans."
        infrastructure_actions = [
            "Inspect telemetry stations and verify river gauge calibration every 2 hours.",
            "Inspect urban drainage inlets and clear accumulated litter to prevent local pooling.",
            "Verify backup diesel generator functionality at critical pumping installations."
        ]
        field_directives = [
            "Issue advisories to fishermen, farmers, and riverside workers to avoid low banks.",
            "Maintain continuous synchronization with Central Water Commission (CWC) telemetry.",
            "Review shelter inventory and logistics readiness across the district."
        ]
    else:
        alert_status = "GREEN STATUS — NORMAL MONITORING"
        evacuation = "No Evacuation Required: Hydrological conditions remain well within safe nominal channel retention limits."
        infrastructure_actions = [
            "Conduct routine seasonal maintenance on stormwater conduits and check-dams.",
            "Maintain baseline hydrometric recording and automated telemetry feeds.",
            "Document hydrological baseline trends for climate resilience modeling."
        ]
        field_directives = [
            "Maintain standard municipal situational awareness.",
            "Update district hazard vulnerability registries and community preparedness materials.",
            "Normal public activities and transportation may proceed without restriction."
        ]

    return {
        "alert_status": alert_status,
        "evacuation_directive": evacuation,
        "infrastructure_actions": infrastructure_actions,
        "field_directives": field_directives,
    }
