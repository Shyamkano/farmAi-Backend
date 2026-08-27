import urllib.request
import json
from fastapi import HTTPException


def get_weather_data(lat: float, lon: float) -> dict:
    """
    Fetch current temperature, humidity, and rainfall from Open-Meteo API.
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,precipitation"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'FARM-App/1.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
        current = data.get("current", {})
        
        temperature = current.get("temperature_2m")
        humidity = current.get("relative_humidity_2m")
        rainfall = current.get("precipitation")
        
        if temperature is None or humidity is None or rainfall is None:
            raise HTTPException(status_code=500, detail="Weather data missing from Open-Meteo response")
            
        return {
            "temperature": temperature,
            "humidity": humidity,
            "rainfall": rainfall
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")
