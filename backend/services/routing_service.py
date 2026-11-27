import sys
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from typing import Dict, Any, List, Optional, Tuple
from src.route_optimizer import (
    EVACUATION_NETWORKS,
    build_network_graph,
    compute_evacuation_routes,
    inspect_road_data_availability,
)


class RoutingService:
    _instance = None

    def __init__(self):
        self.road_audit = inspect_road_data_availability()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = RoutingService()
        return cls._instance

    def get_networks(self) -> List[Dict[str, Any]]:
        """
        Returns list of all available network topologies with metadata.
        """
        networks = []
        for key, net in EVACUATION_NETWORKS.items():
            nodes_dict = {}
            for n_id, n_data in net["nodes"].items():
                nodes_dict[n_id] = {
                    "id": n_id,
                    "name": n_data["name"],
                    "pos": list(n_data["pos"]),
                    "elevation": n_data["elevation"],
                    "type": n_data["type"],
                    "population": n_data.get("population"),
                    "capacity": n_data.get("capacity"),
                    "available_beds": n_data.get("available_beds"),
                    "facilities": n_data.get("facilities"),
                }

            edges_list = []
            for u, v, attr in net["edges"]:
                edges_list.append({
                    "u": u,
                    "v": v,
                    "distance": attr["dist"],
                    "base_hazard": attr["base_hazard"],
                    "road_name": attr.get("road", f"{u}-{v}"),
                    "is_bridge": attr.get("bridge", False),
                })

            networks.append({
                "key": key,
                "name": key.split(" [")[0],
                "center": net["center"],
                "zoom": net["zoom"],
                "description": net["description"],
                "nodes": nodes_dict,
                "edges": edges_list,
                "hazard_zones": net.get("hazard_zones", []),
            })
        return networks

    def optimize_route(
        self,
        network_key: str,
        origin_node: str,
        target_shelter: Optional[str] = None,
        algorithm: str = "dijkstra",
        risk_weight: float = 0.65,
        surge_multiplier: float = 1.1,
        road_cutoff: float = 0.85,
        blocked_edges: Optional[List[List[str]]] = None,
    ) -> Dict[str, Any]:
        """
        Executes NetworkX Dijkstra or A* graph search to compute shortest and risk-aware evacuation paths.
        """
        if network_key not in EVACUATION_NETWORKS:
            raise ValueError(f"Unknown network key: {network_key}")

        parsed_blocked = []
        if blocked_edges:
            for pair in blocked_edges:
                if len(pair) == 2:
                    parsed_blocked.append((pair[0], pair[1]))

        # Build network graph
        G = build_network_graph(
            network_key=network_key,
            flood_severity_factor=surge_multiplier,
            risk_weight=risk_weight,
            risk_power=1.8,
            max_hazard_cutoff=road_cutoff,
            manually_blocked_edges=parsed_blocked,
        )

        algo_code = "astar" if "a*" in algorithm.lower() or "astar" in algorithm.lower() else "dijkstra"

        # Compute routes
        route_out = compute_evacuation_routes(
            G=G,
            origin_node=origin_node,
            target_shelter=target_shelter,
            algorithm=algo_code,
            risk_weight=risk_weight,
        )

        net = EVACUATION_NETWORKS[network_key]
        all_nodes = net["nodes"]

        # Clean segments formatting
        def format_stats(stats_dict):
            if not stats_dict:
                return {
                    "total_distance_km": 0.0,
                    "cumulative_risk_cost": 0.0,
                    "total_norm_cost": 0.0,
                    "avg_hazard_exposure": 0.0,
                    "max_hazard_exposure": 0.0,
                    "flooded_segments_km": 0.0,
                    "estimated_time_mins": 0.0,
                    "segments": [],
                }
            segments = []
            for seg in stats_dict.get("segments", []):
                segments.append({
                    "step": seg.get("step", 0),
                    "from_node": seg.get("from_node", ""),
                    "to_node": seg.get("to_node", ""),
                    "road_name": seg.get("road_name", ""),
                    "is_bridge": bool(seg.get("is_bridge", False)),
                    "distance_km": float(seg.get("distance_km", 0.0)),
                    "hazard_level": float(seg.get("hazard_level", 0.0)),
                    "status": seg.get("status", "Passable"),
                })
            return {
                "total_distance_km": float(stats_dict.get("total_distance_km", 0.0)),
                "cumulative_risk_cost": float(stats_dict.get("cumulative_risk_cost", 0.0)),
                "total_norm_cost": float(stats_dict.get("total_norm_cost", 0.0)),
                "avg_hazard_exposure": float(stats_dict.get("avg_hazard_exposure", 0.0)),
                "max_hazard_exposure": float(stats_dict.get("max_hazard_exposure", 0.0)),
                "flooded_segments_km": float(stats_dict.get("flooded_segments_km", 0.0)),
                "estimated_time_mins": float(stats_dict.get("estimated_time_mins", 0.0)),
                "segments": segments,
            }

        return {
            "has_valid_routes": route_out["has_valid_routes"],
            "algorithm_used": route_out.get("algorithm_used", algo_code.upper()),
            "network_key": network_key,
            "origin_node": origin_node,
            "target_shelter": route_out.get("shelter_info", {}).get("id", target_shelter or ""),
            "shortest_route": route_out.get("shortest_route", []),
            "safe_route": route_out.get("safe_route", []),
            "shortest_stats": format_stats(route_out.get("shortest_stats")),
            "safe_stats": format_stats(route_out.get("safe_stats")),
            "detour_distance_km": float(route_out.get("detour_distance_km", 0.0)),
            "hazard_reduction_pct": float(route_out.get("hazard_reduction_pct", 0.0)),
            "explanation": route_out.get("explanation", ""),
            "shelter_info": route_out.get("shelter_info", {}),
            "origin_info": route_out.get("origin_info", {}),
            "active_blocked_edges": [list(e) for e in parsed_blocked],
            "demonstration_mode": True,
            "safety_disclaimer": self.road_audit.get("disclaimer", ""),
        }
