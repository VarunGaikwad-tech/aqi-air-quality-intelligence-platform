import google.generativeai as genai
from dotenv import load_dotenv
import os

# Secure API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Model
model = genai.GenerativeModel("gemini-3.1-flash-lite-preview")

def get_health_advice(aqi, category):
    prompt = f"""
    AQI is {aqi} ({category}).
    IMPORTANT:
    - Do NOT use markdown (** or *)
    - Use plain text only
    
    Give structured output like:

    Children:
    - point 1
    - point 2

    Adults:
    - point 1
    - point 2

    Elderly:
    - point 1
    - point 2

    Keep it short.
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception:
        return "Unable to fetch AI health advice right now."


def explain_aqi(aqi, category):
    prompt = f"""
    AQI is {aqi} ({category}).

    Explain in simple terms:
    - Why AQI might be at this level
    - What factors affect it (traffic, weather, pollution)

    Keep it short and easy to understand.
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception:
        return "Unable to generate AQI explanation right now."
