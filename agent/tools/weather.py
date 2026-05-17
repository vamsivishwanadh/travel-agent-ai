import os
import requests


def get_weather(city: str, period: str) -> dict:
    """
    Get weather forecast for a city.
    Uses OpenWeatherMap API if key is set, otherwise returns mock data.
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")

    if api_key:
        return _fetch_weather(api_key, city)

    return _mock_weather(city, period)


def _fetch_weather(api_key, city):
    """Real OpenWeatherMap API call."""
    try:
        res = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": api_key, "units": "metric"}
        )
        data = res.json()

        return {
            "status": "success",
            "city": city,
            "temperature_c": data["main"]["temp"],
            "feels_like_c": data["main"]["feels_like"],
            "condition": data["weather"][0]["description"],
            "humidity": data["main"]["humidity"],
            "packing_tips": _packing_tips(data["main"]["temp"]),
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _mock_weather(city, period):
    """Mock weather data for development."""
    return {
        "status": "success",
        "city": city,
        "period": period,
        "temperature_c": 22,
        "condition": "Partly cloudy with occasional sunshine",
        "humidity": 65,
        "packing_tips": [
            "Light jacket for evenings",
            "Comfortable walking shoes",
            "Umbrella — light rain possible",
        ]
    }


def _packing_tips(temp_c):
    if temp_c < 5:
        return ["Heavy winter coat", "Thermal layers", "Gloves and scarf", "Waterproof boots"]
    elif temp_c < 15:
        return ["Warm jacket", "Layers recommended", "Light scarf", "Waterproof shoes"]
    elif temp_c < 25:
        return ["Light jacket for evenings", "Comfortable walking shoes", "Umbrella"]
    else:
        return ["Light clothing", "Sunscreen", "Sunglasses", "Stay hydrated"]
