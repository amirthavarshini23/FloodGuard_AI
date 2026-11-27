from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from backend.services.incident_service import IncidentService
from backend.schemas.incident import IncidentAcknowledgeRequest

router = APIRouter(tags=["Incident & Response Center"])

@router.get("/incidents")
def get_incidents(
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    inc_svc = IncidentService.get_instance()
    return inc_svc.get_incidents(severity=severity, status=status, search=search)

@router.post("/incidents/acknowledge")
def acknowledge_incident(payload: IncidentAcknowledgeRequest):
    inc_svc = IncidentService.get_instance()
    updated = inc_svc.acknowledge_incident(
        incident_id=payload.incident_id,
        new_status=payload.status or "Acknowledged",
        notes=payload.notes,
    )
    if not updated:
        raise HTTPException(status_code=404, detail=f"Incident '{payload.incident_id}' not found.")
    return updated
