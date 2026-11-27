"""
FloodGuard AI - Machine Learning Flood Risk Inference Engine
Module 2: Dynamic Feature Form Generation, Multi-parameter Inference, and Action Directives
"""

import sys
import json
from datetime import datetime
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from src.config import (
    COLORS,
    FEATURE_COLUMNS,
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
)
from src.app_state import get_cached_dataset, get_cached_model
from src.predictor import (
    predict_instance,
    get_risk_category,
    validate_input_features,
)
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
    render_risk_gauge_chart,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — Flood Risk Prediction",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="Prediction")

# Session State for History
if "prediction_history" not in st.session_state:
    st.session_state["prediction_history"] = []

# Load Model Pipeline & Features
try:
    raw_data, df, val_report, data_stats = get_cached_dataset()
    ml_pipeline, model_meta = get_cached_model()
except Exception as e:
    st.error(f"Critical error loading model pipeline: {e}")
    st.stop()

feature_metadata = model_meta.get("feature_metadata", {})
feature_columns = model_meta.get("feature_columns", FEATURE_COLUMNS)

# Sea Side Hero Header
render_hero_header(
    title="Machine Learning Flood Risk Inference Engine",
    subtitle="Calibrated probabilistic risk estimation generated dynamically from trained model feature metadata.",
    badge_text="Ensemble Inference v2.4",
    model_status="Random Forest (200 Trees) • Calibrated",
)

# -----------------------------------------------------------------------------
# Scenario Preset Selector (Sea Side Card)
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="fg-card" style="padding: 1rem 1.25rem; margin-bottom: 1rem; border-left: 4px solid {COLORS['sea_deep']};">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.35rem;">
            <div class="fg-card-title" style="margin: 0; font-size: 0.98rem; color: {COLORS['sea_deep']};">
                ⚡ Crisis Scenario Profiles & Telemetry Presets
            </div>
            <span style="background: {COLORS['sea_sand']}; color: #784D00; font-size: 0.7rem; font-weight: 700; padding: 0.18rem 0.55rem; border-radius: 9999px;">
                1-Click Disaster Testing
            </span>
        </div>
        <div class="fg-card-subtitle" style="margin-bottom: 0.6rem;">
            Instantly populate environmental variables with validated historical disaster benchmarks.
        </div>
    """,
    unsafe_allow_html=True,
)
preset_keys = ["Custom Entry"] + list(SCENARIO_PRESETS.keys())
preset_choice = st.selectbox(
    "Select Scenario Preset:",
    preset_keys,
    index=1,
    label_visibility="collapsed",
)

if preset_choice != "Custom Entry":
    preset_data = SCENARIO_PRESETS[preset_choice]
    st.markdown(
        f"""
        <div style="background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-left: 3px solid {COLORS['sea_wave']}; padding: 0.55rem 0.9rem; border-radius: 6px; font-size: 0.83rem; color: {COLORS['text_primary']}; margin-top: 0.4rem;">
            <b>Scenario Context:</b> {preset_data.get('description', '')}
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    preset_data = {}
st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Dynamic Form Generation from Model Feature Metadata
# -----------------------------------------------------------------------------
user_inputs = {}

with st.form("dynamic_risk_inference_form"):
    # Group features by domain
    geo_feats = [c for c in feature_columns if feature_metadata.get(c, {}).get("group") == "Geographic"]
    hydro_feats = [c for c in feature_columns if feature_metadata.get(c, {}).get("group") == "Hydrometeorological"]
    env_feats = [c for c in feature_columns if feature_metadata.get(c, {}).get("group") in ["Environmental", "Socio-Structural", "General"]]

    # Section 1: Geographic & Terrain Parameters
    if geo_feats:
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid {COLORS['border']}; padding-bottom: 0.4rem; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 0.92rem; color: {COLORS['sea_deep']};">
                    📍 1. Geospatial Coordinates & Elevation Profile
                </div>
                <span style="font-size: 0.72rem; color: {COLORS['text_muted']}; font-weight: 600;">Spatial Domain</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        g_cols = st.columns(len(geo_feats))
        for idx, feat_name in enumerate(geo_feats):
            meta = feature_metadata.get(feat_name, {})
            unit = meta.get("unit", "")
            lbl = f"{meta.get('label', feat_name)} ({unit})" if unit else meta.get("label", feat_name)
            val_preset = preset_data.get(feat_name, meta.get("default", 0.0))

            with g_cols[idx]:
                if "Lat" in feat_name or "Lon" in feat_name:
                    user_inputs[feat_name] = st.number_input(
                        lbl,
                        min_value=float(meta.get("min", 0.0)),
                        max_value=float(meta.get("max", 100.0)),
                        value=float(val_preset),
                        step=0.01,
                        format="%.2f",
                        help=meta.get("desc", ""),
                    )
                else:
                    user_inputs[feat_name] = st.number_input(
                        lbl,
                        min_value=float(meta.get("min", 0.0)),
                        max_value=float(meta.get("max", 10000.0)),
                        value=float(val_preset),
                        step=25.0,
                        format="%.1f",
                        help=meta.get("desc", ""),
                    )

    # Section 2: Hydrometeorological Stress
    if hydro_feats:
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid {COLORS['border']}; padding-bottom: 0.4rem; margin-top: 1rem; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 0.92rem; color: {COLORS['sea_deep']};">
                    🌧️ 2. Meteorological & Hydrological Stress
                </div>
                <span style="font-size: 0.72rem; color: {COLORS['text_muted']}; font-weight: 600;">Physical Drivers</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        h_cols = st.columns(min(len(hydro_feats), 3))
        for idx, feat_name in enumerate(hydro_feats):
            meta = feature_metadata.get(feat_name, {})
            unit = meta.get("unit", "")
            lbl = f"{meta.get('label', feat_name)} ({unit})" if unit else meta.get("label", feat_name)
            val_preset = preset_data.get(feat_name, meta.get("default", 0.0))
            col_container = h_cols[idx % len(h_cols)]

            with col_container:
                c_min = float(meta.get("min", 0.0))
                c_max = float(meta.get("max", 100.0))
                step = 0.1 if c_max <= 20.0 else (0.5 if "Temp" in feat_name else (25.0 if "Discharge" in feat_name else 1.0))
                user_inputs[feat_name] = st.slider(
                    lbl,
                    min_value=c_min,
                    max_value=c_max,
                    value=float(val_preset),
                    step=step,
                    help=meta.get("desc", ""),
                )

    # Section 3: Environmental & Socio-Structural Vulnerability
    if env_feats:
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid {COLORS['border']}; padding-bottom: 0.4rem; margin-top: 1rem; margin-bottom: 0.75rem;">
                <div style="font-weight: 700; font-size: 0.92rem; color: {COLORS['sea_deep']};">
                    🏘️ 3. Environmental & Socio-Structural Vulnerability
                </div>
                <span style="font-size: 0.72rem; color: {COLORS['text_muted']}; font-weight: 600;">Vulnerability Factors</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        e_cols = st.columns(min(len(env_feats), 3))
        for idx, feat_name in enumerate(env_feats):
            meta = feature_metadata.get(feat_name, {})
            lbl = meta.get("label", feat_name)
            val_preset = preset_data.get(feat_name)
            col_container = e_cols[idx % len(e_cols)]

            with col_container:
                if meta.get("type") == "categorical":
                    cats = meta.get("categories", [])
                    default_cat = val_preset if val_preset in cats else (cats[0] if cats else "")
                    user_inputs[feat_name] = st.selectbox(
                        lbl,
                        cats,
                        index=cats.index(default_cat) if default_cat in cats else 0,
                        help=meta.get("desc", ""),
                    )
                elif meta.get("is_binary"):
                    default_bin = int(val_preset) if val_preset is not None else int(meta.get("default", 0))
                    fmt = (
                        (lambda x: "Engineered (Present)" if x == 1 else "Deficient / Absent")
                        if "Infra" in feat_name
                        else (lambda x: "Prior Floods (1)" if x == 1 else "No Documented Floods (0)")
                    )
                    user_inputs[feat_name] = st.selectbox(
                        lbl,
                        [1, 0],
                        format_func=fmt,
                        index=0 if default_bin == 1 else 1,
                        help=meta.get("desc", ""),
                    )
                else:
                    user_inputs[feat_name] = st.number_input(
                        f"{lbl} ({meta.get('unit', '')})",
                        min_value=float(meta.get("min", 0.0)),
                        max_value=float(meta.get("max", 10000.0)),
                        value=float(val_preset) if val_preset is not None else float(meta.get("default", 100.0)),
                        step=50.0,
                        help=meta.get("desc", ""),
                    )

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    run_prediction = st.form_submit_button("⚡ Execute ML Flood Risk Inference", use_container_width=True)

# Input Validation & Prediction Execution
is_valid, val_errors = validate_input_features(user_inputs, feature_metadata)

if not is_valid:
    for err in val_errors:
        st.error(f"Validation Error: {err}")
    st.stop()

try:
    pred_res = predict_instance(
        input_features=user_inputs,
        pipeline=ml_pipeline,
        feature_metadata=feature_metadata,
        feature_order=feature_columns,
    )
except Exception as e:
    st.error(f"Prediction failed: {e}")
    st.stop()

# Log to session state history if submitted
if run_prediction:
    log_entry = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Scenario": preset_choice,
        "Coordinates": f"{user_inputs.get(COL_LATITUDE, 0.0):.2f}°N, {user_inputs.get(COL_LONGITUDE, 0.0):.2f}°E",
        "Rainfall (mm)": user_inputs.get(COL_RAINFALL, 0.0),
        "Water Level (m)": user_inputs.get(COL_WATER_LEVEL, 0.0),
        "Discharge (m³/s)": user_inputs.get(COL_DISCHARGE, 0.0),
        "Elevation (m)": user_inputs.get(COL_ELEVATION, 0.0),
        "Predicted Risk": f"{pred_res['percentage']}%",
        "Risk Tier": pred_res["risk_tier"],
        "Decision": "Flood Occurred" if pred_res["predicted_class"] == 1 else "No Flood",
    }
    st.session_state["prediction_history"].insert(0, log_entry)

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Result Presentation Card with Sea Side Styling
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="fg-card" style="border-top: 4px solid {pred_res['risk_color']};">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 1rem;">
            <div>
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.35rem;">
                    <span style="background-color: {pred_res['risk_color']}; color: #FFFFFF; font-size: 0.74rem; font-weight: 700; padding: 0.25rem 0.75rem; border-radius: 9999px; text-transform: uppercase;">
                        {pred_res['risk_tier']} Risk Level
                    </span>
                    <span style="font-size: 0.75rem; font-weight: 600; color: {COLORS['text_muted']};">
                        Inference ID #{hash(str(user_inputs)) % 100000:05d}
                    </span>
                </div>
                <h2 style="margin: 0.2rem 0; font-size: 1.85rem; color: {COLORS['text_primary']};">
                    Calculated Flood Probability: {pred_res['percentage']}%
                </h2>
                <div style="font-size: 0.86rem; color: {COLORS['text_secondary']};">
                    Binary Classifier Decision: <b>{'FLOOD OCCURRENCE (1)' if pred_res['predicted_class'] == 1 else 'NO INUNDATION (0)'}</b>
                    &bull; Model: Random Forest (200 Trees) &bull; Calibrated Probability Distribution
                </div>
            </div>
            <div style="background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 0.6rem 1rem; text-align: right;">
                <div style="font-size: 0.7rem; font-weight: 700; color: {COLORS['text_muted']}; text-transform: uppercase;">Confidence Score</div>
                <div style="font-size: 1.25rem; font-weight: 800; color: {pred_res['risk_color']};">
                    {max(pred_res['flood_probability'], 1 - pred_res['flood_probability']) * 100:.1f}%
                </div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Gauge + Factor Impact Breakdown Harmonized
col_g, col_f = st.columns([1, 1.45])

with col_g:
    st.markdown(
        """
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">Risk Probability Gauge</div>
            <div class="fg-card-subtitle">Calibrated threshold mapping across risk tiers.</div>
        """,
        unsafe_allow_html=True,
    )
    gauge_chart = render_risk_gauge_chart(
        pred_res["flood_probability"], pred_res["risk_tier"], pred_res["risk_color"]
    )
    gauge_chart.update_layout(height=250, margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(gauge_chart, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_f:
    st.markdown(
        """
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">Dominant Environmental Drivers</div>
            <div class="fg-card-subtitle">
                Key variables exerting upward or downward pressure on estimated risk.
            </div>
        """,
        unsafe_allow_html=True,
    )
    drivers_df = pd.DataFrame(pred_res["factor_contributions"])

    fig_drivers = px.bar(
        drivers_df,
        x="impact_score",
        y="feature",
        orientation="h",
        color="direction",
        color_discrete_map={
            "Risk Escalator": COLORS["risk_critical"],
            "Risk Mitigator": COLORS["sea_deep"],
        },
        text="raw_value",
        labels={"impact_score": "Influence Contribution", "feature": ""},
    )
    fig_drivers.update_traces(textposition="inside", insidetextanchor="middle")
    fig_drivers.update_layout(
        height=250,
        margin=dict(l=10, r=15, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        xaxis=dict(showgrid=True, gridcolor="#EBF3FA", title="Influence Contribution"),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig_drivers, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Actionable Advisories
adv = pred_res["advisories"]
st.markdown(
    f"""
    <div class="fg-card" style="border-left: 4px solid {pred_res['risk_color']}; margin-top: 1rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.6rem;">
            <h4 style="margin: 0; color: {COLORS['text_primary']}; font-size: 1.12rem;">
                Operational Protocol & Action Directives — {adv['alert_status']}
            </h4>
            <span style="font-size: 0.75rem; font-weight: 700; color: {pred_res['risk_color']}; background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; padding: 0.2rem 0.6rem; border-radius: 4px;">
                Standard Operating Procedure
            </span>
        </div>
        <div style="background-color: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 0.85rem 1rem; margin-bottom: 1rem; font-size: 0.88rem; font-weight: 600; color: {COLORS['text_primary']};">
            {adv['evacuation_directive']}
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem;">
            <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 6px; padding: 0.75rem 0.9rem;">
                <div style="font-size: 0.78rem; font-weight: 700; color: {COLORS['sea_deep']}; text-transform: uppercase; margin-bottom: 0.4rem; display: flex; align-items: center; gap: 0.35rem;">
                    <span>🔧</span> Infrastructure & Hydraulic Actions
                </div>
                <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.83rem; color: {COLORS['text_secondary']}; line-height: 1.6;">
                    {''.join(f'<li>{action}</li>' for action in adv['infrastructure_actions'])}
                </ul>
            </div>
            <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 6px; padding: 0.75rem 0.9rem;">
                <div style="font-size: 0.78rem; font-weight: 700; color: {COLORS['risk_critical']}; text-transform: uppercase; margin-bottom: 0.4rem; display: flex; align-items: center; gap: 0.35rem;">
                    <span>🚑</span> Field Rescue & Emergency Mobilization
                </div>
                <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.83rem; color: {COLORS['text_secondary']}; line-height: 1.6;">
                    {''.join(f'<li>{directive}</li>' for directive in adv['field_directives'])}
                </ul>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Submitted Inputs Summary & Downloads
with st.expander("Inspected Telemetry Inputs & Export Report", expanded=False):
    inputs_table = pd.DataFrame([user_inputs]).T.reset_index()
    inputs_table.columns = ["Feature Parameter", "Input Value"]
    st.dataframe(inputs_table, use_container_width=True, hide_index=True)

    d_col1, d_col2 = st.columns(2)
    with d_col1:
        report_json = json.dumps({
            "scenario": preset_choice,
            "input_features": user_inputs,
            "prediction": {
                "probability": pred_res["flood_probability"],
                "risk_tier": pred_res["risk_tier"],
                "predicted_class": pred_res["predicted_class"],
            },
            "advisories": adv,
        }, indent=2)
        st.download_button(
            "Download Incident Assessment (JSON)",
            data=report_json,
            file_name="floodguard_incident_assessment.json",
            mime="application/json",
        )
    with d_col2:
        export_row = {**user_inputs, "Predicted_Probability": pred_res["flood_probability"], "Risk_Tier": pred_res["risk_tier"]}
        csv_rep = pd.DataFrame([export_row]).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Prediction Report (CSV)",
            data=csv_rep,
            file_name="floodguard_prediction_report.csv",
            mime="text/csv",
        )
