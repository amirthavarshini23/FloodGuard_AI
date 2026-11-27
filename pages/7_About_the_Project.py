"""
FloodGuard AI - About the Project & System Documentation
Module 7: Mission, System Architecture, Production Stack, and Disaster SOP Alignment
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

from src.config import (
    BRAND_NAME,
    TAGLINE,
    COLORS,
)
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — About the Project",
        page_icon="ℹ️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="About")

# Sea Side Hero Header
render_hero_header(
    title="About FloodGuard AI Intelligence Console",
    subtitle="Mission, system architecture, methodology, and disaster management guidelines.",
    badge_text="System Architecture v2.4",
    model_status="Production Environmental Intelligence",
)

st.markdown(
    f"""
    <div class="fg-card" style="border-left: 4px solid {COLORS['sea_deep']};">
        <h3 style="margin: 0 0 0.4rem 0; font-size: 1.35rem; color: {COLORS['text_primary']};">{BRAND_NAME}</h3>
        <div style="font-size: 0.95rem; font-weight: 600; color: {COLORS['sea_deep']}; margin-bottom: 0.9rem;">
            "{TAGLINE}"
        </div>
        <p style="font-size: 0.9rem; line-height: 1.6; color: {COLORS['text_secondary']};">
            FloodGuard AI is a disaster intelligence decision-support platform engineered for emergency management
            agencies, district magistrates, and public safety personnel. It pairs predictive machine learning with
            graph-theoretic evacuation optimization to transition disaster response from reactive relief to proactive mitigation.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div style="font-size: 0.82rem; font-weight: 700; color: {COLORS['text_secondary']}; text-transform: uppercase; margin: 1.25rem 0 0.6rem 0; letter-spacing: 0.05em;">
        System Architecture & End-to-End Pipeline
    </div>
    """,
    unsafe_allow_html=True,
)

t1, t2, t3 = st.columns(3)
with t1:
    st.markdown(
        f"""
        <div class="fg-card" style="height: 100%; border-top: 3.5px solid {COLORS['sea_deep']};">
            <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.4rem;">
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['sea_deep']}; border: 1px solid {COLORS['border']}; font-size: 0.72rem; font-weight: 800; padding: 0.15rem 0.5rem; border-radius: 4px;">TIER 1</span>
                <div style="font-weight: 800; font-size: 1rem; color: {COLORS['text_primary']};">Data Ingestion</div>
            </div>
            <div style="font-size: 0.82rem; color: {COLORS['text_muted']}; margin-bottom: 0.6rem;">Spatial telemetry & environmental inputs</div>
            <ul style="padding-left: 1.1rem; font-size: 0.81rem; color: {COLORS['text_secondary']}; line-height: 1.6; margin: 0;">
                <li><b>Strict Read-Only Access:</b> Ingestion of 10,000 verified India observation stations.</li>
                <li><b>Schema Validation:</b> Zero nulls, type consistency checks, and outlier detection.</li>
                <li><b>Feature Imputation:</b> Median numeric imputation + One-Hot encoding pipeline.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with t2:
    st.markdown(
        f"""
        <div class="fg-card" style="height: 100%; border-top: 3.5px solid {COLORS['sea_wave']};">
            <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.4rem;">
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['sea_wave']}; border: 1px solid {COLORS['border']}; font-size: 0.72rem; font-weight: 800; padding: 0.15rem 0.5rem; border-radius: 4px;">TIER 2</span>
                <div style="font-weight: 800; font-size: 1rem; color: {COLORS['text_primary']};">AI & Graph Solvers</div>
            </div>
            <div style="font-size: 0.82rem; color: {COLORS['text_muted']}; margin-bottom: 0.6rem;">Machine learning & multi-criteria routing</div>
            <ul style="padding-left: 1.1rem; font-size: 0.81rem; color: {COLORS['text_secondary']}; line-height: 1.6; margin: 0;">
                <li><b>Ensemble Modeling:</b> 200-Tree Random Forest with probability calibration.</li>
                <li><b>Feature Attribution:</b> Gini contribution scoring & sensitivity analysis.</li>
                <li><b>Graph Optimization:</b> NetworkX Dijkstra & A* routing with λ hazard penalties.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with t3:
    st.markdown(
        f"""
        <div class="fg-card" style="height: 100%; border-top: 3.5px solid {COLORS['sea_aqua']};">
            <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.4rem;">
                <span style="background: {COLORS['accent_light']}; color: #0E7490; border: 1px solid {COLORS['sea_aqua']}; font-size: 0.72rem; font-weight: 800; padding: 0.15rem 0.5rem; border-radius: 4px;">TIER 3</span>
                <div style="font-weight: 800; font-size: 1rem; color: {COLORS['text_primary']};">Command Console</div>
            </div>
            <div style="font-size: 0.82rem; color: {COLORS['text_muted']}; margin-bottom: 0.6rem;">Operational cartography & incident dispatch</div>
            <ul style="padding-left: 1.1rem; font-size: 0.81rem; color: {COLORS['text_secondary']}; line-height: 1.6; margin: 0;">
                <li><b>Interactive Cartography:</b> Folium Leaflet mapping on CartoDB Positron.</li>
                <li><b>Incident Dispatch:</b> Turn-by-turn waypoint route checklist and bridge alerts.</li>
                <li><b>Export Suite:</b> Machine-readable CSV and JSON disaster audit reporting.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Technology Stack Cloud & Guidelines
ab1, ab2 = st.columns(2)
with ab1:
    st.markdown(
        f"""
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">Production Technology Stack</div>
            <div class="fg-card-subtitle" style="margin-bottom: 0.8rem;">Modern Python scientific and environmental intelligence ecosystem.</div>
            <div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.5rem;">
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">🐍 Python 3.13</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">⚡ Streamlit 1.51</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">🌲 Scikit-Learn</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">🕸️ NetworkX 3.5</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">🗺️ Folium & Leaflet</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">📈 Plotly Express</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">🐼 Pandas & NumPy</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.76rem; padding: 0.3rem 0.65rem; border-radius: 6px; border: 1px solid {COLORS['border']};">💾 Joblib Pipeline Caching</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with ab2:
    st.markdown(
        f"""
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">National Disaster Guidelines & SOP Alignment</div>
            <div class="fg-card-subtitle" style="margin-bottom: 0.8rem;">Standardized protocol interoperability with Indian crisis authorities.</div>
            <div style="font-size: 0.83rem; color: {COLORS['text_secondary']}; line-height: 1.6;">
                <b>NDRF & SDMA Standard Operating Procedures:</b> Early warning thresholds align with the 4-tier alert hierarchy (Green/Yellow/Orange/Red) defined by the Central Water Commission (CWC).<br><br>
                <b>Scientific Benchmark Disclosure:</b> Operating on the 10,000-station India benchmark dataset. For live field response, decision outputs must always be cross-checked with certified hydrological bulletins.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
