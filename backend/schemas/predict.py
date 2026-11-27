from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class FeatureInput(BaseModel):
    Latitude: float = Field(10.90, ge=8.0, le=14.0, description="Station Latitude (°N)")
    Longitude: float = Field(78.36, ge=76.0, le=81.0, description="Station Longitude (°E)")
    Rainfall_mm: float = Field(120.0, ge=0.0, le=500.0, alias="Rainfall (mm)", description="24h Precipitation (mm)")
    Temperature_C: float = Field(30.0, ge=10.0, le=50.0, alias="Temperature (°C)", description="Ambient Temperature (°C)")
    Humidity_pct: float = Field(75.0, ge=10.0, le=100.0, alias="Humidity (%)", description="Relative Humidity (%)")
    Discharge_m3s: float = Field(1200.0, ge=0.0, le=10000.0, alias="River Discharge (m³/s)", description="River Discharge (m³/s)")
    Water_Level_m: float = Field(4.5, ge=0.0, le=25.0, alias="Water Level (m)", description="River Water Stage (m)")
    Elevation_m: float = Field(120.0, ge=0.0, le=3000.0, alias="Elevation (m)", description="Terrain Elevation (m)")
    Land_Cover: str = Field("Agricultural", description="Land cover classification")
    Soil_Type: str = Field("Clay", description="Soil composition type")
    Population_Density: float = Field(3500.0, ge=10.0, le=35000.0, alias="Population Density", description="Population density per km²")
    Infrastructure: int = Field(0, ge=0, le=1, description="1 if flood infrastructure present, else 0")
    Historical_Floods: int = Field(1, ge=0, le=10, alias="Historical Floods", description="Count of historical floods documented")

    class Config:
        populate_by_name = True


class FactorContribution(BaseModel):
    feature: str
    impact_score: float
    direction: str
    raw_value: str


class Advisories(BaseModel):
    alert_status: str
    evacuation_directive: str
    infrastructure_actions: List[str]
    field_directives: List[str]


class PredictResponse(BaseModel):
    flood_probability: float
    percentage: float
    predicted_class: int
    risk_tier: str
    risk_color: str
    factor_contributions: List[FactorContribution]
    advisories: Advisories
    input_features: Dict[str, Any]
    inference_id: str


class PresetItem(BaseModel):
    name: str
    description: str
    features: Dict[str, Any]


class SimulateScenarioRequest(BaseModel):
    baseline_features: Dict[str, Any]
    modified_features: Dict[str, Any]


class SimulateScenarioResponse(BaseModel):
    baseline: PredictResponse
    modified: PredictResponse
    probability_delta: float
    risk_tier_changed: bool
    summary: str
    feature_deltas: Dict[str, Any]
