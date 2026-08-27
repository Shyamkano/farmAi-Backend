from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# -----------------------------
# Profile Schemas
# -----------------------------
class ProfileBase(BaseModel):
    full_name: Optional[str] = Field(None, description="Farmer's full name")
    phone: Optional[str] = Field(None, description="Phone number")
    language: Optional[str] = Field("en", description="Language preference ('en', 'hi', 'mr')")


class ProfileCreate(ProfileBase):
    id: str = Field(..., description="Supabase auth.users UUID")


class ProfileUpdate(ProfileBase):
    pass


class ProfileResponse(ProfileBase):
    id: str
    created_at: Optional[datetime] = None


# -----------------------------
# Farm Schemas
# -----------------------------
class FarmBase(BaseModel):
    farm_name: Optional[str] = Field(None, description="Name or identifier for the farm plot")
    location_name: Optional[str] = Field(None, description="Village/City name")
    latitude: Optional[float] = Field(None, description="GPS Latitude")
    longitude: Optional[float] = Field(None, description="GPS Longitude")
    soil_type: Optional[str] = Field(None, description="Soil type (e.g. Clay, Sandy, Loamy, Black)")
    water_availability: Optional[str] = Field(None, description="Water source/availability (e.g. Canal, Borewell, Rainfed)")
    land_area: Optional[float] = Field(None, description="Land area in acres/hectares")
    season: Optional[str] = Field(None, description="Current cropping season (e.g. Kharif, Rabi, Zaid)")


class FarmCreate(FarmBase):
    user_id: str = Field(..., description="Owner user UUID")


class FarmUpdate(FarmBase):
    pass


class FarmResponse(FarmBase):
    id: int
    user_id: str
    created_at: Optional[datetime] = None
