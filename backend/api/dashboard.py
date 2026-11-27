from fastapi import APIRouter
from backend.services.data_service import DataService
from backend.services.ml_service import MLService

router = APIRouter(tags=["Dashboard"])

@router.get("/dashboard")
def get_dashboard_summary():
    data_svc = DataService.get_instance()
    ml_svc = MLService.get_instance()
    return data_svc.get_dashboard_summary(ml_svc)
