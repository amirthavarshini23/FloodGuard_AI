from fastapi import APIRouter
from backend.services.ml_service import MLService
from backend.services.data_service import DataService
from backend.services.routing_service import RoutingService

router = APIRouter(tags=["Health"])

@router.get("/health")
def get_health():
    ml_svc = MLService.get_instance()
    data_svc = DataService.get_instance()
    route_svc = RoutingService.get_instance()

    return {
        "status": "healthy",
        "service": "FloodGuard AI Environmental Intelligence Engine",
        "version": "2.5.0-react",
        "dataset": {
            "loaded": True,
            "total_records": len(data_svc.df),
            "missing_values": int(data_svc.df.isnull().sum().sum()),
        },
        "model": {
            "loaded": True,
            "primary_model": ml_svc.metadata.get("primary_model_name", "Random Forest Ensemble"),
            "features_count": len(ml_svc.feature_columns),
        },
        "routing": {
            "ready": True,
            "networks_available": len(route_svc.get_networks()),
            "demonstration_mode": True,
        },
    }
