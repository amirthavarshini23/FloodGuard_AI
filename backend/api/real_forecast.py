"""
FloodGuard AI - Real Telemetry Water-Level Forecasting Endpoints
Exposes API routes for real Tamil Nadu hydrometric stations, historical telemetry,
6-hour ahead forecasting, and model evaluation benchmarks.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from backend.services.real_forecast_service import RealForecastService

router = APIRouter(prefix="/real-forecast", tags=["Real Telemetry Forecasting"])


@router.get("/stations", response_model=List[Dict[str, Any]])
def get_real_stations():
    """Retrieve all available Tamil Nadu real telemetry river stations with coordinates and metadata."""
    try:
        svc = RealForecastService.get_instance()
        return svc.get_stations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stations: {str(e)}")


@router.get("/history")
def get_station_history(
    station: str = Query(..., description="Hydrometric station name, e.g. 'Kamuthi Bridge'"),
    hours: int = Query(168, ge=12, le=720, description="Duration of historical observations in hours"),
):
    """Retrieve recent continuous hourly telemetry observations for the given station."""
    try:
        svc = RealForecastService.get_instance()
        res = svc.get_station_history(station_name=station, hours=hours)
        if "error" in res:
            raise HTTPException(status_code=404, detail=res["error"])
        return res
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")


@router.get("/predict")
def forecast_river_stage(
    station: str = Query(..., description="Hydrometric station name, e.g. 'Kamuthi Bridge'"),
):
    """Generate 6-hour ahead river water-level forecast using calibrated ML models and persistence benchmark."""
    try:
        svc = RealForecastService.get_instance()
        res = svc.forecast_stage(station_name=station)
        if "error" in res:
            raise HTTPException(status_code=404, detail=res["error"])
        return res
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate forecast: {str(e)}")


@router.get("/metrics")
def get_evaluation_metrics():
    """Retrieve the out-of-sample chronological evaluation report comparing persistence to ML algorithms."""
    try:
        svc = RealForecastService.get_instance()
        return svc.get_metrics_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load metrics: {str(e)}")
