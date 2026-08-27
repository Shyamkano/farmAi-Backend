from fastapi import APIRouter, HTTPException
from schemas.profile_schema import ProfileCreate, ProfileResponse
from services.supabase_service import get_profile_by_id, upsert_profile_data

router = APIRouter(prefix="/profile", tags=["Farmer Profile"])


@router.get("/{user_id}", response_model=ProfileResponse, summary="Get Farmer Profile")
def get_profile(user_id: str):
    profile = get_profile_by_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.post("", response_model=ProfileResponse, summary="Create or Update Farmer Profile")
def upsert_profile(profile: ProfileCreate):
    return upsert_profile_data(profile.model_dump())
