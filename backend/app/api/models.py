"""
Pydantic Models for API Request/Response
"""

from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class Location(BaseModel):
    lat: float
    lon: float

class FieldInfo(BaseModel):
    field_id: str
    location: Location
    area_hectares: float

class PestDetectionResult(BaseModel):
    field_id: str
    pest_area_ratio: float
    num_hotspots: int
    overall_severity: float
    hotspots: List[Dict]
    timestamp: str

class RiskPrediction(BaseModel):
    risk_score: float
    risk_level: str

class ForecastResult(BaseModel):
    field_id: str
    location: Location
    current_pest_severity: float
    predictions: Dict[str, RiskPrediction]
    timestamp: str

class FieldListResponse(BaseModel):
    total_fields: int
    fields: List[FieldInfo]

class HealthCheckResponse(BaseModel):
    status: str
    timestamp: str
    models_loaded: bool
    version: str