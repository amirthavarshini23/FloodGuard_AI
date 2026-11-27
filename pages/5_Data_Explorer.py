"""
FloodGuard AI - Dataset Telemetry & Attribute Explorer
Module 5: Callset Inspection, Statistical Distributions, and Correlation Matrix
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
import plotly.express as px

from src.config import (
    COLORS,
    COL_TARGET,
    COL_RAINFALL,
    COL_WATER_LEVEL,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    NUMERICAL_FEATURES,
    LAND_COVER_OPTIONS,
)
from src.app_state import get_cached_dataset
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — Data Explorer",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="Data Explorer")

# Load Cached Dataset
try:
    raw_data, df, val_report, data_stats = get_cached_dataset()
except Exception as e:
    st.error(f"Critical error loading dataset telemetry: {e}")
    st.stop()

# Sea Side Hero Header
render_hero_header(
    title="Dataset Telemetry & Attribute Explorer",
    subtitle="Comprehensive verification, statistical summaries, and bivariate exploratory data analysis.",
    badge_text="Audited Callset v2.4",
    model_status="10,000 Verified Records (India)",
)

# Telemetry Metrics Ribbon
e1, e2, e3, e4 = st.columns(4)
with e1:
    st.metric("Total Surveyed Stations", f"{len(df):,}", "Verified National Grid", delta_color="off")
with e2:
    inundated_count = int(df[COL_TARGET].sum())
    st.metric("Ground Truth Flood Events", f"{inundated_count:,}", f"{(inundated_count/len(df))*100:.1f}% Inundated", delta_color="off")
with e3:
    st.metric("Mean 24h Rainfall", f"{df[COL_RAINFALL].mean():.1f} mm", f"Range: 0–{df[COL_RAINFALL].max():.0f} mm", delta_color="off")
with e4:
    st.metric("Mean River Stage Level", f"{df[COL_WATER_LEVEL].mean():.1f} m", f"Peak: {df[COL_WATER_LEVEL].max():.1f} m", delta_color="off")

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

d_tab1, d_tab2, d_tab3 = st.tabs([
    "📋 Record Table & Spatial Filters",
    "📊 Statistical Distributions & Outliers",
    "🔥 Feature Correlation Matrix",
])

with d_tab1:
    st.markdown(
        """
        <div class="fg-card" style="margin-bottom: 0.8rem; padding: 0.85rem 1.15rem;">
            <div class="fg-card-title" style="font-size: 0.92rem; margin-bottom: 0.2rem;">Multi-Criteria Callset Filter</div>
            <div class="fg-card-subtitle" style="margin-bottom: 0.6rem;">Search stations across administrative regions, terrain covers, or soil classifications.</div>
        """,
        unsafe_allow_html=True,
    )
    f_c1, f_c2 = st.columns([1, 4])
    with f_c1:
        if st.button("Reset Filters", key="reset_explorer_filters"):
            st.session_state["exp_search"] = ""
            st.session_state["exp_land"] = "All Land Covers"

    sf1, sf2 = st.columns(2)
    with sf1:
        q_search = st.text_input("Search by Region or Category:", value="", key="exp_search")
    with sf2:
        q_land = st.selectbox("Land Cover Filter:", ["All Land Covers"] + LAND_COVER_OPTIONS, key="exp_land")

    view_df = df.copy()
    if q_search:
        view_df = view_df[
            view_df["Region"].str.contains(q_search, case=False, na=False)
            | view_df[COL_LAND_COVER].str.contains(q_search, case=False, na=False)
            | view_df[COL_SOIL_TYPE].str.contains(q_search, case=False, na=False)
        ]
    if q_land != "All Land Covers":
        view_df = view_df[view_df[COL_LAND_COVER] == q_land]

    st.dataframe(view_df.head(100), use_container_width=True)
    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 0.4rem;">
            <span style="font-size: 0.78rem; color: #627D98;">Displaying top {min(100, len(view_df))} of <b>{len(view_df):,}</b> matching rows</span>
            <span style="font-size: 0.74rem; font-weight: 600; color: {COLORS['sea_deep']}; background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; padding: 0.15rem 0.5rem; border-radius: 4px;">
                Read-Only Telemetry View
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    export_csv = view_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        f"📥 Download Filtered Callset ({len(view_df):,} records as CSV)",
        data=export_csv,
        file_name="floodguard_filtered_callset.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

with d_tab2:
    st.markdown(
        """
        <div class="fg-card" style="margin-bottom: 0.8rem; padding: 0.85rem 1.15rem;">
            <div class="fg-card-title" style="font-size: 0.92rem; margin-bottom: 0.2rem;">Feature Distributions & Outcome Stratification</div>
            <div class="fg-card-subtitle" style="margin-bottom: 0.6rem;">Compare univariate frequency distributions and interquartile ranges between safe and inundated events.</div>
        """,
        unsafe_allow_html=True,
    )
    sel_num = st.selectbox(
        "Select Numerical Feature to Inspect:",
        NUMERICAL_FEATURES,
        index=2,  # Rainfall
    )

    h1, h2 = st.columns(2)
    with h1:
        fig_h = px.histogram(
            df,
            x=sel_num,
            color="Flood_Status",
            barmode="overlay",
            nbins=40,
            color_discrete_map={"Flood Occurred": COLORS["risk_critical"], "No Flood": COLORS["sea_deep"]},
            title=f"Histogram: {sel_num}",
        )
        fig_h.update_layout(
            height=340,
            margin=dict(l=15, r=15, t=35, b=15),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(gridcolor="#EBF3FA"),
            yaxis=dict(gridcolor="#EBF3FA"),
        )
        st.plotly_chart(fig_h, use_container_width=True)

    with h2:
        fig_b = px.box(
            df,
            x="Flood_Status",
            y=sel_num,
            color="Flood_Status",
            color_discrete_map={"Flood Occurred": COLORS["risk_critical"], "No Flood": COLORS["sea_deep"]},
            title=f"Box Plot & Quantiles: {sel_num}",
        )
        fig_b.update_layout(
            height=340,
            margin=dict(l=15, r=15, t=35, b=15),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(gridcolor="#EBF3FA"),
            yaxis=dict(gridcolor="#EBF3FA"),
        )
        st.plotly_chart(fig_b, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with d_tab3:
    st.markdown(
        """
        <div class="fg-card" style="margin-bottom: 0.8rem; padding: 0.85rem 1.15rem;">
            <div class="fg-card-title" style="font-size: 0.92rem; margin-bottom: 0.2rem;">Full Feature Correlation Matrix</div>
            <div class="fg-card-subtitle" style="margin-bottom: 0.6rem;">Pairwise Pearson linear correlation coefficients across all 10 continuous numeric features.</div>
        """,
        unsafe_allow_html=True,
    )
    corr = data_stats["correlation_matrix"]
    fig_c = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=[[0, "#26648E"], [0.5, "#FFFFFF"], [1, "#DC2626"]],
        zmin=-0.08,
        zmax=0.08,
    )
    fig_c.update_layout(
        height=480,
        margin=dict(l=15, r=15, t=15, b=15),
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(fig_c, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
