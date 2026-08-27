"""
FARM — FastAPI Backend
Serves crop recommendation, disease detection, Groq AI Agronomist, and Supabase integration.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.crop import router as crop_router
from routers.disease import router as disease_router
from routers.chat import router as chat_router
from routers.profile import router as profile_router
from routers.farm import router as farm_router
from routers.ivr import router as ivr_router


# -----------------------------
# App
# -----------------------------

app = FastAPI(
    title="FARM API",
    description=(
        "Farmer Assistance & Recommendation Manager\n\n"
        "**Features:**\n"
        "- 🌱 Crop Recommendation (Random Forest + Open-Meteo Weather)\n"
        "- 🍃 Disease Detection (CNN Keras + TFLite offline model)\n"
        "- 🤖 AI Agronomist Chat (Groq Llama 3 70B multilingual)\n"
        "- 🗄️ Farm & Profile Management (Supabase PostgreSQL)\n"
    ),
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# -----------------------------
# CORS
# -----------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Routers
# -----------------------------

app.include_router(crop_router)
app.include_router(disease_router)
app.include_router(chat_router)
app.include_router(profile_router)
app.include_router(farm_router)
app.include_router(ivr_router)


# -----------------------------
# Health check
# -----------------------------

@app.get("/", tags=["Health"])
def root():
    return {
        "status": "ok",
        "service": "FARM API",
        "version": "1.1.0",
        "endpoints": {
            "crop_recommend": "POST /recommend",
            "whatif":         "POST /recommend/whatif",
            "disease_keras":  "POST /detect",
            "disease_tflite": "POST /detect/lite",
            "chat":           "POST /ask",
            "chat_voice":     "POST /ask/voice",
            "transcribe":     "POST /ask/transcribe",
            "ivr_incoming":   "POST /ivr/incoming",
            "ivr_response":   "POST /ivr/handle-response",
            "profile":        "GET/POST /profile",
            "farms":          "GET/POST /farms",
            "docs":           "GET /docs",
        }
    }
