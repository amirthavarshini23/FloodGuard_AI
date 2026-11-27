from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional, Tuple


class RouteOptimizeRequest(BaseModel):
    network_key: str = Field(..., description="Key of the selected network topology")
    origin_node: str = Field(..., description="Origin node identifier")
    target_shelter: Optional[str] = Field(None, description="Optional target shelter node identifier")
    algorithm: str = Field("dijkstra", description="'dijkstra' or 'astar'")
    risk_weight: float = Field(0.65, ge=0.0, le=1.0, description="λ trade-off factor between distance and risk")
    surge_multiplier: float = Field(1.1, ge=0.5, le=3.0, description="River flood severity surge multiplier")
    road_cutoff: float = Field(0.85, ge=0.5, le=1.0, description="Hazard cutoff above which roads are closed")
    blocked_edges: List[List[str]] = Field(default_factory=list, description="List of [u, v] pairs marked closed")


class RouteSegment(BaseModel):
    step: int
    from_node: str
    to_node: str
    road_name: str
    is_bridge: bool
    distance_km: float
    hazard_level: float
    status: str


class RouteStats(BaseModel):
    total_distance_km: float
    cumulative_risk_cost: float
    total_norm_cost: float
    avg_hazard_exposure: float
    max_hazard_exposure: float
    flooded_segments_km: float
    estimated_time_mins: float
    segments: List[RouteSegment]


class RouteOptimizeResponse(BaseModel):
    has_valid_routes: bool
    algorithm_used: str
    network_key: str
    origin_node: str
    target_shelter: str
    shortest_route: List[str]
    safe_route: List[str]
    shortest_stats: RouteStats
    safe_stats: RouteStats
    detour_distance_km: float
    hazard_reduction_pct: float
    explanation: str
    shelter_info: Dict[str, Any]
    origin_info: Dict[str, Any]
    active_blocked_edges: List[List[str]]
    demonstration_mode: bool
    safety_disclaimer: str


class NetworkMetadata(BaseModel):
    key: str
    name: str
    center: List[float]
    zoom: int
    description: str
    nodes: Dict[str, Any]
    edges: List[Any]
    hazard_zones: List[Any]
