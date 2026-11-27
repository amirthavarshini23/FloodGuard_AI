"""
FloodGuard AI - Evacuation Route Planner
Module 4: Risk-Aware Evacuation Route Optimization (NetworkX Dijkstra & A* Search)
"""

import sys
import json
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
from streamlit_folium import st_folium

from src.config import COLORS
from src.route_optimizer import (
    EVACUATION_NETWORKS,
    build_network_graph,
    compute_evacuation_routes,
    render_folium_evacuation_map,
    inspect_road_data_availability,
)
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — Evacuation Route Planner",
        page_icon="🧭",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="Route Planner")

# Sea Side Hero Header
render_hero_header(
    title="Risk-Aware Evacuation Route Optimizer",
    subtitle="Graph-theoretic multi-criteria routing balancing travel distance and flood-related hazard.",
    badge_text="NetworkX Engine v2.4",
    model_status="Dijkstra & A* Heuristic Routing",
)

# Road Dataset Inspection & Provenance Verification
road_audit = inspect_road_data_availability()

st.markdown(
    f"""
    <div style="background-color: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-left: 4px solid {COLORS['sea_deep']}; border-radius: 8px; padding: 0.85rem 1.15rem; margin-bottom: 1.15rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.5rem;">
            <div>
                <span style="font-size: 0.72rem; font-weight: 700; color: {COLORS['sea_deep']}; text-transform: uppercase;">
                    Road-Network Data Provenance & Safety Protocol
                </span>
                <div style="font-weight: 700; font-size: 0.9rem; color: {COLORS['text_primary']}; margin: 0.15rem 0 0.25rem 0;">
                    Synthetic Demonstration Topologies (Algorithmic Research Prototype)
                </div>
                <div style="font-size: 0.81rem; color: {COLORS['text_secondary']}; line-height: 1.5;">
                    <b>Workspace Audit:</b> No external road-network GIS files were found in the project directory.
                    This module operates on <b>clearly labeled synthetic demonstration networks</b> with fictional nodes, calibrated geographic coordinates, and designated emergency high-ground shelters.<br>
                    <b>Critical Safety Disclaimer:</b> This module is an algorithmic research prototype demonstrating multi-criteria decision making.
                    <b>A low model-estimated risk does NOT guarantee a safe road in a physical flood emergency.</b>
                    Real-world evacuation actions must strictly follow directives from official emergency services (NDRF, SDMA, CWC) and certified field road closures.
                </div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

r_c1, r_c2 = st.columns([1.1, 2.0])

with r_c1:
    st.markdown(
        """
        <div class="fg-card">
            <div class="fg-card-title">Routing Configuration & Parameters</div>
        """,
        unsafe_allow_html=True,
    )

    net_key = st.selectbox(
        "Disaster Zone Network:",
        list(EVACUATION_NETWORKS.keys()),
        index=0,
        key="evac_network_key",
    )

    curr_net = EVACUATION_NETWORKS[net_key]
    all_nodes = curr_net["nodes"]
    origins = [k for k, v in all_nodes.items() if v["type"] == "origin"]
    shelters = [k for k, v in all_nodes.items() if v["type"] == "shelter"]
    junctions = [k for k, v in all_nodes.items() if v["type"] == "junction"]

    sel_origin = st.selectbox(
        "Evacuation Danger Origin (Start Node):",
        origins + junctions,
        format_func=lambda k: f"{all_nodes[k]['name']} ({all_nodes[k]['type'].title()})",
        index=0,
        key="evac_origin_select",
    )

    dest_strategy = st.radio(
        "Destination / Shelter Assignment:",
        ["Auto-Assign Optimal Safe Shelter", "Manual Destination Selection"],
        index=0,
        key="evac_dest_strategy",
    )

    if dest_strategy == "Manual Destination Selection":
        dest_candidates = [k for k in all_nodes.keys() if k != sel_origin]
        sel_destination = st.selectbox(
            "Target Emergency Destination:",
            dest_candidates,
            format_func=lambda k: f"{all_nodes[k]['name']} ({all_nodes[k]['type'].title()}, {all_nodes[k]['elevation']}m)",
            key="evac_manual_dest",
        )
    else:
        sel_destination = None

    st.markdown("---")
    st.markdown(f"<div style='font-size: 0.84rem; font-weight: 700; color: {COLORS['text_secondary']}; margin-bottom: 0.4rem;'>Algorithmic Strategy & Weighting:</div>", unsafe_allow_html=True)

    algo_choice = st.selectbox(
        "Graph Search Algorithm:",
        [
            "Dijkstra's Shortest Path Algorithm (Guaranteed Optimal)",
            "A* Search Algorithm (Admissible Haversine Heuristic)",
        ],
        index=0,
        key="evac_algo_choice",
    )
    algo_code = "astar" if "A*" in algo_choice else "dijkstra"

    risk_weight = st.slider(
        "Distance vs. Risk Balance Weight (λ):",
        min_value=0.0,
        max_value=1.0,
        value=0.65,
        step=0.05,
        key="evac_risk_weight",
        help="λ = 0.0: Pure Shortest Distance | λ = 0.50: Equal Balance | λ = 0.65: Safe Risk-Averse | λ = 1.0: Pure Minimum Risk",
    )

    if risk_weight == 0.0:
        weight_label = "⚡ Mode: Pure Distance Optimization (0% Risk Consideration)"
        weight_color = COLORS["text_muted"]
    elif risk_weight < 0.50:
        weight_label = f"⚡ Mode: Distance-Biased Trade-off ({(1-risk_weight)*100:.0f}% Dist / {risk_weight*100:.0f}% Risk)"
        weight_color = COLORS["sea_wave"]
    elif risk_weight <= 0.80:
        weight_label = f"⚡ Mode: Balanced Risk-Averse ({(1-risk_weight)*100:.0f}% Dist / {risk_weight*100:.0f}% Risk)"
        weight_color = COLORS["sea_deep"]
    else:
        weight_label = "⚡ Mode: Maximum Hazard Avoidance (Aggressive Detour)"
        weight_color = COLORS["risk_critical"]

    st.markdown(
        f"""
        <div style="font-size: 0.76rem; font-weight: 600; color: {weight_color}; background: {COLORS['bg_surface']}; border: 1px solid {COLORS['border']}; border-radius: 4px; padding: 0.3rem 0.6rem; margin-bottom: 0.6rem;">
            {weight_label}
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Documented Edge Cost Formula & Units", expanded=False):
        st.markdown(
            r"""
            $$\text{Cost}_{\text{norm}}(e) = (1 - \lambda) \cdot \left(\frac{d_e}{d_{\max}}\right) + \lambda \cdot (H_e)^\gamma$$
            * **$d_e / d_{\max}$**: Physical distance normalized by maximum edge distance (dimensionless $[0, 1]$).
            * **$H_e$**: Scaled environmental flood hazard index (dimensionless $[0, 1]$).
            * **$\gamma = 1.8$**: Non-linear penalty factor heavily disincentivizing hazardous corridors.
            * **$\lambda \in [0, 1]$**: User-configurable risk-versus-distance trade-off factor.
            """
        )

    st.markdown("---")
    st.markdown(f"<div style='font-size: 0.84rem; font-weight: 700; color: {COLORS['text_secondary']}; margin-bottom: 0.4rem;'>Hydrological Stress & Field Road Blocks:</div>", unsafe_allow_html=True)

    surge_mult = st.slider(
        "River Flood Surge Multiplier:",
        min_value=0.5,
        max_value=2.0,
        value=1.1,
        step=0.1,
        key="evac_surge_mult",
        help="Simulates expanded overbank inundation affecting road base hazard.",
    )

    road_cutoff = st.slider(
        "Road Closure Hazard Cutoff:",
        min_value=0.60,
        max_value=1.00,
        value=0.85,
        step=0.05,
        key="evac_road_cutoff",
        help="Road segments with hazard ≥ cutoff are marked closed and impassable.",
    )

    edge_options = [
        (u, v, f"{attr.get('road', f'{u}-{v}')} ({all_nodes[u]['name'].split('(')[0].strip()} ↔ {all_nodes[v]['name'].split('(')[0].strip()})")
        for u, v, attr in curr_net["edges"]
    ]
    edge_label_map = {f"{u}___{v}": label for u, v, label in edge_options}

    blocked_selection = st.multiselect(
        "Simulate Confirmed Field Road / Bridge Closures:",
        options=list(edge_label_map.keys()),
        format_func=lambda k: f"⛔ {edge_label_map[k]}",
        key="evac_blocked_edges",
        help="Select specific corridors or submerged bridges to exclude from routing.",
    )

    parsed_blocked_edges = [
        tuple(key.split("___")) for key in blocked_selection
    ]

    st.markdown("</div>", unsafe_allow_html=True)

# Compute Routes with NetworkX
G = build_network_graph(
    network_key=net_key,
    flood_severity_factor=surge_mult,
    risk_weight=risk_weight,
    risk_power=1.8,
    max_hazard_cutoff=road_cutoff,
    manually_blocked_edges=parsed_blocked_edges,
)

try:
    route_out = compute_evacuation_routes(
        G=G,
        origin_node=sel_origin,
        target_shelter=sel_destination,
        algorithm=algo_code,
        risk_weight=risk_weight,
    )
except Exception as e:
    st.error(f"Routing computation error: {e}")
    st.stop()

with r_c2:
    if not route_out["has_valid_routes"]:
        st.markdown(
            f"""
            <div class="fg-card" style="border-left: 4px solid #DC2626;">
                <div style="font-weight: 800; font-size: 1.15rem; color: #991B1B; margin-bottom: 0.4rem;">
                    🚨 No Passable Ground Evacuation Corridor Available
                </div>
                <div style="font-size: 0.88rem; color: {COLORS['text_secondary']}; line-height: 1.55;">
                    <b>Origin:</b> {all_nodes[sel_origin]['name']}<br>
                    <b>Target Destination:</b> {route_out['shelter_info']['name']}<br>
                    <b>Topological Diagnostic:</b> All connecting paths have been severed by floodwaters exceeding closure threshold (Hazard ≥ {road_cutoff:.2f}) or designated field closures.<br>
                    <b>Incident Command Directive:</b> Ground evacuation suspended. Immediately mobilize amphibious watercraft, flood rescue boats, or aerial helicopter evacuation.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        r_map = render_folium_evacuation_map(net_key, G, route_out)
        st_folium(r_map, width=None, height=500, use_container_width=True)
    else:
        sh_stats = route_out["shortest_stats"]
        sf_stats = route_out["safe_stats"]

        st.markdown(
            f"""
            <div class="fg-card" style="margin-bottom: 0.9rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                    <div>
                        <div style="font-size: 1.15rem; font-weight: 800; color: {COLORS['text_primary']};">
                            Target Safe Destination: {route_out['shelter_info']['name']}
                        </div>
                        <div style="font-size: 0.82rem; color: {COLORS['text_muted']};">
                            High-Ground Elevation: <b>{route_out['shelter_info']['elevation']}m</b> &bull;
                            Available Beds: <b>{route_out['shelter_info'].get('available_beds', 'Equipped')}</b> &bull;
                            Algorithm: <b>{route_out['algorithm_used']}</b>
                        </div>
                    </div>
                    <span style="background-color: #ECFDF5; color: #065F46; border: 1px solid #A7F3D0; font-size: 0.76rem; font-weight: 700; padding: 0.3rem 0.7rem; border-radius: 9999px;">
                        Flood Exposure Reduction: -{route_out['hazard_reduction_pct']}%
                    </span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        rm1, rm2, rm3, rm4 = st.columns(4)
        with rm1:
            st.metric(
                "Safe Route Distance",
                f"{sf_stats['total_distance_km']} km",
                f"+{route_out['detour_distance_km']} km detour",
                delta_color="off",
            )
        with rm2:
            flooded_avoided = max(0.0, sh_stats["flooded_segments_km"] - sf_stats["flooded_segments_km"])
            st.metric(
                "Flooded Roads Avoided",
                f"{flooded_avoided:.1f} km",
                "Deep Inundation Bypassed",
                delta_color="normal",
            )
        with rm3:
            st.metric(
                "Est. Travel Time",
                f"{sf_stats['estimated_time_mins']} min",
                f"vs {sh_stats['estimated_time_mins']} min (Shortest)",
                delta_color="off",
            )
        with rm4:
            st.metric(
                "Mean Hazard Exposure",
                f"{sf_stats['avg_hazard_exposure']*100:.1f}%",
                f"Shortest was {sh_stats['avg_hazard_exposure']*100:.1f}%",
                delta_color="inverse",
            )

        st.markdown(
            f"""
            <div class="fg-card" style="border-left: 4px solid {COLORS['sea_deep']}; margin-bottom: 0.8rem; padding: 0.85rem 1.15rem;">
                <div style="font-weight: 700; font-size: 0.86rem; color: {COLORS['text_primary']}; margin-bottom: 0.2rem;">
                    Algorithmic Decision Justification — Why the Risk-Aware Route Was Selected
                </div>
                <div style="font-size: 0.82rem; color: {COLORS['text_secondary']}; line-height: 1.55;">
                    {route_out['explanation']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="fg-card" style="margin-bottom: 0.8rem; padding: 0.85rem 1.15rem;">
                <div class="fg-card-title" style="font-size: 0.92rem; margin-bottom: 0.2rem;">Detailed Multi-Criteria Route Comparison</div>
                <div class="fg-card-subtitle" style="margin-bottom: 0.6rem;">Trade-off analysis between distance-only optimization and risk-penalized graph routing.</div>
            """,
            unsafe_allow_html=True,
        )

        comp_data = [
            {
                "Evaluation Dimension": "Total Travel Distance",
                "Shortest Path (Distance-Only)": f"{sh_stats['total_distance_km']} km",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['total_distance_km']} km",
                "Trade-off / Net Impact": f"+{route_out['detour_distance_km']} km Detour",
            },
            {
                "Evaluation Dimension": "Cumulative Risk Cost (Σ H_e)",
                "Shortest Path (Distance-Only)": f"{sh_stats['cumulative_risk_cost']:.3f}",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['cumulative_risk_cost']:.3f}",
                "Trade-off / Net Impact": f"-{max(0.0, sh_stats['cumulative_risk_cost'] - sf_stats['cumulative_risk_cost']):.3f} Risk Cost",
            },
            {
                "Evaluation Dimension": "Normalized Path Cost (Cost_norm)",
                "Shortest Path (Distance-Only)": f"{sh_stats['total_norm_cost']:.4f}",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['total_norm_cost']:.4f}",
                "Trade-off / Net Impact": "Optimized by Graph Solver",
            },
            {
                "Evaluation Dimension": "Average Hazard Exposure",
                "Shortest Path (Distance-Only)": f"{sh_stats['avg_hazard_exposure']*100:.1f}%",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['avg_hazard_exposure']*100:.1f}%",
                "Trade-off / Net Impact": f"-{route_out['hazard_reduction_pct']}% Hazard Reduction",
            },
            {
                "Evaluation Dimension": "Peak Segment Hazard",
                "Shortest Path (Distance-Only)": f"{sh_stats['max_hazard_exposure']*100:.1f}%",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['max_hazard_exposure']*100:.1f}%",
                "Trade-off / Net Impact": "Avoids Critical Flooding",
            },
            {
                "Evaluation Dimension": "Submerged Segments (≥ 50% Hazard)",
                "Shortest Path (Distance-Only)": f"{sh_stats['flooded_segments_km']:.1f} km",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['flooded_segments_km']:.1f} km",
                "Trade-off / Net Impact": f"{sh_stats['flooded_segments_km'] - sf_stats['flooded_segments_km']:.1f} km Bypassed",
            },
            {
                "Evaluation Dimension": "Est. Travel Time (with Water Drag)",
                "Shortest Path (Distance-Only)": f"{sh_stats['estimated_time_mins']} min",
                "Risk-Aware Route (λ-Weighted)": f"{sf_stats['estimated_time_mins']} min",
                "Trade-off / Net Impact": f"{sf_stats['estimated_time_mins'] - sh_stats['estimated_time_mins']:+.1f} min Variance",
            },
        ]
        st.dataframe(pd.DataFrame(comp_data), use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            f"""
            <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 8px; padding: 0.5rem 0.9rem; margin-bottom: 0.6rem; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.75rem;">
                <div style="font-size: 0.76rem; font-weight: 700; color: {COLORS['text_secondary']}; text-transform: uppercase;">Map Cartography Legend:</div>
                <div style="display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; font-size: 0.76rem; color: {COLORS['text_secondary']};">
                    <span><b style="color: {COLORS['sea_deep']};">━━</b> Risk-Aware Safe Path</span>
                    <span><b style="color: #D97706;">┅┅</b> Shortest Path (Hazardous)</span>
                    <span><b style="color: #991B1B;">⛔┅</b> Blocked / Submerged Edge</span>
                    <span>🚨 Origin &bull; 🏕️ High-Ground Shelter</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        r_map = render_folium_evacuation_map(net_key, G, route_out)
        st_folium(r_map, width=None, height=530, use_container_width=True)

# Turn-by-Turn Navigation Checklist
st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div class="fg-card">
        <div class="fg-card-title">Turn-by-Turn Safe Evacuation Dispatch Checklist</div>
        <div class="fg-card-subtitle">
            Operational segment-by-segment waypoints for field emergency transport and convoy routing.
        </div>
    """,
    unsafe_allow_html=True,
)

if route_out["has_valid_routes"] and sf_stats["segments"]:
    steps_table = pd.DataFrame(sf_stats["segments"])[
        ["step", "from_node", "to_node", "road_name", "is_bridge", "distance_km", "hazard_level", "status"]
    ]
    steps_table.columns = ["Step", "From Waypoint", "To Waypoint", "Road Corridor", "Bridge Crossing", "Distance (km)", "Hazard Index", "Passage Status"]
    steps_table["Bridge Crossing"] = steps_table["Bridge Crossing"].apply(lambda b: "🌉 Bridge Link" if b else "Road Surface")
    st.dataframe(steps_table, use_container_width=True, hide_index=True)

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        steps_csv = steps_table.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Dispatch Checklist (CSV)",
            data=steps_csv,
            file_name=f"floodguard_evacuation_{sel_origin}.csv",
            mime="text/csv",
        )
    with col_d2:
        export_payload = {
            "network": net_key,
            "origin": all_nodes[sel_origin]["name"],
            "target_shelter": route_out["shelter_info"]["name"],
            "algorithm": route_out["algorithm_used"],
            "risk_weight": risk_weight,
            "shortest_route_stats": sh_stats,
            "safe_route_stats": sf_stats,
            "detour_distance_km": route_out["detour_distance_km"],
            "hazard_reduction_pct": route_out["hazard_reduction_pct"],
            "explanation": route_out["explanation"],
            "segments": sf_stats["segments"],
        }
        st.download_button(
            "📥 Download Complete Route Assessment (JSON)",
            data=json.dumps(export_payload, indent=2),
            file_name=f"floodguard_route_assessment_{sel_origin}.json",
            mime="application/json",
        )
else:
    st.warning("No continuous safe route found. All connecting road segments exceed closure thresholds or are blocked!")

st.markdown("</div>", unsafe_allow_html=True)
