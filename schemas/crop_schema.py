from pydantic import BaseModel, Field
from typing import List, Optional


# -----------------------------
# Request
# -----------------------------

class CropInput(BaseModel):
    N: float = Field(..., ge=0, description="Nitrogen content in soil (kg/ha)")
    P: float = Field(..., ge=0, description="Phosphorous content in soil (kg/ha)")
    K: float = Field(..., ge=0, description="Potassium content in soil (kg/ha)")
    ph: float = Field(..., ge=0, le=14, description="Soil pH value")
    
    # Location (if provided, we fetch weather automatically)
    latitude: Optional[float] = Field(None, description="Latitude of the farm")
    longitude: Optional[float] = Field(None, description="Longitude of the farm")

    # Weather (if location is NOT provided, user MUST provide these)
    temperature: Optional[float] = Field(None, description="Temperature in Celsius")
    humidity: Optional[float] = Field(None, ge=0, le=100, description="Relative humidity (%)")
    rainfall: Optional[float] = Field(None, ge=0, description="Rainfall in mm")


class WhatIfInput(BaseModel):
    base: CropInput
    modified: CropInput


# -----------------------------
# Response
# -----------------------------

class CropResult(BaseModel):
    crop: str
    probability: float
    percentage: str


class CropRecommendResponse(BaseModel):
    recommended_crop: str
    top_3: List[CropResult]


class WhatIfResponse(BaseModel):
    base_recommended: str
    base_top_3: List[CropResult]
    modified_recommended: str
    modified_top_3: List[CropResult]
    changed: bool
