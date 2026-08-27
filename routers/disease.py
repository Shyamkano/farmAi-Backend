from fastapi import APIRouter, UploadFile, File, HTTPException
from schemas.disease_schema import DiseaseResponse
from services.disease_service import predict_disease_keras, predict_disease_tflite

router = APIRouter(prefix="/detect", tags=["Disease Detection"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/webp"}


def _validate_image(file: UploadFile):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.content_type}. Use JPEG or PNG."
        )


@router.post("", response_model=DiseaseResponse, summary="Detect disease (Keras, full model)")
async def detect_disease(image: UploadFile = File(..., description="Crop leaf image (JPEG/PNG)")):
    """
    Detect crop disease from a leaf image using the full Keras CNN model.
    Best accuracy — requires the server to have TensorFlow installed.
    """
    _validate_image(image)
    image_bytes = await image.read()

    try:
        result = predict_disease_keras(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

    return result


@router.post("/lite", response_model=DiseaseResponse, summary="Detect disease (TFLite, offline-ready)")
async def detect_disease_lite(image: UploadFile = File(..., description="Crop leaf image (JPEG/PNG)")):
    """
    Detect crop disease using the lightweight TFLite model.
    Offline-friendly — can be bundled directly into a mobile app.
    Same classes, smaller file size, faster inference.
    """
    _validate_image(image)
    image_bytes = await image.read()

    try:
        result = predict_disease_tflite(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TFLite prediction failed: {str(e)}")

    return result
