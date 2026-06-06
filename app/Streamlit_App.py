# import streamlit as st
# import pandas as pd
# import matplotlib.pyplot as plt
# from datetime import timedelta

# from gemini_helper import get_health_advice, explain_aqi
# from predict import forecast_aqi

# # ----------------------------------------------------
# # LOAD DATA (cached)
# # ----------------------------------------------------
# @st.cache_data
# def load_data():
#     df = pd.read_csv("../data/processed/cleaned_data.csv")
#     df["date"] = pd.to_datetime(df["date"])
#     return df

# df = load_data()
# cities = sorted(df["area"].unique())

# # ----------------------------------------------------
# # PAGE CONFIG
# # ----------------------------------------------------
# st.set_page_config(page_title="AirGuard", layout="wide")

# st.title("🌍 AirGuard – AI Air Quality Intelligence Platform")
# st.write("Forecast AQI and explore pollution insights for Indian cities.")

# # ----------------------------------------------------
# # USER INPUT
# # ----------------------------------------------------
# col1, col2 = st.columns(2)

# with col1:
#     city = st.selectbox("Select City", cities)

# with col2:
#     date = st.date_input("Select Date")

# # ----------------------------------------------------
# # HELPER: CATEGORY COLOR
# # ----------------------------------------------------
# def get_color(category):
#     colors = {
#         "Good": "#2ecc71",
#         "Satisfactory": "#3498db",
#         "Moderate": "#f39c12",
#         "Poor": "#e74c3c",
#         "Very Poor": "#8e44ad",
#         "Severe": "#2c3e50"
#     }
#     return colors.get(category, "#7f8c8d")

# # ----------------------------------------------------
# # PREDICTION BUTTON
# # ----------------------------------------------------
# if st.button("Predict AQI"):

#     try:
#         aqi, category = forecast_aqi(city, str(date))
#     except Exception as e:
#         st.error(f"Prediction failed: {str(e)}")
#         st.stop()

#     # ----------------------------------------------------
#     # AQI DISPLAY (IMPROVED UI)
#     # ----------------------------------------------------
#     color = get_color(category)

#     st.markdown(f"""
#     <div style='padding:20px;border-radius:12px;background-color:{color};color:white;text-align:center'>
#         <h2>🌫️ AQI: {round(aqi, 2)}</h2>
#         <h3>{category}</h3>
#     </div>
#     """, unsafe_allow_html=True)

#     # ----------------------------------------------------
#     # HEALTH RISK SCORE
#     # ----------------------------------------------------
#     risk_score = min(10, aqi / 30)
#     st.metric("💀 Health Risk", f"{round(risk_score, 1)}/10")

#     # ----------------------------------------------------
#     # CONFIDENCE
#     # ----------------------------------------------------
#     confidence = "High" if aqi < 150 else "Medium"
#     st.metric("📌 Confidence", confidence)
    
#     # ----------------------------------------------------
#     # BASIC HEALTH ADVISORY
#     # ----------------------------------------------------
#     st.subheader("📋 Basic Health Advisory")

#     if aqi <= 50:
#         st.success("Air quality is good. Outdoor activities are safe.")
#     elif aqi <= 100:
#         st.info("Air quality is satisfactory.")
#     elif aqi <= 200:
#         st.warning("Sensitive groups should limit outdoor exposure.")
#     elif aqi <= 300:
#         st.warning("Avoid outdoor exercise and wear a mask.")
#     else:
#         st.error("Air quality is hazardous. Stay indoors.")

#     # ----------------------------------------------------
#     # AI HEALTH ADVICE
#     # ----------------------------------------------------
#     st.subheader("🤖 AI Health Recommendations")

#     with st.spinner("Generating AI advice..."):
#         advice = get_health_advice(aqi, category)

#     st.markdown(advice)

#     # ----------------------------------------------------
#     # AI EXPLANATION
#     # ----------------------------------------------------
#     st.subheader("🧠 Why is AQI like this?")

#     with st.spinner("Analyzing AQI..."):
#         explanation = explain_aqi(aqi, category)

#     st.info(explanation)

#     # ----------------------------------------------------
#     # 7-DAY FORECAST
#     # ----------------------------------------------------
#     st.subheader("📊 7-Day AQI Forecast")

#     with st.spinner("Generating forecast..."):
#         future_dates = pd.date_range(date, periods=7)
#         forecast_values = []

#         for d in future_dates:
#             pred, _ = forecast_aqi(city, str(d.date()))
#             forecast_values.append(pred)

#     forecast_df = pd.DataFrame({
#         "Date": future_dates,
#         "AQI": forecast_values
#     })

#     fig, ax = plt.subplots(figsize=(10, 5))

#     ax.plot(
#         forecast_df["Date"],
#         forecast_df["AQI"],
#         marker="o",
#         linewidth=2
#     )

#     # AQI zones
#     ax.axhspan(0, 50, alpha=0.15, label='Good')
#     ax.axhspan(51, 100, alpha=0.15, label='Satisfactory')
#     ax.axhspan(101, 200, alpha=0.15, label='Moderate')
#     ax.axhspan(201, 300, alpha=0.15, label='Poor')
#     ax.axhspan(301, 500, alpha=0.15, label='Severe')

#     ax.legend()
#     ax.set_title(f"7-Day AQI Forecast for {city}")
#     ax.set_xlabel("Date")
#     ax.set_ylabel("AQI")
#     ax.grid(True)

#     st.pyplot(fig)

#     # ----------------------------------------------------
#     # ALERT SYSTEM
#     # ----------------------------------------------------
#     st.subheader("🚨 AQI Alerts")

#     if max(forecast_values) > 200:
#         st.error("⚠️ AQI expected to reach unhealthy levels in coming days!")
#     elif min(forecast_values) < 100:
#         st.success("🌿 Good air quality expected in coming days!")
#     else:
#         st.info("AQI expected to remain moderate.")

#     # ----------------------------------------------------
#     # BEST DAY
#     # ----------------------------------------------------
#     best_day = forecast_df.loc[forecast_df["AQI"].idxmin()]

#     st.subheader("🌿 Best Day for Outdoor Activity")

#     col1, col2 = st.columns(2)
#     col1.metric("Best Date", best_day["Date"].strftime("%d %b %Y"))
#     col2.metric("Expected AQI", round(best_day["AQI"], 2))

#     # ----------------------------------------------------
#     # HISTORICAL TREND
#     # ----------------------------------------------------
#     st.subheader("📈 30-Day AQI Trend")

#     city_data = df[df["area"] == city].sort_values("date").tail(30)

#     fig2, ax2 = plt.subplots()
#     ax2.plot(city_data["date"], city_data["aqi_value"])
#     ax2.set_title(f"AQI Trend – {city}")
#     ax2.set_xlabel("Date")
#     ax2.set_ylabel("AQI")

#     st.pyplot(fig2)

#     # ----------------------------------------------------
#     # CITY RANKING
#     # ----------------------------------------------------
#     st.subheader("🏙️ Most Polluted Cities")

#     ranking = (
#         df.groupby("area")["aqi_value"]
#         .mean()
#         .sort_values(ascending=False)
#         .head(10)
#         .reset_index()
#     )

#     ranking.columns = ["City", "Average AQI"]
#     st.dataframe(ranking)


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from gemini_helper import get_health_advice, explain_aqi
from predict import forecast_aqi
from weather_helper import get_weather

# ----------------------------------------------------
# LOAD DATA
# ----------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("../data/processed/cleaned_data.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()
cities = sorted(df["area"].unique())

st.set_page_config(page_title="AirGuard", layout="wide")

st.title("🌍 AirGuard – AI Air Quality Intelligence Platform")
st.write("Forecast AQI and explore pollution insights for Indian cities.")

# ----------------------------------------------------
# INPUT
# ----------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    city = st.selectbox("Select City", cities)

with col2:
    date = st.date_input("Select Date")

# ----------------------------------------------------
# COLOR
# ----------------------------------------------------
def get_color(category):
    return {
        "Good": "#2ecc71",
        "Satisfactory": "#3498db",
        "Moderate": "#f39c12",
        "Poor": "#e74c3c",
        "Very Poor": "#8e44ad",
        "Severe": "#2c3e50"
    }.get(category, "#7f8c8d")

# ----------------------------------------------------
# GEMINI UI HELPERS
# ----------------------------------------------------

def clean_text(text):
    return text.replace("**", "").strip()

def display_advice_cards(text):
    sections = text.split("\n\n")

    for section in sections:
        if ":" in section:
            title, content = section.split(":", 1)

            title = clean_text(title)

            lines = [
                clean_text(line)
                for line in content.split("-")
                if line.strip() and clean_text(line) != ""
            ]

            st.markdown(f"""
            <div style="padding:12px;border-radius:10px;background:#1e1e1e;margin-bottom:10px;border-left:4px solid #4CAF50">
                <b>{title}</b>
                <ul>
                    {''.join([f"<li>{line}</li>" for line in lines])}
                </ul>
            </div>
            """, unsafe_allow_html=True)



def display_explanation(text):
    text = text.replace("**", "")

    st.markdown(f"""
    <div style="padding:15px;border-radius:10px;background:#262730;border-left:4px solid #2196F3">
        <b>🧠 AI Explanation</b>
        <p>{text}</p>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------------------------------
# BUTTON
# ----------------------------------------------------
if st.button("Predict AQI"):

    aqi, category = forecast_aqi(city, str(date))

    # ---------------- AQI CARD ----------------
    color = get_color(category)

    st.markdown(f"""
    <div style='padding:15px;border-radius:10px;background:{color};color:white;text-align:center'>
        <h3>🌫️ AQI: {round(aqi,2)}</h3>
        <h5>{category}</h5>
    </div>
    """, unsafe_allow_html=True)

    # ---------------- METRICS ----------------
    col1, col2 = st.columns(2)

    risk_score = min(10, aqi / 30)
    confidence = "High" if aqi < 150 else "Medium"

    col1.metric("💀 Risk", f"{round(risk_score,1)}/10")
    col2.metric("📌 Confidence", confidence)

    # ---------------- WEATHER ----------------
    weather = get_weather(city)

    st.subheader("🌦️ Current Weather")

    w1, w2, w3 = st.columns(3)
    w1.metric("🌡 Temp", f"{weather['temp']}°C")
    w2.metric("💧 Humidity", f"{weather['humidity']}%")
    w3.metric("🌬 Wind", f"{weather['wind']} m/s")

    # ---------------- BASIC ADVISORY ----------------
    st.subheader("📋 Basic Advisory")

    if aqi <= 50:
        st.success("Safe air quality")
    elif aqi <= 100:
        st.info("Acceptable air quality")
    elif aqi <= 200:
        st.warning("Sensitive groups caution")
    else:
        st.error("Avoid outdoor exposure")

    # ---------------- GEMINI ----------------
    st.subheader("🤖 AI Recommendations")

    advice = get_health_advice(aqi, category)
    display_advice_cards(advice)

    st.subheader("🧠 Why AQI?")
    explanation = explain_aqi(aqi, category)
    display_explanation(explanation)

    # ---------------- FORECAST ----------------
    st.subheader("📊 7-Day Forecast")

    future_dates = pd.date_range(date, periods=7)
    values = []

    for d in future_dates:
        p, _ = forecast_aqi(city, str(d.date()))
        values.append(p)

    forecast_df = pd.DataFrame({"Date": future_dates, "AQI": values})

    fig, ax = plt.subplots()
    ax.plot(forecast_df["Date"], forecast_df["AQI"], marker="o")
    ax.set_title(f"AQI Forecast – {city}")
    ax.grid(True)
    st.pyplot(fig)

    # ---------------- ALERT ----------------
    st.subheader("🚨 AQI Alerts")

    if max(values) > 200:
        st.error("⚠️ AQI may become unhealthy soon")
    elif min(values) < 100:
        st.success("🌿 Good air expected soon")
    else:
        st.info("AQI expected to remain stable")

    # ---------------- BEST DAY ----------------
    best_day = forecast_df.loc[forecast_df["AQI"].idxmin()]

    st.subheader("🌿 Best Day for Outdoor Activity")

    b1, b2 = st.columns(2)
    b1.metric("Best Date", best_day["Date"].strftime("%d %b %Y"))
    b2.metric("AQI", round(best_day["AQI"], 2))

    # ---------------- HISTORICAL TREND ----------------
    st.subheader("📈 30-Day AQI Trend")

    city_data = df[df["area"] == city].sort_values("date").tail(30)

    fig2, ax2 = plt.subplots()
    ax2.plot(city_data["date"], city_data["aqi_value"])
    ax2.set_title(f"AQI Trend – {city}")
    ax2.set_xlabel("Date")
    ax2.set_ylabel("AQI")

    st.pyplot(fig2)

    # ---------------- CITY RANKING ----------------
    st.subheader("🏙️ Most Polluted Cities")

    ranking = (
        df.groupby("area")["aqi_value"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    ranking.columns = ["City", "Average AQI"]
    st.dataframe(ranking)
