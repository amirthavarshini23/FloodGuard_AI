"""
FloodGuard AI - Geospatial Mapping & Telemetry Engine
Handles geographic data readiness verification, Folium map rendering,
marker clustering, risk coloration modes, and station telemetry inspection.
"""

import math
import folium
from folium import plugins
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from typing import Dict, Any, Tuple, Optional, List

from src.config import (
    COLORS,
    RISK_THRESHOLDS,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_TARGET,
    COL_RAINFALL,
    COL_WATER_LEVEL,
    COL_DISCHARGE,
    COL_ELEVATION,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
)


def check_geographic_readiness(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Inspects whether the dataset contains valid, usable geographic coordinates.
    Never invents or manufactures coordinates if missing or invalid.
    """
    errors = []
    lat_col = None
    lon_col = None

    # Search for latitude and longitude columns
    for col in df.columns:
        c_lower = col.lower().strip()
        if c_lower in ["latitude", "lat"] and lat_col is None:
            lat_col = col
        elif c_lower in ["longitude", "lon", "lng", "long"] and lon_col is None:
            lon_col = col

    # Fallback search if exact names not matched
    if lat_col is None:
        for col in df.columns:
            if "lat" in col.lower() and "density" not in col.lower():
                lat_col = col
                break

    if lon_col is None:
        for col in df.columns:
            if "lon" in col.lower() or "lng" in col.lower():
                lon_col = col
                break

    if lat_col is None or lon_col is None:
        return {
            "has_coordinates": False,
            "lat_col": None,
            "lon_col": None,
            "reason": "Missing coordinate columns: 'Latitude' and/or 'Longitude' not found in dataset.",
            "errors": ["Latitude column not detected" if lat_col is None else "Longitude column not detected"],
        }

    # Verify numeric types
    if not pd.api.types.is_numeric_dtype(df[lat_col]) or not pd.api.types.is_numeric_dtype(df[lon_col]):
        return {
            "has_coordinates": False,
            "lat_col": lat_col,
            "lon_col": lon_col,
            "reason": "Coordinate columns contain non-numeric data types.",
            "errors": ["Latitude or Longitude data types are non-numeric"],
        }

    # Verify null counts
    lat_nulls = int(df[lat_col].isnull().sum())
    lon_nulls = int(df[lon_col].isnull().sum())

    valid_mask = df[lat_col].notnull() & df[lon_col].notnull()
    valid_count = int(valid_mask.sum())

    if valid_count == 0:
        return {
            "has_coordinates": False,
            "lat_col": lat_col,
            "lon_col": lon_col,
            "reason": "Coordinate columns contain only null/missing values.",
            "errors": ["Zero non-null coordinate pairs found in dataset"],
        }

    # Verify standard geographic bounds (-90 to 90 for lat, -180 to 180 for lon)
    lats = df.loc[valid_mask, lat_col]
    lons = df.loc[valid_mask, lon_col]

    lat_min, lat_max = float(lats.min()), float(lats.max())
    lon_min, lon_max = float(lons.min()), float(lons.max())

    if lat_min < -90.0 or lat_max > 90.0:
        errors.append(f"Latitude values [{lat_min:.2f}, {lat_max:.2f}] exceed valid global range [-90.0, 90.0].")
    if lon_min < -180.0 or lon_max > 180.0:
        errors.append(f"Longitude values [{lon_min:.2f}, {lon_max:.2f}] exceed valid global range [-180.0, 180.0].")

    has_coords = len(errors) == 0

    return {
        "has_coordinates": has_coords,
        "lat_col": lat_col,
        "lon_col": lon_col,
        "valid_count": valid_count,
        "null_count": lat_nulls + lon_nulls,
        "lat_bounds": (lat_min, lat_max),
        "lon_bounds": (lon_min, lon_max),
        "errors": errors,
        "reason": "Valid WGS84 coordinates verified." if has_coords else "Invalid coordinate ranges detected.",
    }


def render_location_readiness_panel(df: pd.DataFrame, readiness_info: Dict[str, Any]):
    """
    Renders a location-data readiness panel and feature-based risk exploration
    alternative when dataset lacks valid coordinates.
    """
    st.markdown(
        f"""
        <div class="fg-card" style="border-left: 4px solid #F59E0B;">
            <div style="font-weight: 800; font-size: 1.15rem; color: #92400E; margin-bottom: 0.4rem;">
                Geographic Readiness Notice: Spatial Coordinates Unavailable
            </div>
            <div style="font-size: 0.88rem; color: #475569; line-height: 1.55;">
                <b>Audit Summary:</b> {readiness_info.get('reason', 'Coordinates could not be validated.')}<br>
                In strict adherence to environmental intelligence standards, <b>FloodGuard AI does not manufacture synthetic coordinates</b>
                or fabricate geographic maps when genuine spatial telemetry is absent.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    r1, r2 = st.columns([1, 1.2])

    with r1:
        st.markdown(
            """
            <div class="fg-card">
                <div class="fg-card-title">Location-Data Readiness Requirements</div>
                <div class="fg-card-subtitle">
                    Prerequisites for future integration of geographic spatial layers.
                </div>
                <ul style="font-size: 0.84rem; color: #334155; line-height: 1.7; padding-left: 1.2rem;">
                    <li><b>Latitude Field:</b> Decimal degrees (WGS84 datum, valid range: -90.0° to +90.0°).</li>
                    <li><b>Longitude Field:</b> Decimal degrees (WGS84 datum, valid range: -180.0° to +180.0°).</li>
                    <li><b>Spatial Resolution:</b> Coordinate precision to at least 4 decimal places (~11 meters).</li>
                    <li><b>Station Metadata:</b> Unique Station Identifier or District/Basin naming.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with r2:
        st.markdown(
            """
            <div class="fg-card">
                <div class="fg-card-title">Feature-Based Risk Exploration Alternative</div>
                <div class="fg-card-subtitle">
                    Inspect multidimensional environmental risk patterns without geographic coordinates.
                </div>
            """,
            unsafe_allow_html=True,
        )

        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols) >= 2:
            x_feat = st.selectbox("X-Axis Parameter:", num_cols, index=min(2, len(num_cols)-1))
            y_feat = st.selectbox("Y-Axis Parameter:", num_cols, index=min(4, len(num_cols)-1))

            target_col = COL_TARGET if COL_TARGET in df.columns else None
            alt_fig = px.scatter(
                df.head(1000),
                x=x_feat,
                y=y_feat,
                color=target_col,
                color_discrete_map={1: COLORS["risk_critical"], 0: COLORS["accent_primary"]},
                title=f"Bivariate Risk Exploration: {x_feat} vs {y_feat}",
            )
            alt_fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", height=280)
            st.plotly_chart(alt_fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)


def build_interactive_folium_map(
    stations_df: pd.DataFrame,
    color_mode: str = "observed",
    cluster_markers: bool = True,
    selected_index: Optional[int] = None,
) -> folium.Map:
    """
    Builds a responsive, interactive Folium map on CartoDB Positron basemap
    with cluster layers, risk coloring, popups, and selection highlights.
    """
    if len(stations_df) == 0:
        return folium.Map(location=[22.5, 82.5], zoom_start=5, tiles="CartoDB positron")

    center_lat = float(stations_df[COL_LATITUDE].mean())
    center_lon = float(stations_df[COL_LONGITUDE].mean())

    f_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=7,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # Marker container: cluster or direct feature group
    if cluster_markers:
        marker_layer = plugins.MarkerCluster(
            name="Observation Stations",
            overlay=True,
            control=True,
            icon_create_function=None,
        ).add_to(f_map)
    else:
        marker_layer = folium.FeatureGroup(name="Observation Stations").add_to(f_map)

    # Render Station Markers
    for idx, row in stations_df.iterrows():
        lat = float(row[COL_LATITUDE])
        lon = float(row[COL_LONGITUDE])
        is_selected = (selected_index is not None and idx == selected_index)

        # Ground Truth Label
        has_ground_truth = (COL_TARGET in row)
        ground_truth_val = int(row[COL_TARGET]) if has_ground_truth else None
        ground_truth_text = "INUNDATED (1)" if ground_truth_val == 1 else "NO FLOOD (0)"

        # Model Predicted Estimate (if available)
        pred_prob = float(row.get("Predicted_Probability", 0.50))
        pred_tier = str(row.get("Risk_Tier", "Moderate"))
        pred_tier_color = str(row.get("Risk_Color", COLORS["risk_moderate"]))

        # Determine Marker Color based on mode
        if color_mode == "observed":
            if ground_truth_val == 1:
                marker_color = "#DC2626"  # Red for Inundated
            else:
                marker_color = COLORS["sea_deep"]  # Deep Sea Blue (#26648E) for No Flood
            display_status = f"Observed: {ground_truth_text}"
        else:
            # Color by model predicted risk tier
            marker_color = pred_tier_color
            display_status = f"Predicted: {pred_tier} ({pred_prob*100:.1f}%)"

        radius = 7 if is_selected else 4.5
        fill_opacity = 0.95 if is_selected else 0.75
        border_color = "#F59E0B" if is_selected else marker_color
        border_width = 3 if is_selected else 1

        # Structured HTML Popup
        popup_html = f"""
        <div style="font-family: 'Inter', -apple-system, sans-serif; font-size: 11px; width: 230px; line-height: 1.45; color: #0F172A;">
            <div style="border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; margin-bottom: 6px;">
                <b style="font-size: 12px; color: {marker_color};">Station #{idx}</b>
                <span style="float: right; color: #64748B; font-size: 10px;">{row.get('Region', 'India Grid')}</span>
            </div>
            <div style="margin-bottom: 4px;">
                <b>Coordinates:</b> {lat:.3f}°N, {lon:.3f}°E<br>
                <b>Observed Flood Truth:</b> <span style="font-weight: 700; color: {'#DC2626' if ground_truth_val==1 else '#26648E'};">{ground_truth_text}</span><br>
                <b>Model Probability:</b> <b>{pred_prob*100:.1f}%</b> ({pred_tier})
            </div>
            <div style="background: #F4F8FB; border: 1px solid #D5E4F0; border-radius: 4px; padding: 4px 6px; margin-top: 4px;">
                <b>Rainfall:</b> {row.get(COL_RAINFALL, 0):.1f} mm &bull; <b>Stage:</b> {row.get(COL_WATER_LEVEL, 0):.1f} m<br>
                <b>Discharge:</b> {row.get(COL_DISCHARGE, 0):.0f} m³/s &bull; <b>Elevation:</b> {row.get(COL_ELEVATION, 0):.0f} m<br>
                <b>Terrain:</b> {row.get(COL_LAND_COVER, 'N/A')} on {row.get(COL_SOIL_TYPE, 'N/A')}<br>
                <b>Infrastructure:</b> {'Engineered' if row.get(COL_INFRASTRUCTURE)==1 else 'Deficient'}
            </div>
        </div>
        """

        folium.CircleMarker(
            location=[lat, lon],
            radius=radius,
            color=border_color,
            weight=border_width,
            fill=True,
            fill_color=marker_color,
            fill_opacity=fill_opacity,
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"Station #{idx} | {display_status}",
        ).add_to(marker_layer)

        # Highlight ring around selected station
        if is_selected:
            folium.CircleMarker(
                location=[lat, lon],
                radius=14,
                color="#F59E0B",
                weight=2,
                fill=False,
                dash_array="4, 4",
                tooltip=f"🎯 Active Inspection: Station #{idx}",
            ).add_to(f_map)

    # Optional Layer Control
    folium.LayerControl(position="topright", collapsed=True).add_to(f_map)

    return f_map
