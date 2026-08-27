import os
import joblib
import pandas as pd
from typing import List

# -----------------------------
# Load model once at startup
# -----------------------------

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "crop_recommendation.pkl")

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model


# -----------------------------
# Prediction helper
# -----------------------------

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def predict_crop(n, p, k, temperature, humidity, ph, rainfall) -> dict:
    """
    Run crop recommendation and return top-3 results.
    """
    model = _get_model()

    df = pd.DataFrame([{
        "N": n, "P": p, "K": k,
        "temperature": temperature,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall,
    }])

    recommended = model.predict(df)[0]
    probabilities = model.predict_proba(df)[0]
    classes = model.classes_

    results = sorted(
        zip(classes, probabilities),
        key=lambda x: x[1],
        reverse=True
    )

    top_3 = [
        {
            "crop": crop,
            "probability": round(float(prob), 4),
            "percentage": f"{prob * 100:.2f}%",
        }
        for crop, prob in results[:3]
    ]

    return {
        "recommended_crop": recommended,
        "top_3": top_3,
    }
