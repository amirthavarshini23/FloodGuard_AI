from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import logging
from backend.services.data_service import DataService
from backend.services.ml_service import MLService
from src.map_engine import check_geographic_readiness

logger = logging.getLogger("FloodGuard.MapAPI")
router = APIRouter(tags=["Map Cartography"])

@router.get("/map/readiness")
def get_map_readiness():
    try:
        data_svc = DataService.get_instance()
        readiness = check_geographic_readiness(data_svc.df)
        return readiness
    except Exception as e:
        logger.error(f"Error checking map readiness: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Map readiness check failed: {str(e)}")

@router.get("/map/observations")
def get_map_observations(
    limit: int = Query(800, ge=50, le=2500),
    region: Optional[str] = Query(None),
    flood_status: Optional[str] = Query(None),
    land_cover: Optional[str] = Query(None),
    soil_type: Optional[str] = Query(None),
    min_rain: Optional[float] = Query(None),
    max_rain: Optional[float] = Query(None),
    min_elev: Optional[float] = Query(None),
    max_elev: Optional[float] = Query(None),
):
    try:
        data_svc = DataService.get_instance()
        ml_svc = MLService.get_instance()

        actual_limit = limit if isinstance(limit, int) else 800
        actual_region = region if isinstance(region, str) else None
        actual_flood = flood_status if isinstance(flood_status, str) else None
        actual_lc = land_cover if isinstance(land_cover, str) else None
        actual_st = soil_type if isinstance(soil_type, str) else None
        actual_min_r = min_rain if isinstance(min_rain, (int, float)) else None
        actual_max_r = max_rain if isinstance(max_rain, (int, float)) else None
        actual_min_e = min_elev if isinstance(min_elev, (int, float)) else None
        actual_max_e = max_elev if isinstance(max_elev, (int, float)) else None

        return data_svc.get_map_observations(
            ml_service=ml_svc,
            limit=actual_limit,
            region=actual_region,
            flood_status=actual_flood,
            land_cover=actual_lc,
            soil_type=actual_st,
            min_rain=actual_min_r,
            max_rain=actual_max_r,
            min_elev=actual_min_e,
            max_elev=actual_max_e,
        )
    except Exception as e:
        logger.error(f"Error generating map observations: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate map observations: {str(e)}")
