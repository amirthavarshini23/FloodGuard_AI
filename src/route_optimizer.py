"""
FloodGuard AI - Risk-Aware Evacuation Route Optimization Engine
Utilizes NetworkX graph theory, Dijkstra's algorithm, and A* search with an
admissible Haversine heuristic to compute risk-balanced evacuation routes
avoiding inundated road corridors, submerged bridges, and high-hazard bottlenecks.

NOTE ON DATASETS:
As confirmed by inspect_road_data_availability(), no genuine road network GIS dataset
exists in this workspace. The evacuation networks defined here are explicitly labeled
SYNTHETIC DEMONSTRATION NETWORKS with fictional nodes and calibrated coordinates.
They serve as research prototypes and must not be used for real-life navigation.
"""

import os
import math
import networkx as nx
import folium
from folium import plugins
from typing import Dict, Any, List, Tuple, Optional


def inspect_road_data_availability(workspace_dir: str = ".") -> Dict[str, Any]:
    """
    Inspects the project workspace for genuine road-network datasets
    (Shapefiles, GeoJSON, OSM PBF/XML, GeoPackage, or Road CSVs).
    Returns audit findings and documents the necessity of synthetic demonstration networks.
    """
    road_extensions = [".shp", ".geojson", ".osm", ".pbf", ".gpkg", ".kml"]
    detected_files = []

    try:
        for root, dirs, files in os.walk(workspace_dir):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "dist", "__pycache__", ".git", ".gemini")]
            # Skip hidden, node_modules, and cache folders
            for file in files:
                f_lower = file.lower()
                if any(f_lower.endswith(ext) for ext in road_extensions):
                    detected_files.append(os.path.join(root, file))
                elif "road" in f_lower or "route" in f_lower or "network" in f_lower:
                    if f_lower.endswith(".csv"):
                        detected_files.append(os.path.join(root, file))
    except Exception:
        pass

    has_genuine_roads = len(detected_files) > 0

    return {
        "has_genuine_road_network": has_genuine_roads,
        "detected_files": detected_files,
        "demonstration_mode": True,
        "notice": (
            "Genuine road GIS layer detected."
            if has_genuine_roads
            else "No external road network dataset found in workspace. Using clearly labeled "
            "synthetic demonstration topologies with fictional nodes and calibrated coordinates."
        ),
        "disclaimer": (
            "Research Prototype: Routes are algorithmic demonstrations of risk-aware cost "
            "functions and graph search. They do NOT represent certified real-world road navigability. "
            "Real emergency evacuations must follow directives issued by official civil defense authorities."
        ),
    }


def haversine_distance_km(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
    """
    Computes the great-circle distance between two (lat, lon) coordinates in kilometers.
    Serves as an admissible heuristic for A* search on geographic road graphs.
    """
    lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
    lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    c = 2.0 * math.asin(math.sqrt(max(0.0, min(1.0, a))))
    return 6371.0 * c  # Earth radius ~ 6371 km


# =============================================================================
# SYNTHETIC DEMONSTRATION ROAD NETWORKS (FICTIONAL TOPOLOGIES)
# =============================================================================
EVACUATION_NETWORKS = {
    "Chennai — Adyar River Basin (Nandambakkam CheckDam) [Tamil Nadu]": {
        "center": [13.012, 80.195],
        "zoom": 13,
        "description": "Evacuation routing network for the Adyar River corridor in Chennai, surrounding the Nandambakkam CheckDam monitoring station. Simulates vulnerable riverbank settlements (Nandambakkam, Jafferkhanpet, Manapakkam) routing to high-ground shelters at St. Thomas Mount and Guindy.",
        "nodes": {
            "Origin_Nandambakkam": {
                "name": "Nandambakkam CheckDam Riverbank Colony",
                "pos": (13.0161, 80.1828),
                "elevation": 9.5,
                "type": "origin",
                "population": 11500,
            },
            "Origin_Jafferkhanpet": {
                "name": "Jafferkhanpet Lowland Settlement (Adyar Embankment)",
                "pos": (13.0245, 80.2030),
                "elevation": 8.2,
                "type": "origin",
                "population": 14200,
            },
            "Origin_Manapakkam": {
                "name": "Manapakkam MIOT Floodplain Ward",
                "pos": (13.0125, 80.1740),
                "elevation": 9.0,
                "type": "origin",
                "population": 8700,
            },
            "Junc_Saidapet": {
                "name": "Saidapet Maraimalai Adigal Bridge Junction",
                "pos": (13.0210, 80.2220),
                "elevation": 10.5,
                "type": "junction",
            },
            "Junc_Kathipara": {
                "name": "Guindy Kathipara Grade Separator (Elevated Hub)",
                "pos": (13.0070, 80.2025),
                "elevation": 14.8,
                "type": "junction",
            },
            "Junc_Porur": {
                "name": "Porur Flyover Arterial Intersection",
                "pos": (13.0340, 80.1580),
                "elevation": 16.5,
                "type": "junction",
            },
            "Junc_Alandur": {
                "name": "Alandur Metro Intermodal Transit Point",
                "pos": (12.9975, 80.2010),
                "elevation": 15.2,
                "type": "junction",
            },
            "Junc_LittleMount": {
                "name": "Little Mount Elevated Expressway Link",
                "pos": (13.0160, 80.2290),
                "elevation": 13.0,
                "type": "junction",
            },
            "Shelter_StThomasMount": {
                "name": "St. Thomas Mount High Ridge Emergency Shelter",
                "pos": (13.0040, 80.1930),
                "elevation": 64.0,
                "type": "shelter",
                "capacity": 6500,
                "available_beds": 4800,
                "facilities": "High Ridge Refuge, Emergency Helipad, Red Cross Medical Unit, 72h Food Stocks",
            },
            "Shelter_AnnaUniv": {
                "name": "Anna University High Elevation Campus Safe Haven",
                "pos": (13.0110, 80.2350),
                "elevation": 22.0,
                "type": "shelter",
                "capacity": 8000,
                "available_beds": 5900,
                "facilities": "Multi-Story Auditoriums, Emergency Power Grid, Water Purification Unit",
            },
            "Shelter_AirportAerocity": {
                "name": "Chennai Airport Elevated Aerocity Relief Center",
                "pos": (12.9860, 80.1650),
                "elevation": 26.0,
                "type": "shelter",
                "capacity": 5000,
                "available_beds": 3600,
                "facilities": "Logistics Runway Access, Amphibious Vehicle Bay, Backup Telecommunications",
            },
        },
        "edges": [
            ("Origin_Nandambakkam", "Junc_Kathipara", {"dist": 2.4, "base_hazard": 0.55, "road": "Mount-Poonamallee Main Road", "bridge": False}),
            ("Origin_Nandambakkam", "Origin_Manapakkam", {"dist": 1.2, "base_hazard": 0.82, "road": "Adyar South Embankment Road", "bridge": False}),
            ("Origin_Manapakkam", "Junc_Porur", {"dist": 2.9, "base_hazard": 0.40, "road": "Porur Link Road", "bridge": False}),
            ("Origin_Jafferkhanpet", "Junc_Kathipara", {"dist": 2.1, "base_hazard": 0.70, "road": "Inner Ring Road Causeway", "bridge": True}),
            ("Origin_Jafferkhanpet", "Junc_Saidapet", {"dist": 2.2, "base_hazard": 0.88, "road": "Adyar North Bund Road", "bridge": False}),
            ("Junc_Saidapet", "Junc_LittleMount", {"dist": 1.1, "base_hazard": 0.60, "road": "Maraimalai Adigal Bridge", "bridge": True}),
            ("Junc_Kathipara", "Junc_Alandur", {"dist": 1.2, "base_hazard": 0.15, "road": "GST Road Flyover", "bridge": False}),
            ("Junc_Kathipara", "Shelter_StThomasMount", {"dist": 1.4, "base_hazard": 0.10, "road": "Mount Hill Ascent Road", "bridge": False}),
            ("Junc_Alandur", "Shelter_StThomasMount", {"dist": 1.1, "base_hazard": 0.08, "road": "Butt Road Mountain Access", "bridge": False}),
            ("Junc_Alandur", "Shelter_AirportAerocity", {"dist": 3.8, "base_hazard": 0.05, "road": "GST Expressway South", "bridge": False}),
            ("Junc_Porur", "Shelter_AirportAerocity", {"dist": 5.4, "base_hazard": 0.12, "road": "Poonamallee Bypass Extension", "bridge": False}),
            ("Junc_LittleMount", "Shelter_AnnaUniv", {"dist": 1.3, "base_hazard": 0.08, "road": "Sardar Patel Elevated Road", "bridge": False}),
            ("Junc_Kathipara", "Junc_LittleMount", {"dist": 2.8, "base_hazard": 0.20, "road": "Guindy Industrial Arterial", "bridge": False}),
        ],
        "hazard_zones": [
            {"name": "Adyar River Overflow Spillway (Nandambakkam CheckDam)", "pos": [13.0161, 80.1828], "radius": 950, "hazard": "Critical (Crest Overflow & Backwater)"},
            {"name": "Jafferkhanpet Riverbank Submersion Depression", "pos": [13.0245, 80.2030], "radius": 850, "hazard": "Severe (Breach Inundation)"},
            {"name": "Saidapet Causeway Submerged Bridge Zone", "pos": [13.0210, 80.2220], "radius": 550, "hazard": "High (Submerged Bridge Deck)"},
        ],
    },
    "Ramanathapuram — Gundar River Basin (Kamuthi Bridge) [Tamil Nadu]": {
        "center": [9.420, 78.370],
        "zoom": 13,
        "description": "Evacuation routing network for the Gundar River flash-flood corridor in Ramanathapuram, around the Kamuthi Bridge hydrometric station. Simulates flash-surge evacuation from low-lying agricultural villages to elevated relief centers.",
        "nodes": {
            "Origin_KamuthiBridge": {
                "name": "Kamuthi Bridge Riverside Colony",
                "pos": (9.4172, 78.3683),
                "elevation": 18.2,
                "type": "origin",
                "population": 7800,
            },
            "Origin_Sengapadai": {
                "name": "Sengapadai Lowland Village",
                "pos": (9.4020, 78.3540),
                "elevation": 16.5,
                "type": "origin",
                "population": 5400,
            },
            "Origin_Mudukulathur": {
                "name": "Mudukulathur Downstream Ward",
                "pos": (9.3400, 78.5080),
                "elevation": 14.0,
                "type": "origin",
                "population": 9200,
            },
            "Junc_KamuthiBus": {
                "name": "Kamuthi Central Bus Terminal Junction",
                "pos": (9.4260, 78.3740),
                "elevation": 21.0,
                "type": "junction",
            },
            "Junc_Abiramam": {
                "name": "Abiramam Highway Crossroads",
                "pos": (9.4750, 78.4350),
                "elevation": 26.5,
                "type": "junction",
            },
            "Junc_Sayalgudi": {
                "name": "Sayalgudi Bypass Junction",
                "pos": (9.1980, 78.2970),
                "elevation": 19.0,
                "type": "junction",
            },
            "Shelter_Pasumpon": {
                "name": "Pasumpon Thevar Memorial High-Ground Shelter",
                "pos": (9.4350, 78.3620),
                "elevation": 38.0,
                "type": "shelter",
                "capacity": 4500,
                "available_beds": 3200,
                "facilities": "High Ridge Facility, Mobile Water Tanker Fleet, Primary Health Care Post",
            },
            "Shelter_Paramakudi": {
                "name": "Paramakudi District Disaster Relief Complex",
                "pos": (9.5450, 78.5910),
                "elevation": 44.0,
                "type": "shelter",
                "capacity": 7000,
                "available_beds": 5500,
                "facilities": "Regional NDRF Staging Base, Food Grain Warehouse, Hospital Annex",
            },
            "Shelter_Sayalgudi": {
                "name": "Sayalgudi Multi-Purpose Cyclone Relief Sanctuary",
                "pos": (9.2050, 78.3100),
                "elevation": 32.0,
                "type": "shelter",
                "capacity": 3500,
                "available_beds": 2600,
                "facilities": "Reinforced Concrete Shelter, Solar Inverter Grid, Satellite Radio",
            },
        },
        "edges": [
            ("Origin_KamuthiBridge", "Junc_KamuthiBus", {"dist": 1.2, "base_hazard": 0.65, "road": "Gundar Bund Road", "bridge": False}),
            ("Origin_KamuthiBridge", "Origin_Sengapadai", {"dist": 2.3, "base_hazard": 0.85, "road": "Causeway Link", "bridge": True}),
            ("Origin_Sengapadai", "Junc_Sayalgudi", {"dist": 8.5, "base_hazard": 0.45, "road": "South Coastal State Highway", "bridge": False}),
            ("Junc_KamuthiBus", "Shelter_Pasumpon", {"dist": 1.6, "base_hazard": 0.12, "road": "Pasumpon Memorial Way", "bridge": False}),
            ("Junc_KamuthiBus", "Junc_Abiramam", {"dist": 7.8, "base_hazard": 0.35, "road": "Kamuthi-Paramakudi Road", "bridge": False}),
            ("Junc_Abiramam", "Shelter_Paramakudi", {"dist": 9.2, "base_hazard": 0.08, "road": "NH49 Feeder Highway", "bridge": False}),
            ("Origin_Mudukulathur", "Junc_Abiramam", {"dist": 12.0, "base_hazard": 0.50, "road": "Mudukulathur-Abiramam Road", "bridge": False}),
            ("Origin_Mudukulathur", "Shelter_Paramakudi", {"dist": 14.5, "base_hazard": 0.30, "road": "Paramakudi Bypass Link", "bridge": False}),
            ("Junc_Sayalgudi", "Shelter_Sayalgudi", {"dist": 1.8, "base_hazard": 0.05, "road": "Sayalgudi Coastal Way", "bridge": False}),
        ],
        "hazard_zones": [
            {"name": "Gundar River Flash Flood Surge Zone (Kamuthi Bridge)", "pos": [9.4172, 78.3683], "radius": 1100, "hazard": "Critical (Torrential River Surge)"},
            {"name": "Sengapadai Lowland Inundation Basin", "pos": [9.4020, 78.3540], "radius": 800, "hazard": "Severe (Agricultural Overwash)"},
        ],
    },
    "Cuddalore — Vellar River Basin (Virudhachalam Anicut) [Tamil Nadu]": {
        "center": [11.485, 79.375],
        "zoom": 13,
        "description": "Evacuation routing network for the Vellar / Manimuktha River Basin in Cuddalore district, centered at Virudhachalam Anicut weir. Simulates weir overflow routing to high-ground college and Neyveli upland shelters.",
        "nodes": {
            "Origin_VirudhachalamAnicut": {
                "name": "Virudhachalam Anicut Weir Settlement",
                "pos": (11.4781, 79.3814),
                "elevation": 22.5,
                "type": "origin",
                "population": 6200,
            },
            "Origin_Manimuktha": {
                "name": "Manimuktha Riverside Settlement",
                "pos": (11.5120, 79.3320),
                "elevation": 24.0,
                "type": "origin",
                "population": 7500,
            },
            "Origin_Pennadam": {
                "name": "Pennadam Lowland Ward",
                "pos": (11.3920, 79.2310),
                "elevation": 21.0,
                "type": "origin",
                "population": 5800,
            },
            "Junc_VirudhachalamBus": {
                "name": "Virudhachalam Junction Bus Terminal",
                "pos": (11.5030, 79.3240),
                "elevation": 28.0,
                "type": "junction",
            },
            "Junc_Vadalur": {
                "name": "Vadalur Highway Crossroads",
                "pos": (11.5540, 79.5490),
                "elevation": 35.0,
                "type": "junction",
            },
            "Junc_CuddaloreBypass": {
                "name": "Cuddalore Road Bypass",
                "pos": (11.5200, 79.3850),
                "elevation": 31.0,
                "type": "junction",
            },
            "Shelter_VirudhachalamGovt": {
                "name": "Virudhachalam High Ground Government College",
                "pos": (11.5250, 79.3180),
                "elevation": 45.0,
                "type": "shelter",
                "capacity": 5000,
                "available_beds": 3800,
                "facilities": "Elevated College Campus, Solar Generators, Medical Station",
            },
            "Shelter_NeyveliElevated": {
                "name": "Neyveli Township Elevated Community Complex",
                "pos": (11.6050, 79.4880),
                "elevation": 52.0,
                "type": "shelter",
                "capacity": 9000,
                "available_beds": 7200,
                "facilities": "Industrial High Elevation Township, Multi-Bed Hospital, Ample Provisions",
            },
            "Shelter_PennadamSchool": {
                "name": "Pennadam High School Safe Shelter",
                "pos": (11.4080, 79.2450),
                "elevation": 36.0,
                "type": "shelter",
                "capacity": 3000,
                "available_beds": 2100,
                "facilities": "School Safe Hall, Clean Water Storage, First Aid Depot",
            },
        },
        "edges": [
            ("Origin_VirudhachalamAnicut", "Junc_CuddaloreBypass", {"dist": 4.5, "base_hazard": 0.70, "road": "Anicut Service Road", "bridge": True}),
            ("Origin_VirudhachalamAnicut", "Origin_Manimuktha", {"dist": 6.8, "base_hazard": 0.82, "road": "Vellar Bund Road", "bridge": False}),
            ("Origin_Manimuktha", "Junc_VirudhachalamBus", {"dist": 1.5, "base_hazard": 0.55, "road": "Town Causeway Road", "bridge": False}),
            ("Junc_VirudhachalamBus", "Shelter_VirudhachalamGovt", {"dist": 2.2, "base_hazard": 0.08, "road": "College Road Ascent", "bridge": False}),
            ("Junc_CuddaloreBypass", "Junc_Vadalur", {"dist": 9.8, "base_hazard": 0.20, "road": "Cuddalore Highway Link", "bridge": False}),
            ("Junc_Vadalur", "Shelter_NeyveliElevated", {"dist": 7.2, "base_hazard": 0.05, "road": "Neyveli Township Approach", "bridge": False}),
            ("Origin_Pennadam", "Shelter_PennadamSchool", {"dist": 2.4, "base_hazard": 0.25, "road": "Pennadam High Road", "bridge": False}),
            ("Shelter_PennadamSchool", "Junc_VirudhachalamBus", {"dist": 11.0, "base_hazard": 0.15, "road": "SH69 Northern Arterial", "bridge": False}),
        ],
        "hazard_zones": [
            {"name": "Virudhachalam Anicut Weir Overflow Zone", "pos": [11.4781, 79.3814], "radius": 1050, "hazard": "Critical (Crest Spillway Flooding)"},
            {"name": "Manimuktha Confluence Inundation", "pos": [11.5120, 79.3320], "radius": 750, "hazard": "Severe (Backwater Confluence Surge)"},
        ],
    },
    "Sivaganga — Upper Gundar Basin (Parthibanur Regulator) [Tamil Nadu]": {
        "center": [9.635, 78.480],
        "zoom": 13,
        "description": "Evacuation routing network for the Parthibanur Regulator barrage on the Gundar/Vaigai flood diversion system across Sivaganga and Ramanathapuram districts.",
        "nodes": {
            "Origin_ParthibanurRegulator": {
                "name": "Parthibanur Barrage Settlement",
                "pos": (9.6347, 78.4717),
                "elevation": 58.0,
                "type": "origin",
                "population": 5100,
            },
            "Origin_SouthBank": {
                "name": "Parthibanur South Bank Colony",
                "pos": (9.6220, 78.4650),
                "elevation": 57.2,
                "type": "origin",
                "population": 4200,
            },
            "Origin_Manamadurai": {
                "name": "Manamadurai River Bed Ward",
                "pos": (9.7020, 78.4510),
                "elevation": 62.0,
                "type": "origin",
                "population": 8200,
            },
            "Junc_NH49": {
                "name": "Parthibanur NH-49 Bypass Junction",
                "pos": (9.6450, 78.4820),
                "elevation": 64.0,
                "type": "junction",
            },
            "Junc_ParamakudiNorth": {
                "name": "Paramakudi North Arterial Intersector",
                "pos": (9.5600, 78.5720),
                "elevation": 68.0,
                "type": "junction",
            },
            "Junc_Ilayangudi": {
                "name": "Ilayangudi Road Crossroads",
                "pos": (9.6580, 78.5410),
                "elevation": 66.0,
                "type": "junction",
            },
            "Shelter_ParthibanurGovt": {
                "name": "Parthibanur Higher Secondary High Ground Shelter",
                "pos": (9.6480, 78.4680),
                "elevation": 74.0,
                "type": "shelter",
                "capacity": 3200,
                "available_beds": 2400,
                "facilities": "Elevated School Hall, Standby Generator, Potable Water Facility",
            },
            "Shelter_ParamakudiMunicipal": {
                "name": "Paramakudi Municipal Relief Center",
                "pos": (9.5480, 78.5950),
                "elevation": 72.0,
                "type": "shelter",
                "capacity": 6000,
                "available_beds": 4600,
                "facilities": "Civic Center Hall, Medical Emergency Clinic, Kitchen Supply Base",
            },
            "Shelter_ManamaduraiStadium": {
                "name": "Manamadurai Elevated Stadium Complex",
                "pos": (9.7150, 78.4420),
                "elevation": 78.0,
                "type": "shelter",
                "capacity": 4500,
                "available_beds": 3300,
                "facilities": "Sports Pavilion Sanctuary, Solar Lighting, Sanitary Units",
            },
        },
        "edges": [
            ("Origin_ParthibanurRegulator", "Junc_NH49", {"dist": 1.6, "base_hazard": 0.65, "road": "Regulator Dam Bund Road", "bridge": True}),
            ("Origin_ParthibanurRegulator", "Origin_SouthBank", {"dist": 1.8, "base_hazard": 0.85, "road": "Barrage Sluice Path", "bridge": False}),
            ("Origin_SouthBank", "Junc_NH49", {"dist": 2.7, "base_hazard": 0.50, "road": "South Canal Link", "bridge": False}),
            ("Junc_NH49", "Shelter_ParthibanurGovt", {"dist": 1.3, "base_hazard": 0.10, "road": "School Ridge Access Way", "bridge": False}),
            ("Junc_NH49", "Junc_Ilayangudi", {"dist": 6.8, "base_hazard": 0.25, "road": "NH49 National Highway", "bridge": False}),
            ("Junc_Ilayangudi", "Junc_ParamakudiNorth", {"dist": 11.2, "base_hazard": 0.15, "road": "East Feeder Highway", "bridge": False}),
            ("Junc_ParamakudiNorth", "Shelter_ParamakudiMunicipal", {"dist": 2.4, "base_hazard": 0.05, "road": "Paramakudi Town Arterial", "bridge": False}),
            ("Origin_Manamadurai", "Shelter_ManamaduraiStadium", {"dist": 2.1, "base_hazard": 0.20, "road": "Stadium Road Ascent", "bridge": False}),
            ("Origin_Manamadurai", "Junc_NH49", {"dist": 7.5, "base_hazard": 0.35, "road": "River Corridor Highway", "bridge": False}),
        ],
        "hazard_zones": [
            {"name": "Parthibanur Regulator Gate Discharge Spillway", "pos": [9.6347, 78.4717], "radius": 900, "hazard": "Critical (Regulator Gate Release Surge)"},
            {"name": "Gundar Diversion Canal Inundation Zone", "pos": [9.6220, 78.4650], "radius": 750, "hazard": "Severe (Canal Bank Breach)"},
        ],
    },
}


# =============================================================================
# GRAPH BUILDER & ROUTE COST FORMULATION
# =============================================================================
def build_network_graph(
    network_key: str,
    flood_severity_factor: float = 1.0,
    risk_weight: float = 0.65,
    risk_power: float = 1.8,
    max_hazard_cutoff: float = 0.85,
    manually_blocked_edges: Optional[List[Tuple[str, str]]] = None,
) -> nx.Graph:
    """
    Builds a NetworkX weighted graph with documented, normalized edge costs.

    ROUTING COST MATHEMATICAL FORMULATION:
    --------------------------------------
    Let e = (u, v) be an edge with physical distance d_e (in km) and flood hazard score H_e in [0, 1].
    To prevent arbitrary mixing of unscaled units (e.g., kilometers vs. dimensionless probabilities),
    we normalize distance by the maximum edge distance in the network:

        d_norm(e) = d_e / d_max   (in [0, 1], dimensionless)
        r_norm(e) = (H_e)^gamma   (in [0, 1], dimensionless risk penalty, gamma >= 1)

    The combined normalized edge cost is a convex combination weighted by user risk preference lambda in [0, 1]:

        Cost_norm(e) = (1 - lambda) * d_norm(e) + lambda * r_norm(e)

    Properties:
    - At lambda = 0.0: Pure Shortest-Distance path (Dijkstra on distance alone).
    - At lambda = 1.0: Pure Risk Minimization (avoids hazard exposure regardless of distance).
    - At lambda = 0.65 (default): Balanced trade-off penalizing both kilometers and flood hazard.
    - Edges where H_e >= max_hazard_cutoff or explicitly blocked are marked closed/impassable.
    """
    if network_key not in EVACUATION_NETWORKS:
        raise KeyError(f"Unknown network key: {network_key}")

    data = EVACUATION_NETWORKS[network_key]
    G = nx.Graph()

    # 1. Add Nodes
    for node_id, node_attr in data["nodes"].items():
        G.add_node(
            node_id,
            name=node_attr["name"],
            pos=node_attr["pos"],
            elevation=node_attr["elevation"],
            type=node_attr["type"],
            capacity=node_attr.get("capacity", 0),
            available_beds=node_attr.get("available_beds", 0),
            facilities=node_attr.get("facilities", ""),
            population=node_attr.get("population", 0),
        )

    # 2. Determine max edge distance for normalization
    raw_distances = [attr["dist"] for _, _, attr in data["edges"]]
    d_max = max(raw_distances) if raw_distances else 1.0

    # Format blocked edges set for quick lookup
    blocked_set = set()
    if manually_blocked_edges:
        for u_b, v_b in manually_blocked_edges:
            blocked_set.add((u_b, v_b))
            blocked_set.add((v_b, u_b))

    # 3. Add Edges with normalized cost
    lambda_w = max(0.0, min(1.0, float(risk_weight)))

    for u, v, attr in data["edges"]:
        dist = float(attr["dist"])
        base_h = float(attr["base_hazard"])
        road_name = str(attr.get("road", f"{u} to {v}"))
        is_bridge = bool(attr.get("bridge", False))

        # Dynamic environmental hazard scaling
        hazard = min(1.0, max(0.0, base_h * float(flood_severity_factor)))

        # Determine if edge is impassable (confirmed blocked by operator or cutoff)
        is_manually_blocked = (u, v) in blocked_set
        is_cutoff_blocked = (hazard >= float(max_hazard_cutoff))
        is_passable = not (is_manually_blocked or is_cutoff_blocked)

        # Dimensionless normalized terms
        d_norm = dist / d_max
        r_norm = hazard ** float(risk_power)

        # Normalized cost formula: (1 - lambda) * d_norm + lambda * r_norm
        cost_norm = max(1e-5, (1.0 - lambda_w) * d_norm + lambda_w * r_norm)

        # Equivalent physical cost for intuitive display (km equivalent)
        safe_cost_km = dist * (1.0 + (lambda_w / (1.0 - lambda_w + 0.05)) * (hazard ** risk_power))

        # If impassable, assign prohibitive weight so routing will never traverse it
        effective_cost = cost_norm if is_passable else 1e7
        effective_dist_cost = dist if is_passable else 1e7

        G.add_edge(
            u,
            v,
            distance=dist,
            base_hazard=base_h,
            hazard=hazard,
            d_norm=round(d_norm, 4),
            r_norm=round(r_norm, 4),
            cost_norm=round(cost_norm, 5),
            safe_cost_km=round(safe_cost_km, 3),
            effective_cost=effective_cost,
            effective_dist_cost=effective_dist_cost,
            road_name=road_name,
            is_bridge=is_bridge,
            is_passable=is_passable,
            is_manually_blocked=is_manually_blocked,
            is_cutoff_blocked=is_cutoff_blocked,
        )

    # Store network metadata on graph
    G.graph["d_max"] = d_max
    G.graph["risk_weight"] = lambda_w
    G.graph["network_key"] = network_key
    G.graph["flood_severity"] = flood_severity_factor

    return G


# =============================================================================
# ROUTE COMPUTATION ENGINE (DIJKSTRA & A* SEARCH)
# =============================================================================
def compute_evacuation_routes(
    G: nx.Graph,
    origin_node: str,
    target_shelter: Optional[str] = None,
    algorithm: str = "dijkstra",
    risk_weight: float = 0.65,
) -> Dict[str, Any]:
    """
    Computes both Shortest Path and Risk-Aware Evacuation Route.
    Supports Dijkstra's algorithm and A* Search with an admissible Haversine heuristic.
    Handles disconnected graphs and cases where no valid route exists.
    """
    if origin_node not in G:
        raise ValueError(f"Origin node '{origin_node}' does not exist in graph.")

    shelter_nodes = [node for node, data in G.nodes(data=True) if data["type"] == "shelter"]
    all_destinations = [node for node in G.nodes if node != origin_node]

    if not shelter_nodes and not all_destinations:
        raise ValueError("No destination nodes found in network graph.")

    # Auto-assign optimal shelter if not specified
    if not target_shelter or target_shelter not in G:
        candidate_destinations = shelter_nodes if shelter_nodes else all_destinations
        best_dest = None
        min_c = float("inf")
        for d in candidate_destinations:
            try:
                c = nx.shortest_path_length(G, origin_node, d, weight="effective_cost")
                if c < min_c and c < 1e6:
                    min_c = c
                    best_dest = d
            except nx.NetworkXNoPath:
                continue
        target_shelter = best_dest or candidate_destinations[0]

    # Create filtered subgraph containing ONLY passable edges for strict guarantee
    passable_edges = [(u, v) for u, v, data in G.edges(data=True) if data.get("is_passable", True)]
    G_passable = G.edge_subgraph(passable_edges).copy()
    # Add any isolated nodes so nodes are preserved
    for n in G.nodes:
        if n not in G_passable:
            G_passable.add_node(n, **G.nodes[n])

    d_max = G.graph.get("d_max", 1.0)
    lambda_w = max(0.0, min(1.0, float(risk_weight)))

    # Define admissible Haversine heuristics for A*
    def dist_heuristic(u: str, target: str) -> float:
        pos_u = G.nodes[u]["pos"]
        pos_t = G.nodes[target]["pos"]
        return haversine_distance_km(pos_u, pos_t)

    def norm_cost_heuristic(u: str, target: str) -> float:
        # Lower bound on remaining cost is straight-line distance * (1 - lambda) / d_max
        # Since r_norm >= 0, this heuristic never overestimates the true remaining cost.
        h_km = haversine_distance_km(G.nodes[u]["pos"], G.nodes[target]["pos"])
        return (1.0 - lambda_w) * (h_km / d_max)

    # 1. Compute Pure Shortest-Distance Path
    shortest_path = []
    shortest_error = None
    try:
        if algorithm.lower() == "astar":
            shortest_path = nx.astar_path(
                G_passable, origin_node, target_shelter, heuristic=dist_heuristic, weight="distance"
            )
        else:
            shortest_path = nx.dijkstra_path(
                G_passable, origin_node, target_shelter, weight="distance"
            )
    except nx.NetworkXNoPath:
        shortest_error = f"No open path exists between '{origin_node}' and '{target_shelter}'."
    except Exception as e:
        shortest_error = str(e)

    # 2. Compute Risk-Aware Path
    safe_path = []
    safe_error = None
    try:
        if algorithm.lower() == "astar":
            safe_path = nx.astar_path(
                G_passable, origin_node, target_shelter, heuristic=norm_cost_heuristic, weight="cost_norm"
            )
        else:
            safe_path = nx.dijkstra_path(
                G_passable, origin_node, target_shelter, weight="cost_norm"
            )
    except nx.NetworkXNoPath:
        safe_error = f"No passable safe path exists between '{origin_node}' and '{target_shelter}'."
    except Exception as e:
        safe_error = str(e)

    # Analyze Path Metrics
    shortest_stats = analyze_path_metrics(G, shortest_path)
    safe_stats = analyze_path_metrics(G, safe_path)

    # Route comparison analytics
    has_valid_routes = len(shortest_path) >= 2 and len(safe_path) >= 2
    dist_diff = round(max(0.0, safe_stats["total_distance_km"] - shortest_stats["total_distance_km"]), 2)
    risk_reduction_pct = (
        round(max(0.0, (shortest_stats["avg_hazard_exposure"] - safe_stats["avg_hazard_exposure"]) * 100), 1)
        if shortest_stats["avg_hazard_exposure"] > 0
        else 0.0
    )

    # Generate explanatory justification narrative
    explanation = generate_route_explanation(
        G,
        shortest_stats,
        safe_stats,
        origin_node,
        target_shelter,
        dist_diff,
        risk_reduction_pct,
        lambda_w,
    )

    dest_info = G.nodes[target_shelter]

    return {
        "network_key": G.graph.get("network_key", ""),
        "origin_node": origin_node,
        "target_shelter": target_shelter,
        "shelter_info": dest_info,
        "algorithm_used": "A* Search (Haversine Heuristic)" if algorithm.lower() == "astar" else "Dijkstra's Algorithm",
        "has_valid_routes": has_valid_routes,
        "shortest_path": shortest_path,
        "shortest_stats": shortest_stats,
        "shortest_error": shortest_error,
        "safe_path": safe_path,
        "safe_stats": safe_stats,
        "safe_error": safe_error,
        "detour_distance_km": dist_diff,
        "hazard_reduction_pct": risk_reduction_pct,
        "explanation": explanation,
        "risk_weight": lambda_w,
        "cost_formula": "Cost_norm(e) = (1 - λ) * (d_e / d_max) + λ * (H_e)^γ",
        "all_destinations": [
            {
                "id": node,
                "name": G.nodes[node]["name"],
                "type": G.nodes[node]["type"],
                "elevation": G.nodes[node]["elevation"],
                "available_beds": G.nodes[node].get("available_beds", 0),
            }
            for node in G.nodes
            if node != origin_node
        ],
    }


def analyze_path_metrics(G: nx.Graph, path: List[str]) -> Dict[str, Any]:
    """
    Computes rigorous distance, hazard exposure, cumulative cost, and transit time metrics.
    """
    if not path or len(path) < 2:
        return {
            "total_distance_km": 0.0,
            "cumulative_risk_cost": 0.0,
            "total_norm_cost": 0.0,
            "avg_hazard_exposure": 0.0,
            "max_hazard_exposure": 0.0,
            "flooded_segments_km": 0.0,
            "estimated_time_mins": 0.0,
            "safety_status": "No Route Found / Impassable",
            "segments": [],
        }

    total_dist = 0.0
    hazards = []
    cum_risk = 0.0
    total_norm = 0.0
    flooded_dist = 0.0
    segments = []

    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        edge_data = G[u][v]
        d = float(edge_data["distance"])
        h = float(edge_data["hazard"])
        c_norm = float(edge_data.get("cost_norm", 0.0))
        road = str(edge_data.get("road_name", f"{u}-{v}"))
        is_bridge = bool(edge_data.get("is_bridge", False))

        total_dist += d
        hazards.append(h)
        cum_risk += h
        total_norm += c_norm

        if h >= 0.50:
            flooded_dist += d

        u_data = G.nodes[u]
        v_data = G.nodes[v]

        if h >= 0.70:
            status = "CRITICAL: Severe Overbank Inundation"
            color = "#DC2626"
        elif h >= 0.40:
            status = "CAUTION: Moderate Waterlogging"
            color = "#F59E0B"
        else:
            status = "CLEAR: High-Ground Dry Corridor"
            color = "#10B981"

        segments.append({
            "step": i + 1,
            "from_node": u_data["name"],
            "to_node": v_data["name"],
            "road_name": road,
            "is_bridge": is_bridge,
            "distance_km": round(d, 2),
            "hazard_level": round(h, 2),
            "norm_cost": round(c_norm, 4),
            "status": status,
            "color": color,
        })

    avg_hazard = float(sum(hazards) / len(hazards)) if hazards else 0.0
    max_hazard = float(max(hazards)) if hazards else 0.0

    # Flood-degraded vehicle speed model: 38 km/h nominal down to 10 km/h in standing water
    avg_speed = max(10.0, 38.0 - (avg_hazard * 28.0))
    est_time = (total_dist / avg_speed) * 60.0

    if avg_hazard >= 0.60 or max_hazard >= 0.80:
        safety_status = "CRITICAL RISK: Route traverses active deep-water hazard corridors!"
    elif avg_hazard >= 0.35:
        safety_status = "MODERATE RISK: Caution required due to intermittent water ponding."
    else:
        safety_status = "OPTIMAL SAFE ROUTE: Minimum flood exposure confirmed."

    return {
        "total_distance_km": round(total_dist, 2),
        "cumulative_risk_cost": round(cum_risk, 3),
        "total_norm_cost": round(total_norm, 4),
        "avg_hazard_exposure": round(avg_hazard, 3),
        "max_hazard_exposure": round(max_hazard, 3),
        "flooded_segments_km": round(flooded_dist, 2),
        "estimated_time_mins": round(est_time, 1),
        "safety_status": safety_status,
        "segments": segments,
    }


def generate_route_explanation(
    G: nx.Graph,
    sh_stats: Dict[str, Any],
    sf_stats: Dict[str, Any],
    origin: str,
    target: str,
    detour_km: float,
    hazard_reduction: float,
    risk_weight: float,
) -> str:
    """
    Constructs a clear, professional narrative explaining why the risk-aware route was selected.
    """
    if not sf_stats["segments"]:
        return (
            "No passable evacuation path could be identified. All potential topological corridors "
            "between the origin and shelter exceed the flood closure threshold or are blocked."
        )

    if detour_km <= 0.05 and hazard_reduction <= 1.0:
        return (
            f"The risk-aware route coincides with the shortest path ({sf_stats['total_distance_km']} km). "
            f"The existing direct corridor operates with low baseline hazard exposure ({sf_stats['avg_hazard_exposure']*100:.1f}%), "
            "making any detour unnecessary."
        )

    # Identify bypassed high-hazard roads in shortest path
    bypassed_roads = [
        seg["road_name"] for seg in sh_stats["segments"] if seg["hazard_level"] >= 0.60
    ]
    bypassed_str = ", ".join(f"'{r}'" for r in bypassed_roads[:3]) if bypassed_roads else "coastal/riverbank depressions"

    return (
        f"The Risk-Aware Route Optimizer selected a {detour_km} km detour ({sf_stats['total_distance_km']} km total) "
        f"with an estimated travel time of {sf_stats['estimated_time_mins']} minutes. "
        f"At a risk weighting factor of λ = {risk_weight:.2f}, the algorithm deliberately bypassed hazardous segments "
        f"along {bypassed_str} (where peak hazard reaches {sh_stats['max_hazard_exposure']*100:.0f}%), "
        f"redirecting traffic through elevated bypass corridors and achieving a {hazard_reduction:.1f}% reduction in cumulative flood risk exposure."
    )


# =============================================================================
# FOLIUM GEOSPATIAL MAP VISUALIZATION
# =============================================================================
def render_folium_evacuation_map(
    network_key: str,
    G: nx.Graph,
    route_result: Dict[str, Any],
) -> folium.Map:
    """
    Renders an interactive Folium map with danger zones, shortest route (dashed amber),
    risk-aware route (solid teal), blocked bridges, and high-ground shelter markers.
    """
    net_data = EVACUATION_NETWORKS.get(network_key, list(EVACUATION_NETWORKS.values())[0])
    center = net_data["center"]
    zoom = net_data["zoom"]

    m = folium.Map(
        location=center,
        zoom_start=zoom,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    # 1. Render Flood Hazard Polygons / Buffer Zones
    for hz in net_data.get("hazard_zones", []):
        folium.Circle(
            location=hz["pos"],
            radius=hz["radius"],
            color="#DC2626",
            weight=1.5,
            fill=True,
            fill_color="#EF4444",
            fill_opacity=0.18,
            popup=f"<b>Hazard Zone:</b> {hz['name']}<br><b>Risk:</b> {hz['hazard']}",
            tooltip=f"🌊 {hz['name']} ({hz['hazard']})",
        ).add_to(m)

    # 2. Render Background Road Network (Including Blocked Edges)
    for u, v, attr in G.edges(data=True):
        pos_u = G.nodes[u]["pos"]
        pos_v = G.nodes[v]["pos"]
        h = attr["hazard"]
        is_passable = attr.get("is_passable", True)

        if not is_passable:
            edge_color = "#991B1B"
            edge_weight = 4
            dash_array = "3, 6"
            tooltip_txt = f"⛔ CLOSED ROAD / SUBMERGED: {attr['road_name']} (Hazard: {h:.2f})"
        elif h >= 0.70:
            edge_color = "#F87171"
            edge_weight = 3
            dash_array = "4, 4"
            tooltip_txt = f"⚠️ Severe Waterlogging: {attr['road_name']} (Hazard: {h:.2f})"
        elif h >= 0.40:
            edge_color = "#FCD34D"
            edge_weight = 2
            dash_array = None
            tooltip_txt = f"⚠️ Moderate Risk: {attr['road_name']} (Hazard: {h:.2f})"
        else:
            edge_color = "#CBD5E1"
            edge_weight = 2
            dash_array = None
            tooltip_txt = f"✔️ Passable Road: {attr['road_name']}"

        folium.PolyLine(
            locations=[pos_u, pos_v],
            color=edge_color,
            weight=edge_weight,
            opacity=0.75,
            dash_array=dash_array,
            tooltip=tooltip_txt,
        ).add_to(m)

    # 3. Render Pure Shortest Path (Dashed Amber line)
    shortest_path = route_result.get("shortest_path", [])
    if len(shortest_path) >= 2:
        shortest_coords = [G.nodes[node]["pos"] for node in shortest_path]
        sh_dist = route_result.get("shortest_stats", {}).get("total_distance_km", 0.0)
        folium.PolyLine(
            locations=shortest_coords,
            color="#D97706",  # Dark Amber
            weight=5,
            opacity=0.9,
            dash_array="8, 8",
            popup=f"<b>Shortest Path (Distance Only)</b><br>Distance: {sh_dist} km<br>⚠️ May traverse inundated corridors!",
            tooltip=f"⚠️ Shortest Path ({sh_dist} km)",
        ).add_to(m)

    # 4. Render Risk-Aware Safe Evacuation Route (Solid Vibrant Teal line)
    safe_path = route_result.get("safe_path", [])
    if len(safe_path) >= 2:
        safe_coords = [G.nodes[node]["pos"] for node in safe_path]
        sf_stats = route_result.get("safe_stats", {})
        folium.PolyLine(
            locations=safe_coords,
            color="#26648E",  # Deep Sea Blue (Sea Side Primary)
            weight=6,
            opacity=0.95,
            popup=(
                f"<b>🛡️ Safe Evacuation Route (Risk-Optimized)</b><br>"
                f"Distance: {sf_stats.get('total_distance_km', 0)} km<br>"
                f"Estimated Time: {sf_stats.get('estimated_time_mins', 0)} mins<br>"
                f"Mean Hazard: {sf_stats.get('avg_hazard_exposure', 0)*100:.1f}%"
            ),
            tooltip=f"🛡️ Safe Evacuation Route ({sf_stats.get('total_distance_km', 0)} km)",
        ).add_to(m)

    # 5. Render Node Markers
    origin_id = route_result.get("origin_node")
    dest_id = route_result.get("target_shelter")

    for node_id, data in G.nodes(data=True):
        pos = data["pos"]
        ntype = data["type"]

        if node_id == origin_id:
            folium.Marker(
                location=pos,
                icon=folium.Icon(color="red", icon="exclamation-circle", prefix="fa"),
                popup=f"<b>🚨 Evacuation Starting Origin:</b><br>{data['name']}<br>Elevation: {data['elevation']}m",
                tooltip=f"🚨 Origin: {data['name']}",
            ).add_to(m)

        elif node_id == dest_id:
            folium.Marker(
                location=pos,
                icon=folium.Icon(color="green", icon="shield-alt", prefix="fa"),
                popup=(
                    f"<b>🏕️ Target Evacuation Shelter:</b><br>{data['name']}<br>"
                    f"Elevation: {data['elevation']}m (Safe High Ground)<br>"
                    f"Available Beds: {data.get('available_beds', 'N/A')} / {data.get('capacity', 'N/A')}<br>"
                    f"Facilities: {data.get('facilities', 'Equipped')}"
                ),
                tooltip=f"🏕️ Designated Shelter: {data['name']}",
            ).add_to(m)

        elif ntype == "shelter":
            folium.Marker(
                location=pos,
                icon=folium.Icon(color="lightgreen", icon="home", prefix="fa"),
                popup=f"<b>Alternate Shelter:</b><br>{data['name']}<br>Elevation: {data['elevation']}m",
                tooltip=f"Alternate Shelter: {data['name']}",
            ).add_to(m)

        elif ntype == "origin":
            folium.Marker(
                location=pos,
                icon=folium.Icon(color="orange", icon="map-marker-alt", prefix="fa"),
                popup=f"<b>Alternate Origin:</b><br>{data['name']}",
                tooltip=f"Lowland Origin: {data['name']}",
            ).add_to(m)

        else:
            # Intermediate junction waypoint
            is_in_safe = node_id in safe_path
            folium.CircleMarker(
                location=pos,
                radius=6 if is_in_safe else 4,
                color="#26648E" if is_in_safe else "#94A3B8",
                weight=2 if is_in_safe else 1,
                fill=True,
                fill_color="#26648E" if is_in_safe else "#FFFFFF",
                fill_opacity=0.9,
                tooltip=f"Waypoint: {data['name']} ({data['elevation']}m)",
            ).add_to(m)

    # Layer control
    folium.LayerControl(position="topright", collapsed=True).add_to(m)

    return m
