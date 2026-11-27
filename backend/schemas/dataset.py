from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional


class ObservationRecord(BaseModel):
    id: int
    latitude: float
    longitude: float
    rainfall: float
    temperature: float
    humidity: float
    discharge: float
    water_level: float
    elevation: float
    land_cover: str
    soil_type: str
    population_density: float
    infrastructure: int
    historical_floods: int
    flood_occurred: int
    region: str
    predicted_probability: Optional[float] = None
    predicted_tier: Optional[str] = None


class DatasetMetadata(BaseModel):
    total_records: int
    columns: List[str]
    numerical_columns: List[str]
    categorical_columns: List[str]
    missing_values_total: int
    flood_occurrence_count: int
    flood_occurrence_rate: float
    geographic_coverage: Dict[str, Any]
    regions: List[str]
    land_cover_options: List[str]
    soil_type_options: List[str]
    feature_bounds: Dict[str, Any]


class PaginatedRecords(BaseModel):
    total: int
    page: int
    page_size: int
    records: List[Dict[str, Any]]
