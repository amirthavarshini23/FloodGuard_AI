"""
FloodGuard AI - UI Components & Custom Styling Module
Provides an enterprise, control-room grade light-theme interface
tailored for disaster management and environmental intelligence agencies.
"""

import streamlit as st
import plotly.graph_objects as go
from typing import Optional, Dict, Any, List

from src.config import COLORS, BRAND_NAME, TAGLINE


def inject_custom_css():
    """
    Injects custom CSS to enforce a distinctive, control-room light-theme intelligence interface.
    """
    custom_css = f"""
    <style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Global App Container (Sea Side Coastal Mist Canvas) */
    .stApp {{
        background-color: {COLORS["bg_main"]} !important;
        color: {COLORS["text_primary"]} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}

    /* Main Container Padding (Constrained to 1240px for editorial command-center proportions) */
    .main .block-container {{
        padding-top: 0.85rem !important;
        padding-bottom: 3.5rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        max-width: 1240px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }}

    /* Typography */
    h1, h2, h3, h4, h5, h6 {{
        color: {COLORS["text_primary"]};
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
    }}

    p, span, label, div {{
        font-family: 'Inter', sans-serif;
    }}

    /* Compact Sidebar Styling (Sea Side Light Ocean Pane) */
    section[data-testid="stSidebar"] {{
        background-color: #FFFFFF !important;
        border-right: 1px solid {COLORS["border"]} !important;
        width: 18.5rem !important;
        box-shadow: 1px 0 8px rgba(38, 100, 142, 0.05);
    }}

    section[data-testid="stSidebar"] .block-container {{
        padding-top: 1.2rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }}

    /* Premium Sidebar Navigation Menu Styling (Sea Side Nav Pills) */
    div[data-testid="stRadio"] > div {{
        gap: 0.35rem;
    }}

    div[data-testid="stRadio"] label {{
        background: transparent;
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 0.55rem 0.85rem !important;
        font-weight: 500;
        font-size: 0.86rem;
        color: {COLORS["text_secondary"]} !important;
        transition: all 0.15s ease-in-out;
        cursor: pointer;
        display: flex;
        align-items: center;
        width: 100%;
    }}

    div[data-testid="stRadio"] label:hover {{
        background: {COLORS["bg_surface"]} !important;
        color: {COLORS["text_primary"]} !important;
        border-color: {COLORS["border"]};
        transform: translateX(2px);
    }}

    div[data-testid="stRadio"] label[data-checked="true"],
    div[data-testid="stRadio"] label:has(input:checked) {{
        background: {COLORS["bg_surface"]} !important;
        color: {COLORS["sea_deep"]} !important;
        font-weight: 700 !important;
        border-color: #B8D5ED !important;
        border-left: 4px solid {COLORS["sea_deep"]} !important;
        box-shadow: 0 2px 6px rgba(38, 100, 142, 0.12);
    }}

    /* Hide default radio circles for sleek pill navigation */
    div[data-testid="stRadio"] label > div:first-child {{
        display: none !important;
    }}

    /* Top Navigation Header (Sea Side Coastal Header) */
    .fg-top-header {{
        background: linear-gradient(135deg, #FFFFFF 0%, {COLORS["bg_surface"]} 100%);
        border: 1px solid {COLORS["border"]};
        border-radius: 12px;
        padding: 1.15rem 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 1px 4px rgba(38, 100, 142, 0.05);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.85rem;
    }}

    .fg-header-left {{
        display: flex;
        flex-direction: column;
    }}

    .fg-header-title {{
        font-size: 1.4rem;
        font-weight: 800;
        color: {COLORS["text_primary"]};
        margin: 0;
        line-height: 1.2;
    }}

    .fg-header-subtitle {{
        font-size: 0.84rem;
        color: {COLORS["text_muted"]};
        font-weight: 500;
        margin-top: 0.2rem;
    }}

    .fg-header-right {{
        display: flex;
        align-items: center;
        gap: 0.65rem;
    }}

    .fg-badge-live {{
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.35rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        background-color: {COLORS["accent_light"]};
        color: #0E7490;
        border: 1px solid {COLORS["sea_aqua"]};
    }}

    .fg-badge-data {{
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.35rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
        background-color: {COLORS["sea_sand_light"]};
        color: #92400E;
        border: 1px solid {COLORS["sea_sand"]};
    }}

    /* Executive Welcome Banner (Deep Sea Accent) */
    .fg-welcome-banner {{
        background: linear-gradient(135deg, #FFFFFF 0%, {COLORS["bg_surface"]} 100%);
        border: 1px solid {COLORS["border"]};
        border-left: 4px solid {COLORS["sea_deep"]};
        border-radius: 12px;
        padding: 1.35rem 1.6rem;
        margin-bottom: 1.35rem;
        box-shadow: 0 1px 4px rgba(38, 100, 142, 0.04);
    }}

    .fg-welcome-headline {{
        font-size: 1.3rem;
        font-weight: 800;
        color: {COLORS["text_primary"]};
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.015em;
    }}

    .fg-welcome-subtext {{
        font-size: 0.86rem;
        color: {COLORS["text_secondary"]};
        margin: 0;
        line-height: 1.5;
        max-width: 900px;
    }}

    /* Unified Control Room KPI Card (Sea Side Elevated) */
    .fg-kpi-card {{
        background: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 1px 4px rgba(38, 100, 142, 0.04);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
        min-height: 115px;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    .fg-kpi-card:hover {{
        border-color: #B8D5ED;
        box-shadow: 0 4px 12px rgba(38, 100, 142, 0.08);
        transform: translateY(-2px);
    }}

    .fg-kpi-label {{
        font-size: 0.76rem;
        font-weight: 700;
        color: {COLORS["text_muted"]};
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.35rem;
    }}

    .fg-kpi-val {{
        font-size: 1.7rem;
        font-weight: 800;
        color: {COLORS["text_primary"]};
        line-height: 1.15;
        margin-bottom: 0.25rem;
        font-feature-settings: "cv02", "cv03", "cv04", "cv11";
    }}

    .fg-kpi-meta {{
        font-size: 0.76rem;
        color: {COLORS["text_muted"]};
        display: flex;
        align-items: center;
        gap: 0.35rem;
    }}

    /* Surface Cards (Sea Side Clean White with Wave Border) */
    .fg-card {{
        background: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-radius: 12px;
        padding: 1.35rem 1.5rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 1px 4px rgba(38, 100, 142, 0.04);
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    .fg-card:hover {{
        border-color: #B8D5ED;
        box-shadow: 0 3px 8px rgba(38, 100, 142, 0.06);
    }}

    .fg-card-title {{
        font-size: 1.05rem;
        font-weight: 700;
        color: {COLORS["text_primary"]};
        margin: 0 0 0.25rem 0;
    }}

    .fg-card-subtitle {{
        font-size: 0.82rem;
        color: {COLORS["text_muted"]};
        margin: 0 0 0.9rem 0;
        line-height: 1.45;
    }}

    /* Compact Risk Legend */
    .fg-legend-container {{
        background: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-radius: 10px;
        padding: 0.85rem 1.2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.85rem;
        margin-bottom: 1.25rem;
    }}

    .fg-legend-title {{
        font-size: 0.78rem;
        font-weight: 700;
        color: {COLORS["text_secondary"]};
        text-transform: uppercase;
        letter-spacing: 0.05em;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }}

    .fg-legend-items {{
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 1.15rem;
    }}

    .fg-legend-pill {{
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.78rem;
        color: {COLORS["text_secondary"]};
        font-weight: 500;
    }}

    .fg-legend-dot {{
        width: 10px;
        height: 10px;
        border-radius: 50%;
        display: inline-block;
    }}

    /* Empty States */
    .fg-empty-state {{
        background: #FFFFFF;
        border: 1px dashed {COLORS["border"]};
        border-radius: 12px;
        padding: 2.2rem 1.5rem;
        text-align: center;
        margin: 0.85rem 0;
    }}

    .fg-empty-title {{
        font-size: 0.98rem;
        font-weight: 700;
        color: {COLORS["text_primary"]};
        margin-bottom: 0.3rem;
    }}

    .fg-empty-desc {{
        font-size: 0.83rem;
        color: {COLORS["text_muted"]};
        max-width: 480px;
        margin: 0 auto;
        line-height: 1.5;
    }}

    /* Streamlit Primary Buttons (Sea Side Ocean Gradient: #26648E -> #4F8FC0) */
    .stButton > button {{
        background: linear-gradient(135deg, {COLORS["sea_deep"]} 0%, {COLORS["sea_wave"]} 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding: 0.52rem 1.15rem !important;
        border-radius: 8px !important;
        border: none !important;
        box-shadow: 0 2px 8px rgba(38, 100, 142, 0.25) !important;
        transition: all 0.2s ease !important;
    }}

    .stButton > button:hover {{
        background: linear-gradient(135deg, #1C4D6E 0%, #3C75A1 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 14px rgba(38, 100, 142, 0.35) !important;
        transform: translateY(-1px);
    }}

    /* Streamlit Secondary Buttons (Sea Side Soft Coastal Pill) */
    .stButton > button[kind="secondary"] {{
        background: #FFFFFF !important;
        color: {COLORS["sea_deep"]} !important;
        border: 1.2px solid {COLORS["border"]} !important;
        box-shadow: 0 1px 3px rgba(38, 100, 142, 0.05) !important;
        font-weight: 600 !important;
    }}

    .stButton > button[kind="secondary"]:hover {{
        background: {COLORS["bg_surface"]} !important;
        border-color: {COLORS["sea_wave"]} !important;
        color: {COLORS["sea_deep"]} !important;
        transform: translateY(-1px);
    }}

    /* Streamlit Download Buttons (Deep Sea Outline) */
    .stDownloadButton > button {{
        background-color: #FFFFFF !important;
        color: {COLORS["sea_deep"]} !important;
        border: 1.5px solid {COLORS["sea_wave"]} !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 3px rgba(38, 100, 142, 0.08) !important;
        transition: all 0.2s ease !important;
    }}

    .stDownloadButton > button:hover {{
        background-color: {COLORS["bg_surface"]} !important;
        color: #1C4D6E !important;
        border-color: {COLORS["sea_deep"]} !important;
        box-shadow: 0 3px 8px rgba(38, 100, 142, 0.18) !important;
        transform: translateY(-1px);
    }}

    /* Form Inputs Focus Ring (Ocean Wave Focus) */
    .stTextInput input, .stNumberInput input, .stSelectbox select {{
        border-radius: 8px !important;
        border: 1px solid {COLORS["border"]} !important;
        background-color: #FFFFFF !important;
        color: {COLORS["text_primary"]} !important;
        font-size: 0.86rem !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    .stTextInput input:focus, .stNumberInput input:focus {{
        border-color: {COLORS["sea_wave"]} !important;
        box-shadow: 0 0 0 3px rgba(79, 143, 192, 0.22) !important;
    }}

    /* Streamlit Tabs (Sea Side Clean Underline) */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 1.5rem;
        border-bottom: 2px solid {COLORS["border"]};
        background-color: transparent;
        margin-bottom: 1rem;
    }}

    .stTabs [data-baseweb="tab"] {{
        height: 42px;
        white-space: pre-wrap;
        border-radius: 0px;
        border: none;
        color: {COLORS["text_muted"]};
        font-weight: 600;
        font-size: 0.86rem;
        padding: 0 0.5rem;
        background-color: transparent;
        transition: all 0.15s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        color: {COLORS["sea_wave"]};
    }}

    .stTabs [aria-selected="true"] {{
        color: {COLORS["sea_deep"]} !important;
        border-bottom: 3px solid {COLORS["sea_deep"]} !important;
        font-weight: 700 !important;
    }}

    /* Native Metric Containers */
    [data-testid="stMetric"] {{
        background-color: #FFFFFF;
        border: 1px solid {COLORS["border"]};
        border-top: 3px solid {COLORS["sea_wave"]};
        border-radius: 10px;
        padding: 0.85rem 1.15rem;
        box-shadow: 0 1px 4px rgba(38, 100, 142, 0.04);
        transition: all 0.2s ease;
    }}

    [data-testid="stMetric"]:hover {{
        border-color: #B8D5ED;
        box-shadow: 0 3px 8px rgba(38, 100, 142, 0.08);
        transform: translateY(-1px);
    }}

    [data-testid="stMetricLabel"] {{
        font-size: 0.76rem !important;
        font-weight: 700 !important;
        color: {COLORS["text_muted"]} !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}

    [data-testid="stMetricValue"] {{
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: {COLORS["text_primary"]} !important;
        line-height: 1.2;
    }}

    /* Dataframe View */
    .stDataFrame {{
        border: 1px solid {COLORS["border"]};
        border-radius: 8px;
        overflow: hidden;
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def get_svg_brand_mark(width: int = 28, height: int = 28) -> str:
    """
    Returns an inline SVG brand crest for FloodGuard AI in Sea Side colors.
    """
    return f"""
    <svg width="{width}" height="{height}" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M16 2L4 7V15C4 22.38 9.12 28.98 16 30C22.88 28.98 28 22.38 28 15V7L16 2Z" fill="{COLORS['sea_deep']}" fill-opacity="0.12" stroke="{COLORS['sea_deep']}" stroke-width="2.2" stroke-linejoin="round"/>
        <path d="M9 16C10.5 14.5 12 14.5 13.5 16C15 17.5 16.5 17.5 18 16C19.5 14.5 21 14.5 22.5 16" stroke="{COLORS['sea_wave']}" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M9 20C10.5 18.5 12 18.5 13.5 20C15 21.5 16.5 21.5 18 20C19.5 18.5 21 18.5 22.5 20" stroke="{COLORS['sea_aqua']}" stroke-width="2.2" stroke-linecap="round"/>
        <circle cx="16" cy="11" r="2.4" fill="{COLORS['sea_deep']}"/>
    </svg>
    """


def render_sidebar_brand():
    """
    Renders compact sidebar brand mark and identity in Sea Side colors.
    """
    svg_mark = get_svg_brand_mark(32, 32)
    sidebar_html = f"""
    <div style="padding: 0.4rem 0 0.9rem 0; border-bottom: 1px solid {COLORS['border']}; margin-bottom: 0.9rem;">
        <div style="display: flex; align-items: center; gap: 0.75rem;">
            {svg_mark}
            <div>
                <div style="font-size: 1.15rem; font-weight: 800; color: {COLORS['text_primary']}; letter-spacing: -0.01em; line-height: 1.1;">{BRAND_NAME}</div>
                <div style="display: flex; align-items: center; gap: 0.35rem; margin-top: 0.2rem;">
                    <span style="display: inline-block; width: 7px; height: 7px; border-radius: 50%; background-color: {COLORS['sea_aqua']}; box-shadow: 0 0 6px {COLORS['sea_aqua']};"></span>
                    <span style="font-size: 0.72rem; color: {COLORS['sea_deep']}; font-weight: 700;">Sea Side Operational v2.4</span>
                </div>
            </div>
        </div>
    </div>
    """
    st.sidebar.markdown(sidebar_html, unsafe_allow_html=True)


def render_sidebar_status():
    """
    Renders compact system health and verified data telemetry in the sidebar.
    """
    st.sidebar.markdown(
        f"""
        <div style="background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 0.8rem; margin-top: 1.25rem;">
            <div style="font-size: 0.7rem; font-weight: 700; color: {COLORS['text_muted']}; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.35rem;">
                Telemetry & Model Status
            </div>
            <div style="display: flex; align-items: center; gap: 0.4rem; font-size: 0.78rem; color: {COLORS['sea_deep']}; font-weight: 700;">
                <span style="font-size: 0.65rem;">●</span> Random Forest (200 Trees)
            </div>
            <div style="font-size: 0.73rem; color: {COLORS['text_secondary']}; margin-top: 0.25rem; line-height: 1.4;">
                Station Callset: <b>10,000 Verified</b><br>
                Schema: <b>14 Features &bull; 0 Missing</b><br>
                Spatial Extent: <b>India Macro-Grid</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_header(page_title: str, subtitle: str, dataset_status: str = "10,000 Verified Records | Zero Nulls"):
    """
    Renders clean top header with title, subtitle, and operational status badge in Sea Side colors.
    """
    header_html = f"""
    <div class="fg-top-header">
        <div class="fg-header-left">
            <h1 class="fg-header-title">{page_title}</h1>
            <div class="fg-header-subtitle">{subtitle}</div>
        </div>
        <div class="fg-header-right">
            <div class="fg-badge-live">
                <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background-color: {COLORS['sea_aqua']};"></span> Active Decision Support
            </div>
            <div class="fg-badge-data">
                {dataset_status}
            </div>
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)


def render_welcome_banner(
    headline: str = "Flood intelligence, made actionable.",
    subtext: str = "Decision-support command console for emergency agencies, disaster management authorities (NDRF/SDMA), and district magistrates to transition from reactive relief to predictive mitigation."
):
    """
    Renders the executive overview welcome banner.
    """
    banner_html = f"""
    <div class="fg-welcome-banner">
        <h2 class="fg-welcome-headline">{headline}</h2>
        <p class="fg-welcome-subtext">{subtext}</p>
    </div>
    """
    st.markdown(banner_html, unsafe_allow_html=True)


def render_kpi_card_v2(
    title: str,
    value: str,
    subtitle: str,
    accent_color: str = "#26648E",
    badge_text: str = ""
):
    """
    Renders a unified control room KPI card.
    """
    badge_html = (
        f'<span style="background-color: {COLORS["bg_surface"]}; color: {COLORS["text_secondary"]}; font-size: 0.68rem; padding: 0.18rem 0.45rem; border-radius: 4px; font-weight: 700; border: 1px solid {COLORS["border"]};">{badge_text}</span>'
        if badge_text else ""
    )
    card_html = f"""
    <div class="fg-kpi-card" style="border-top: 3.5px solid {accent_color};">
        <div>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div class="fg-kpi-label">{title}</div>
                {badge_html}
            </div>
            <div class="fg-kpi-val">{value}</div>
        </div>
        <div class="fg-kpi-meta">{subtitle}</div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)


def render_compact_risk_legend(model_name: str = "Random Forest Ensemble"):
    """
    Renders a compact risk legend and clear model/data status label.
    """
    legend_html = f"""
    <div class="fg-legend-container">
        <div class="fg-legend-title">
            <span>Risk Classification Legend:</span>
        </div>
        <div class="fg-legend-items">
            <div class="fg-legend-pill">
                <span class="fg-legend-dot" style="background-color: {COLORS['risk_low']};"></span>
                <span><b>Low</b> (&lt; 35%)</span>
            </div>
            <div class="fg-legend-pill">
                <span class="fg-legend-dot" style="background-color: {COLORS['risk_moderate']};"></span>
                <span><b>Moderate</b> (35% – 65%)</span>
            </div>
            <div class="fg-legend-pill">
                <span class="fg-legend-dot" style="background-color: {COLORS['risk_high']};"></span>
                <span><b>High</b> (65% – 85%)</span>
            </div>
            <div class="fg-legend-pill">
                <span class="fg-legend-dot" style="background-color: {COLORS['risk_critical']};"></span>
                <span><b>Critical</b> (&ge; 85%)</span>
            </div>
        </div>
        <div style="font-size: 0.76rem; color: {COLORS['text_muted']}; font-weight: 600;">
            Primary Pipeline: <b style="color: {COLORS['sea_deep']};">{model_name}</b> &bull; Calibrated Probabilities
        </div>
    </div>
    """
    st.markdown(legend_html, unsafe_allow_html=True)


def render_empty_state(title: str, description: str):
    """
    Renders a clean empty state card when no records match filter criteria.
    """
    html = f"""
    <div class="fg-empty-state">
        <div class="fg-empty-title">{title}</div>
        <div class="fg-empty-desc">{description}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_risk_gauge_chart(probability: float, tier: str, color: str) -> go.Figure:
    """
    Generates a clean Plotly semi-circular gauge chart for flood probability score.
    """
    percentage = round(probability * 100, 1)

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=percentage,
            number={"suffix": "%", "font": {"size": 36, "color": COLORS["text_primary"], "family": "Inter"}},
            title={
                "text": f"<b>{tier.upper()} FLOOD RISK TIER</b>",
                "font": {"size": 12, "color": color, "family": "Inter"},
            },
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": COLORS["border"]},
                "bar": {"color": color, "thickness": 0.28},
                "bgcolor": COLORS["bg_surface"],
                "borderwidth": 1,
                "bordercolor": COLORS["border"],
                "steps": [
                    {"range": [0, 35], "color": "#E0F7FA"},    # Sea Aqua soft tint
                    {"range": [35, 65], "color": "#FFF3D6"},   # Warm Sand soft tint
                    {"range": [65, 85], "color": "#FFE5DF"},   # Soft Sunset Coral
                    {"range": [85, 100], "color": "#FEE2E2"},  # Critical Red
                ],
                "threshold": {
                    "line": {"color": color, "width": 4},
                    "thickness": 0.8,
                    "value": percentage,
                },
            },
        )
    )

    fig.update_layout(
        height=220,
        margin=dict(l=15, r=15, t=30, b=10),
        paper_bgcolor="#FFFFFF",
        font={"family": "Inter"},
    )
    return fig


def render_alert_banner(title: str, message: str, tier: str):
    """
    Renders styled operational alert banners according to disaster risk level.
    """
    border_color = (
        COLORS["risk_critical"] if tier in ["Critical", "High"]
        else (COLORS["risk_moderate"] if tier == "Moderate" else COLORS["accent_primary"])
    )
    bg_color = (
        "#FEF2F2" if tier == "Critical"
        else ("#FFFBEB" if tier in ["Moderate", "High"] else "#F0FDF4")
    )
    text_color = (
        "#991B1B" if tier == "Critical"
        else ("#92400E" if tier in ["Moderate", "High"] else "#065F46")
    )

    html = f"""
    <div style="background-color: {bg_color}; border-left: 4px solid {border_color}; border-radius: 8px; padding: 0.85rem 1.15rem; color: {text_color}; margin-bottom: 0.85rem;">
        <div style="font-weight: 700; font-size: 0.88rem; margin-bottom: 0.2rem;">
            {title}
        </div>
        <div style="font-size: 0.82rem; line-height: 1.45; color: {text_color};">
            {message}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def switch_to_page(page_path: str):
    """
    Safely navigates to a Streamlit page.
    """
    try:
        st.switch_page(page_path)
    except Exception:
        try:
            st.switch_page(page_path.replace("pages/", ""))
        except Exception:
            pass


def render_top_navbar(current_page: str = "Overview"):
    """
    Renders an unmistakable, prominent Top Navigation Bar on every single page.
    Allows one-click switching across all 7 intelligence modules, ensuring the user
    can effortlessly navigate even when the sidebar is collapsed.
    """
    svg_icon = get_svg_brand_mark(26, 26)
    
    st.markdown(
        f"""
        <div style="background: linear-gradient(90deg, #FFFFFF 0%, {COLORS['bg_surface']} 100%);
                    border: 1px solid {COLORS['border']};
                    border-radius: 12px;
                    padding: 0.65rem 1.1rem;
                    margin-bottom: 0.85rem;
                    box-shadow: 0 2px 8px rgba(38, 100, 142, 0.05);
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    flex-wrap: wrap;
                    gap: 0.5rem;">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
                {svg_icon}
                <div>
                    <span style="font-size: 1.1rem; font-weight: 800; color: {COLORS['sea_deep']}; letter-spacing: -0.01em;">{BRAND_NAME}</span>
                    <span style="margin-left: 0.45rem; background: {COLORS['sea_sand']}; color: #784D00; font-size: 0.68rem; font-weight: 700; padding: 0.15rem 0.45rem; border-radius: 4px;">
                        Sea Side Control Room
                    </span>
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 0.8rem;">
                <span style="font-size: 0.76rem; color: {COLORS['text_muted']}; font-weight: 600;">
                    Active Module: <strong style="color: {COLORS['sea_deep']};">{current_page}</strong>
                </span>
                <span style="display: inline-flex; align-items: center; gap: 0.35rem; font-size: 0.72rem; font-weight: 700; color: #0E7490; background: {COLORS['accent_light']}; padding: 0.2rem 0.55rem; border-radius: 9999px; border: 1px solid {COLORS['sea_aqua']};">
                    <span style="width: 6px; height: 6px; border-radius: 50%; background-color: {COLORS['sea_aqua']};"></span> Verified Telemetry
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 7 Nav Buttons in columns
    nav_items = [
        ("Overview", "📊", "pages/1_Executive_Overview.py"),
        ("Prediction", "⚡", "pages/2_Flood_Risk_Prediction.py"),
        ("Risk Map", "🗺️", "pages/3_Interactive_Risk_Map.py"),
        ("Route Planner", "🧭", "pages/4_Evacuation_Route_Planner.py"),
        ("Data Explorer", "🔍", "pages/5_Data_Explorer.py"),
        ("Model Metrics", "📈", "pages/6_Model_Performance.py"),
        ("About", "ℹ️", "pages/7_About_the_Project.py"),
    ]
    
    cols = st.columns(7)
    for i, (name, icon, path) in enumerate(nav_items):
        is_active = (name.lower() in current_page.lower()) or (current_page.lower() in name.lower())
        btn_label = f"{icon} {name}"
        btn_type = "primary" if is_active else "secondary"
        if cols[i].button(btn_label, key=f"nav_pill_{name}", type=btn_type, use_container_width=True):
            if not is_active:
                switch_to_page(path)


def render_hero_header(
    title: str,
    subtitle: str,
    badge_text: str = "Active Decision Support",
    model_status: str = "10,000 Verified Records | Zero Nulls",
):
    """
    Renders an unmistakable, commanding Sea Side gradient hero banner.
    Combines deep oceanic navy, sea blue, and coastal aqua with warm sand highlights.
    """
    hero_html = f"""
    <div style="background: linear-gradient(135deg, #102A43 0%, #1A365D 25%, {COLORS['sea_deep']} 65%, {COLORS['sea_wave']} 100%);
                border-radius: 14px;
                padding: 1.45rem 1.85rem;
                margin-bottom: 1.25rem;
                color: #FFFFFF;
                box-shadow: 0 4px 20px rgba(16, 42, 67, 0.16);
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 1rem;">
        <div style="max-width: 740px;">
            <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.45rem; flex-wrap: wrap;">
                <span style="background: rgba(83, 210, 220, 0.22); color: {COLORS['sea_aqua']}; border: 1px solid {COLORS['sea_aqua']}; font-size: 0.72rem; font-weight: 700; padding: 0.2rem 0.6rem; border-radius: 9999px; text-transform: uppercase; letter-spacing: 0.06em;">
                    ● OPERATIONAL // REAL-TIME ENGINE
                </span>
                <span style="background: {COLORS['sea_sand']}; color: #784D00; font-size: 0.72rem; font-weight: 700; padding: 0.2rem 0.6rem; border-radius: 9999px;">
                    {badge_text}
                </span>
            </div>
            <h1 style="color: #FFFFFF; font-size: 1.68rem; font-weight: 800; margin: 0 0 0.35rem 0; letter-spacing: -0.02em; line-height: 1.22;">
                {title}
            </h1>
            <p style="color: rgba(255, 255, 255, 0.88); font-size: 0.88rem; margin: 0; line-height: 1.45;">
                {subtitle}
            </p>
        </div>
        <div style="display: flex; flex-direction: column; align-items: flex-end; gap: 0.35rem;">
            <div style="background: rgba(255, 255, 255, 0.12); backdrop-filter: blur(8px); border: 1px solid rgba(255, 255, 255, 0.25); border-radius: 8px; padding: 0.6rem 0.95rem; text-align: right;">
                <div style="font-size: 0.68rem; color: {COLORS['sea_aqua']}; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">Telemetry Status</div>
                <div style="font-size: 0.82rem; font-weight: 700; color: #FFFFFF;">{model_status}</div>
            </div>
        </div>
    </div>
    """
    st.markdown(hero_html, unsafe_allow_html=True)


def render_kpi_card_v3(
    title: str,
    value: str,
    subtitle: str,
    icon: str = "📊",
    accent_color: str = "#26648E",
    badge_text: str = "",
    icon_bg: str = "#EBF3FA",
):
    """
    Renders an elevated, luxury Sea Side KPI card.
    Features a top color accent, icon circle, bold primary metric, and warm sand status badge.
    """
    badge_html = (
        f'<span style="background: {COLORS["sea_sand"]}; color: #784D00; font-size: 0.68rem; padding: 0.18rem 0.5rem; border-radius: 9999px; font-weight: 700;">{badge_text}</span>'
        if badge_text else ""
    )
    card_html = f"""
    <div style="background: #FFFFFF;
                border: 1px solid {COLORS['border']};
                border-top: 4px solid {accent_color};
                border-radius: 12px;
                padding: 1.15rem 1.3rem;
                box-shadow: 0 2px 8px rgba(38, 100, 142, 0.05);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                min-height: 124px;
                transition: transform 0.2s ease, box-shadow 0.2s ease;">
        <div>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.45rem;">
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                    <span style="display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 6px; background: {icon_bg}; font-size: 1rem;">
                        {icon}
                    </span>
                    <span style="font-size: 0.76rem; font-weight: 700; color: {COLORS['text_muted']}; text-transform: uppercase; letter-spacing: 0.05em;">
                        {title}
                    </span>
                </div>
                {badge_html}
            </div>
            <div style="font-size: 2.05rem; font-weight: 800; color: {COLORS['text_primary']}; line-height: 1.15; margin-bottom: 0.35rem; font-family: 'Inter', sans-serif;">
                {value}
            </div>
        </div>
        <div style="font-size: 0.77rem; color: {COLORS['text_secondary']}; font-weight: 500; display: flex; align-items: center; gap: 0.35rem;">
            {subtitle}
        </div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

