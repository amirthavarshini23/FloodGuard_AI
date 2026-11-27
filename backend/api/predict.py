from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from backend.services.ml_service import MLService
from backend.schemas.predict import (
    PredictResponse,
    SimulateScenarioRequest,
    SimulateScenarioResponse,
)

router = APIRouter(tags=["Prediction & Simulation"])

@router.get("/predict/schema")
def get_predict_schema():
    ml_svc = MLService.get_instance()
    return ml_svc.get_feature_metadata()

@router.get("/predict/presets")
def get_predict_presets():
    ml_svc = MLService.get_instance()
    return ml_svc.get_presets()

@router.post("/predict")
def execute_prediction(payload: Dict[str, Any]):
    try:
        ml_svc = MLService.get_instance()
        result = ml_svc.predict(payload)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@router.post("/simulate/scenario")
def simulate_scenario(payload: SimulateScenarioRequest):
    try:
        ml_svc = MLService.get_instance()
        result = ml_svc.simulate_scenario(payload.baseline_features, payload.modified_features)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Simulation error: {str(e)}")
