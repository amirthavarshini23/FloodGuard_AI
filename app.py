"""
FloodGuard AI — Environmental Intelligence Dashboard
Master Multi-Page Application Router
Designed for disaster response teams, emergency agencies, and municipal planners.
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
from src.ui_components import render_sidebar_brand, render_sidebar_status

# -----------------------------------------------------------------------------
# Streamlit Application Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="FloodGuard AI — Environmental Intelligence Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Multi-Page Navigation Architecture (True Multi-Page System)
# -----------------------------------------------------------------------------
pages = [
    st.Page("pages/1_Executive_Overview.py", title="Executive Overview", icon="📊", default=True),
    st.Page("pages/2_Flood_Risk_Prediction.py", title="Flood Risk Prediction", icon="⚡"),
    st.Page("pages/3_Interactive_Risk_Map.py", title="Interactive Risk Map", icon="🗺️"),
    st.Page("pages/4_Evacuation_Route_Planner.py", title="Evacuation Route Planner", icon="🧭"),
    st.Page("pages/5_Data_Explorer.py", title="Data Explorer", icon="🔍"),
    st.Page("pages/6_Model_Performance.py", title="Model Performance", icon="📈"),
    st.Page("pages/7_About_the_Project.py", title="About FloodGuard", icon="ℹ️"),
]

with st.sidebar:
    render_sidebar_brand()

pg = st.navigation(pages, position="sidebar", expanded=True)

with st.sidebar:
    render_sidebar_status()

pg.run()
