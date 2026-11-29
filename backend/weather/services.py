import json
from urllib.parse import urlencode
from urllib.request import urlopen

from django.core.cache import cache

API_URL = "https://api.open-meteo.com/v1/forecast"
CACHE_SECONDS = 3 * 60 * 60


def fetch_json(url):
    with urlopen(url, timeout=5) as response:
        return json.load(response)


def get_forecast(latitude, longitude, day):
    key = f"weather:{float(latitude):.2f}:{float(longitude):.2f}:{day.isoformat()}"
    cached = cache.get(key)
    if cached is not None:
        return cached
    params = {
        "latitude": float(latitude),
        "longitude": float(longitude),
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
        "timezone": "auto",
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
    }
    try:
        data = fetch_json(f"{API_URL}?{urlencode(params)}")
        daily = data["daily"]
        result = {
            "date": day.isoformat(),
            "temp_max": daily["temperature_2m_max"][0],
            "temp_min": daily["temperature_2m_min"][0],
            "precipitation": daily["precipitation_sum"][0],
            "weather_code": daily["weathercode"][0],
        }
    except (OSError, ValueError, KeyError, IndexError):
        return None
    cache.set(key, result, CACHE_SECONDS)
    return result