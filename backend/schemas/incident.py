from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional


class IncidentItem(BaseModel):
    id: str
    title: str
    severity: str  # Critical, High, Moderate, Low
    location: str
    coordinates: List[float]
    probability: float
    status: str  # Active, Monitoring, Investigating, Acknowledged, Resolved
    detected_at: str
    rainfall_mm: float
    water_level_m: float
    discharge_m3s: float
    primary_driver: str
    directive: str
    is_simulated: bool = True
    acknowledged: bool = False
    notes: Optional[str] = None


class IncidentAcknowledgeRequest(BaseModel):
    incident_id: str
    status: Optional[str] = "Acknowledged"
    notes: Optional[str] = None


class IncidentListResponse(BaseModel):
    total: int
    active_count: int
    critical_count: int
    acknowledged_count: int
    incidents: List[IncidentItem]
    disclaimer: str
