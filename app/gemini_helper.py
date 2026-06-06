import google.generativeai as genai

# Secure API key
genai.configure(api_key="AIzaSyDR_3M6lEaKFRxURwnUe8YMuGO1VuUyfAo")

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
