from fastapi import APIRouter
from backend.services.ml_service import MLService

router = APIRouter(tags=["Model Performance"])

@router.get("/model/metrics")
def get_model_metrics():
    ml_svc = MLService.get_instance()
    return ml_svc.get_benchmarks()

@router.get("/model/feature-importance")
def get_feature_importance():
    ml_svc = MLService.get_instance()
    bench = ml_svc.get_benchmarks()
    fi = bench.get("feature_importance", {})
    return [
        {"feature": k, "gini_score": round(float(v), 4), "percentage": round(float(v) * 100, 2)}
        for k, v in fi.items()
    ]
