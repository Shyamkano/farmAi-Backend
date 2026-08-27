from fastapi import APIRouter, HTTPException
from typing import List
from schemas.profile_schema import FarmCreate, FarmResponse
from services.supabase_service import get_farms_by_user, create_farm_data, get_farm_by_id

router = APIRouter(prefix="/farms", tags=["Farms"])


@router.get("/user/{user_id}", response_model=List[FarmResponse], summary="List all farms for a farmer")
def list_farms(user_id: str):
    return get_farms_by_user(user_id)


@router.post("", response_model=FarmResponse, summary="Create a new farm plot")
def create_farm(farm: FarmCreate):
    return create_farm_data(farm.model_dump())


@router.get("/{farm_id}", response_model=FarmResponse, summary="Get details of a specific farm")
def get_farm(farm_id: int):
    farm = get_farm_by_id(farm_id)
    if not farm:
        raise HTTPException(status_code=404, detail="Farm not found")
    return farm
