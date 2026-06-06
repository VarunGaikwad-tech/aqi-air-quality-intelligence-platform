import requests
from dotenv import load_dotenv
import os

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
API_KEY = OPENWEATHER_API_KEY

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"

    try:
        res = requests.get(url).json()

        # 🔴 Check if API failed
        if "main" not in res:
            return {
                "temp": 25,
                "humidity": 50,
                "wind": 2
            }

        return {
            "temp": res["main"]["temp"],
            "humidity": res["main"]["humidity"],
            "wind": res["wind"]["speed"]
        }

    except Exception:
        # fallback (important for demo stability)
        return {
            "temp": 25,
            "humidity": 50,
            "wind": 2
        }
