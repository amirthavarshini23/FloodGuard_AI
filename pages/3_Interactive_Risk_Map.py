"""
FloodGuard AI - Interactive Geospatial Risk Map & Cartography
Module 3: Geospatial Risk Mapping, Station Telemetry, and Deep-Dive Inspection
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
import numpy as np
from streamlit_folium import st_folium

from src.config import (
    COLORS,
    FEATURE_COLUMNS,
    COL_TARGET,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_WATER_LEVEL,
    COL_DISCHARGE,
    COL_ELEVATION,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    COL_POP_DENSITY,
    LAND_COVER_OPTIONS,
    SOIL_TYPE_OPTIONS,
)
from src.app_state import get_cached_dataset, get_cached_model
from src.predictor import get_risk_category
from src.map_engine import (
    check_geographic_readiness,
    render_location_readiness_panel,
    build_interactive_folium_map,
)
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
    render_empty_state,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — Interactive Risk Map",
        page_icon="🗺️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="Risk Map")

# Load Data and Models
try:
    raw_data, df, val_report, data_stats = get_cached_dataset()
    ml_pipeline, model_meta = get_cached_model()
except Exception as e:
    st.error(f"Critical error loading geospatial resources: {e}")
    st.stop()

feature_columns = model_meta.get("feature_columns", FEATURE_COLUMNS)

# Sea Side Hero Header
render_hero_header(
    title="Geospatial Risk Mapping & Station Telemetry",
    subtitle="Interactive spatial cartography of verified observation stations across Indian river basins.",
    badge_text="CartoDB Spatial Engine",
    model_status="10,000 Verified Stations | Folium Visualizer",
)

# Geographic Readiness Verification
geo_readiness = check_geographic_readiness(df)

if not geo_readiness["has_coordinates"]:
    render_location_readiness_panel(df, geo_readiness)
else:
    # Data Integrity & Provenance Protocol Notice
    st.markdown(
        f"""
        <div style="background-color: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-left: 4px solid {COLORS['sea_deep']}; border-radius: 8px; padding: 0.75rem 1.1rem; margin-bottom: 0.85rem; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
            <div style="font-size: 0.81rem; color: {COLORS['text_secondary']}; line-height: 1.45;">
                <b style="color: {COLORS['text_primary']};">Observed Historical Truth vs. Model Probability:</b> Markers distinguish recorded historical ground truth (<code>Flood Occurred</code>) from probabilistic model inferences ($P(\text{{Flood}}=1)$). Telemetry represents surveyed spatial stations.
            </div>
            <span style="font-size: 0.72rem; font-weight: 700; color: {COLORS['sea_deep']}; background: #FFFFFF; border: 1px solid {COLORS['border']}; padding: 0.2rem 0.55rem; border-radius: 4px;">
                10,000 Verified Stations
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Map View Configuration & Display Controls
    st.markdown(
        """
        <div class="fg-card" style="padding: 0.85rem 1.15rem; margin-bottom: 0.75rem;">
        """,
        unsafe_allow_html=True,
    )

    mc1, mc2, mc3 = st.columns([1.4, 1.2, 1.0])
    with mc1:
        color_mode_label = st.selectbox(
            "Marker Coloration Basis:",
            [
                "Observed Historical Flood Ground Truth (Dataset)",
                "Model Predicted Risk Tier (Calibrated Machine Learning)",
            ],
            index=0,
            key="map_color_mode",
        )
        color_mode = "observed" if "Observed" in color_mode_label else "predicted"

    with mc2:
        marker_clustering = st.selectbox(
            "Marker Display Mode:",
            [
                "Clustered Markers (Optimized Performance)",
                "Individual Station Circle Markers",
            ],
            index=0,
            key="map_cluster_mode",
        )
        use_clusters = ("Clustered" in marker_clustering)

    with mc3:
        sample_cap = st.slider(
            "Display Density Cap:",
            min_value=200,
            max_value=1500,
            value=800,
            step=100,
            key="map_sample_cap",
            help="Limits active DOM elements for smooth browser rendering.",
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # Multi-Criteria Filter Expander
    with st.expander("🔍 Filter Geospatial Stations & Regional Bounds (Click to Expand)", expanded=False):
        col_reset, _ = st.columns([1, 4])
        with col_reset:
            if st.button("Reset All Filters", key="reset_map_filters"):
                st.session_state["map_region"] = "All Regions"
                st.session_state["map_status"] = "All Records"
                st.session_state["map_land"] = "All Land Covers"
                st.session_state["map_soil"] = "All Soil Types"
                st.session_state["map_rain_range"] = (0.0, 300.0)
                st.session_state["map_elev_range"] = (0.0, 8850.0)
                st.session_state["map_discharge_range"] = (50.0, 5000.0)

        mf1, mf2, mf3, mf4 = st.columns(4)
        with mf1:
            map_region = st.selectbox(
                "Macro-Region:",
                ["All Regions"] + sorted(list(df["Region"].unique())),
                index=0,
                key="map_region",
            )
        with mf2:
            map_status = st.selectbox(
                "Observed Flood Status:",
                ["All Records", "Observed Floods Only (1)", "Observed Safe Only (0)"],
                index=0,
                key="map_status",
            )
        with mf3:
            map_land = st.selectbox(
                "Surface Land Cover:",
                ["All Land Covers"] + LAND_COVER_OPTIONS,
                index=0,
                key="map_land",
            )
        with mf4:
            map_soil = st.selectbox(
                "Soil Type:",
                ["All Soil Types"] + SOIL_TYPE_OPTIONS,
                index=0,
                key="map_soil",
            )

        sf1, sf2, sf3 = st.columns(3)
        with sf1:
            rain_min, rain_max = st.slider(
                "24h Rainfall Range (mm):",
                min_value=0.0,
                max_value=300.0,
                value=(0.0, 300.0),
                step=10.0,
                key="map_rain_range",
            )
        with sf2:
            elev_min, elev_max = st.slider(
                "Terrain Elevation Range (m):",
                min_value=0.0,
                max_value=8850.0,
                value=(0.0, 8850.0),
                step=100.0,
                key="map_elev_range",
            )
        with sf3:
            disc_min, disc_max = st.slider(
                "River Discharge Range (m³/s):",
                min_value=50.0,
                max_value=5000.0,
                value=(50.0, 5000.0),
                step=100.0,
                key="map_discharge_range",
            )

    # Apply Filters
    filt_df = df.copy()
    if map_region != "All Regions":
        filt_df = filt_df[filt_df["Region"] == map_region]
    if map_status == "Observed Floods Only (1)":
        filt_df = filt_df[filt_df[COL_TARGET] == 1]
    elif map_status == "Observed Safe Only (0)":
        filt_df = filt_df[filt_df[COL_TARGET] == 0]
    if map_land != "All Land Covers":
        filt_df = filt_df[filt_df[COL_LAND_COVER] == map_land]
    if map_soil != "All Soil Types":
        filt_df = filt_df[filt_df[COL_SOIL_TYPE] == map_soil]

    filt_df = filt_df[
        (filt_df[COL_RAINFALL] >= rain_min) & (filt_df[COL_RAINFALL] <= rain_max)
        & (filt_df[COL_ELEVATION] >= elev_min) & (filt_df[COL_ELEVATION] <= elev_max)
        & (filt_df[COL_DISCHARGE] >= disc_min) & (filt_df[COL_DISCHARGE] <= disc_max)
    ]

    if len(filt_df) == 0:
        render_empty_state(
            title="No Observation Stations Match Current Filter Criteria",
            description="Adjust or reset the numerical sliders and categorical filters to display stations.",
        )
    else:
        # Subsample for smooth rendering
        n_sample = min(sample_cap, len(filt_df))
        plot_sample = (
            filt_df.sample(n_sample, random_state=42).copy()
            if len(filt_df) > n_sample
            else filt_df.copy()
        )

        # Batch prediction on sample to provide calibrated probabilities
        batch_inputs = plot_sample[feature_columns]
        batch_probs = ml_pipeline.predict_proba(batch_inputs)[:, 1]
        plot_sample["Predicted_Probability"] = batch_probs
        plot_sample["Risk_Tier"] = [get_risk_category(p)["tier"] for p in batch_probs]
        plot_sample["Risk_Color"] = [get_risk_category(p)["color"] for p in batch_probs]

        # Compact Statistics Panel
        obs_rate = (filt_df[COL_TARGET].sum() / len(filt_df)) * 100.0
        high_pred_rate = (sum(1 for p in batch_probs if p >= 0.65) / len(batch_probs)) * 100.0

        mk1, mk2, mk3, mk4, mk5 = st.columns(5)
        with mk1:
            st.metric(
                "Matching Stations",
                f"{len(filt_df):,}",
                f"{(len(filt_df)/len(df))*100:.1f}% of national callset",
                delta_color="off",
            )
        with mk2:
            st.metric(
                "Observed Inundations",
                f"{obs_rate:.1f}%",
                f"{int(filt_df[COL_TARGET].sum()):,} stations",
                delta_color="off",
            )
        with mk3:
            st.metric(
                "Model High-Risk Share",
                f"{high_pred_rate:.1f}%",
                f"P(Flood) ≥ 65% in sample",
                delta_color="off",
            )
        with mk4:
            st.metric(
                "Average Rainfall",
                f"{filt_df[COL_RAINFALL].mean():.1f} mm",
                f"Peak: {filt_df[COL_RAINFALL].max():.1f} mm",
                delta_color="off",
            )
        with mk5:
            st.metric(
                "Mean River Discharge",
                f"{filt_df[COL_DISCHARGE].mean():.0f} m³/s",
                f"Peak: {filt_df[COL_DISCHARGE].max():.0f} m³/s",
                delta_color="off",
            )

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

        # Map Legend Component
        if color_mode == "observed":
            legend_items = [
                {"label": "Observed Inundation (1)", "color": "#DC2626"},
                {"label": "Observed No Flood (0)", "color": COLORS["sea_deep"]},
            ]
        else:
            legend_items = [
                {"label": "Low Risk (< 35%)", "color": COLORS["risk_low"]},
                {"label": "Moderate Risk (35%–65%)", "color": COLORS["risk_moderate"]},
                {"label": "High Risk (65%–85%)", "color": COLORS["risk_high"]},
                {"label": "Critical Risk (≥ 85%)", "color": COLORS["risk_critical"]},
            ]

        legend_pills = "".join(
            f'<div style="display: flex; align-items: center; gap: 0.4rem; font-size: 0.78rem; color: #334E68; font-weight: 500;"><span style="width: 10px; height: 10px; border-radius: 50%; background-color: {item["color"]}; display: inline-block;"></span><span>{item["label"]}</span></div>'
            for item in legend_items
        )
        st.markdown(
            f"""
            <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 0.55rem 0.95rem; margin-bottom: 0.75rem; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.75rem;">
                <div style="font-size: 0.78rem; font-weight: 700; color: #334E68; text-transform: uppercase;">Active Color Legend:</div>
                <div style="display: flex; align-items: center; gap: 1.2rem; flex-wrap: wrap;">{legend_pills}</div>
                <div style="font-size: 0.74rem; color: #627D98;">Rendering {len(plot_sample):,} stations on CartoDB Positron</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Station Attribute Inspector Dropdown
        sample_options = list(plot_sample.index)
        station_selector_labels = {
            idx: f"Station #{idx} — ({plot_sample.loc[idx, COL_LATITUDE]:.2f}°N, {plot_sample.loc[idx, COL_LONGITUDE]:.2f}°E) | {plot_sample.loc[idx, 'Region']} | Rain: {plot_sample.loc[idx, COL_RAINFALL]:.0f}mm"
            for idx in sample_options
        }

        inspect_col1, inspect_col2 = st.columns([2.5, 1])
        with inspect_col1:
            selected_stn_id = st.selectbox(
                "🎯 Deep-Dive Station Inspector (Select to Highlight on Map):",
                sample_options,
                format_func=lambda idx: station_selector_labels.get(idx, f"Station #{idx}"),
                index=0,
                key="map_station_inspector_select",
            )
        with inspect_col2:
            st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
            st.caption("Selected station is highlighted on map with an amber pulsing ring.")

        # Build and Render Folium Map as Visual Centerpiece
        f_map = build_interactive_folium_map(
            stations_df=plot_sample,
            color_mode=color_mode,
            cluster_markers=use_clusters,
            selected_index=selected_stn_id,
        )
        st_folium(f_map, width=None, height=620, use_container_width=True)

        # Station Attribute Inspector Card
        if selected_stn_id is not None and selected_stn_id in plot_sample.index:
            stn = plot_sample.loc[selected_stn_id]
            st_obs = "INUNDATION OCCURRED (1)" if stn[COL_TARGET] == 1 else "NO FLOOD (0)"
            st_obs_color = "#DC2626" if stn[COL_TARGET] == 1 else COLORS["sea_deep"]
            st_pred_p = float(stn.get("Predicted_Probability", 0.5))
            st_pred_tier = str(stn.get("Risk_Tier", "Moderate"))
            st_pred_color = str(stn.get("Risk_Color", COLORS["risk_moderate"]))

            st.markdown(
                f"""
                <div class="fg-card" style="border-top: 3px solid {st_pred_color}; margin-top: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.8rem; margin-bottom: 0.8rem;">
                        <div>
                            <span style="font-size: 0.72rem; font-weight: 700; color: #627D98; text-transform: uppercase;">
                                Deep-Dive Telemetry Dossier
                            </span>
                            <h3 style="margin: 0.2rem 0; font-size: 1.25rem; color: #102A43;">
                                Station #{selected_stn_id} &bull; {stn.get('Region', 'India Grid')}
                            </h3>
                            <div style="font-size: 0.82rem; color: #627D98;">
                                Coordinates: <b>{stn[COL_LATITUDE]:.4f}°N, {stn[COL_LONGITUDE]:.4f}°E</b> &bull; Terrain: <b>{stn[COL_LAND_COVER]}</b> on <b>{stn[COL_SOIL_TYPE]} soil</b>
                            </div>
                        </div>
                        <div style="display: flex; gap: 0.5rem; align-items: center;">
                            <div style="background: {'#FEF2F2' if stn[COL_TARGET]==1 else '#EBF3FA'}; border: 1px solid {'#FCA5A5' if stn[COL_TARGET]==1 else '#B8D5ED'}; border-radius: 6px; padding: 0.35rem 0.65rem; font-size: 0.76rem; font-weight: 700; color: {st_obs_color};">
                                Observed Truth: {st_obs}
                            </div>
                            <div style="background: #F4F8FB; border: 1px solid #D5E4F0; border-radius: 6px; padding: 0.35rem 0.65rem; font-size: 0.76rem; font-weight: 700; color: {st_pred_color};">
                                Model Risk: {st_pred_tier} ({st_pred_p*100:.1f}%)
                            </div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            d1, d2, d3, d4, d5 = st.columns(5)
            with d1:
                st.metric("Rainfall Depth", f"{stn[COL_RAINFALL]:.1f} mm")
            with d2:
                st.metric("River Stage Level", f"{stn[COL_WATER_LEVEL]:.1f} m")
            with d3:
                st.metric("River Discharge", f"{stn[COL_DISCHARGE]:.0f} m³/s")
            with d4:
                st.metric("Elevation", f"{stn[COL_ELEVATION]:.0f} m")
            with d5:
                st.metric("Population Density", f"{stn[COL_POP_DENSITY]:.0f} /km²")

        # Download Filtered Records
        st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
        filt_csv = filt_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            f"📥 Download Filtered Geographic Records ({len(filt_df):,} stations as CSV)",
            data=filt_csv,
            file_name="floodguard_filtered_stations.csv",
            mime="text/csv",
        )
