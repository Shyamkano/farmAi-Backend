import os
from supabase import create_client, Client
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

_supabase_client: Client = None


def get_supabase() -> Client:
    global _supabase_client
    if _supabase_client is not None:
        return _supabase_client

    if not SUPABASE_URL or not SUPABASE_KEY or "your_supabase" in SUPABASE_URL:
        raise HTTPException(
            status_code=500,
            detail="Supabase credentials (SUPABASE_URL, SUPABASE_KEY) are missing or default in Backend/.env"
        )
    _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _supabase_client


# -----------------------------
# Profile CRUD
# -----------------------------
def get_profile_by_id(user_id: str):
    client = get_supabase()
    res = client.table("profiles").select("*").eq("id", user_id).execute()
    return res.data[0] if res.data else None


def upsert_profile_data(profile_data: dict):
    client = get_supabase()
    res = client.table("profiles").upsert(profile_data).execute()
    if not res.data:
        raise HTTPException(status_code=500, detail="Failed to save profile to Supabase")
    return res.data[0]


# -----------------------------
# Farm CRUD
# -----------------------------
def get_farms_by_user(user_id: str):
    client = get_supabase()
    res = client.table("farms").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
    return res.data or []


def create_farm_data(farm_data: dict):
    client = get_supabase()
    res = client.table("farms").insert(farm_data).execute()
    if not res.data:
        raise HTTPException(status_code=500, detail="Failed to create farm in Supabase")
    return res.data[0]


def get_farm_by_id(farm_id: int):
    client = get_supabase()
    res = client.table("farms").select("*").eq("id", farm_id).execute()
    return res.data[0] if res.data else None


# -----------------------------
# History Logging Helpers
# -----------------------------
def save_chat_record(user_id: str, message: str, response: str, language: str = "en"):
    client = get_supabase()
    return client.table("chat_history").insert({
        "user_id": user_id,
        "message": message,
        "response": response,
        "language": language
    }).execute()


def save_crop_recommendation(user_id: str, farm_id: int, recommended_crop: str, recommendations: dict, input_data: dict):
    client = get_supabase()
    return client.table("crop_recommendations").insert({
        "user_id": user_id,
        "farm_id": farm_id,
        "recommended_crop": recommended_crop,
        "recommendations": recommendations,
        "input_data": input_data
    }).execute()


def save_disease_scan(user_id: str, farm_id: int, crop: str, disease: str, confidence: float, image_url: str = None):
    client = get_supabase()
    return client.table("disease_scans").insert({
        "user_id": user_id,
        "farm_id": farm_id,
        "crop": crop,
        "disease": disease,
        "confidence": confidence,
        "image_url": image_url
    }).execute()
