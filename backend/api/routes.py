from fastapi import APIRouter, HTTPException
from backend.services.routing_service import RoutingService
from backend.schemas.route import RouteOptimizeRequest

router = APIRouter(tags=["Evacuation Routes"])

@router.get("/routes/networks")
def get_available_networks():
    route_svc = RoutingService.get_instance()
    return route_svc.get_networks()

@router.post("/routes/optimize")
def optimize_evacuation_route(payload: RouteOptimizeRequest):
    try:
        route_svc = RoutingService.get_instance()
        result = route_svc.optimize_route(
            network_key=payload.network_key,
            origin_node=payload.origin_node,
            target_shelter=payload.target_shelter,
            algorithm=payload.algorithm,
            risk_weight=payload.risk_weight,
            surge_multiplier=payload.surge_multiplier,
            road_cutoff=payload.road_cutoff,
            blocked_edges=payload.blocked_edges,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Routing error: {str(e)}")
