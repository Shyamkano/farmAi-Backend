from pydantic import BaseModel
from typing import Optional


# -----------------------------
# Response
# -----------------------------

class DiseaseResponse(BaseModel):
    disease: str
    confidence: float
    confidence_pct: str
    engine: str                    # "keras" or "tflite"
    all_classes: Optional[dict] = None
