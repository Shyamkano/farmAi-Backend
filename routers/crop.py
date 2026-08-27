from fastapi import APIRouter, HTTPException
from schemas.crop_schema import CropInput, WhatIfInput, CropRecommendResponse, WhatIfResponse
from services.crop_service import predict_crop
from services.weather_service import get_weather_data

router = APIRouter(prefix="/recommend", tags=["Crop Recommendation"])


def _resolve_weather(data: CropInput) -> dict:
    temp = data.temperature
    hum = data.humidity
    rain = data.rainfall

    if temp is None or hum is None or rain is None:
        if data.latitude is None or data.longitude is None:
            raise HTTPException(
                status_code=400,
                detail="Must provide either (temperature, humidity, rainfall) OR (latitude, longitude)"
            )
        weather = get_weather_data(data.latitude, data.longitude)
        temp = temp if temp is not None else weather["temperature"]
        hum = hum if hum is not None else weather["humidity"]
        rain = rain if rain is not None else weather["rainfall"]

    return {"temp": temp, "hum": hum, "rain": rain}


@router.post("", response_model=CropRecommendResponse, summary="Get crop recommendation")
def recommend_crop(data: CropInput):
    """
    Predict the best crop to grow based on soil and climate data.
    Returns the top recommended crop and top-3 with probabilities.
    """
    weather = _resolve_weather(data)
    
    result = predict_crop(
        n=data.N,
        p=data.P,
        k=data.K,
        temperature=weather["temp"],
        humidity=weather["hum"],
        ph=data.ph,
        rainfall=weather["rain"],
    )
    return result


@router.post("/whatif", response_model=WhatIfResponse, summary="What-If simulation")
def whatif(data: WhatIfInput):
    """
    Compare crop recommendations between two different soil/climate scenarios.
    Useful for 'what if water supply drops?' type simulations.
    """
    base_weather = _resolve_weather(data.base)
    mod_weather = _resolve_weather(data.modified)
    
    base = predict_crop(
        n=data.base.N, p=data.base.P, k=data.base.K,
        temperature=base_weather["temp"], humidity=base_weather["hum"],
        ph=data.base.ph, rainfall=base_weather["rain"],
    )
    modified = predict_crop(
        n=data.modified.N, p=data.modified.P, k=data.modified.K,
        temperature=mod_weather["temp"], humidity=mod_weather["hum"],
        ph=data.modified.ph, rainfall=mod_weather["rain"],
    )

    return {
        "base_recommended":     base["recommended_crop"],
        "base_top_3":           base["top_3"],
        "modified_recommended": modified["recommended_crop"],
        "modified_top_3":       modified["top_3"],
        "changed":              base["recommended_crop"] != modified["recommended_crop"],
    }
