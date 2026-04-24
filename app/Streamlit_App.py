import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import timedelta

from predict import forecast_aqi

# Load dataset
df = pd.read_csv("../data/processed/cleaned_data.csv")
df["date"] = pd.to_datetime(df["date"])

cities = sorted(df["area"].unique())

st.set_page_config(page_title="AirGuard", layout="wide")

st.title("🌍 AirGuard – AI Air Quality Intelligence Platform")

st.write("Forecast AQI and explore pollution insights for Indian cities.")

# ----------------------------------------------------
# USER INPUT
# ----------------------------------------------------

col1, col2 = st.columns(2)

with col1:
    city = st.selectbox("Select City", cities)

with col2:
    date = st.date_input("Select Date")

# ----------------------------------------------------
# AQI PREDICTION
# ----------------------------------------------------

if st.button("Predict AQI"):

    aqi, category = forecast_aqi(city, str(date))

    st.subheader("AQI Prediction")

    colA, colB = st.columns(2)

    with colA:
        st.metric("Predicted AQI", round(aqi, 2))

    with colB:
        st.metric("Air Quality Category", category)

    # Health Advice
    st.subheader("Health Advisory")

    if aqi <= 50:
        st.success("Air quality is good. Outdoor activities are safe.")

    elif aqi <= 100:
        st.info("Air quality is satisfactory.")

    elif aqi <= 200:
        st.warning("Sensitive groups should limit prolonged outdoor exposure.")

    elif aqi <= 300:
        st.warning("Avoid outdoor exercise and consider wearing a mask.")

    else:
        st.error("Air quality is hazardous. Stay indoors if possible.")

# ----------------------------------------------------
# 7 DAY FORECAST
# ----------------------------------------------------

st.subheader("7-Day AQI Forecast")

future_dates = pd.date_range(pd.Timestamp.today(), periods=7)

forecast_values = []

for d in future_dates:
    pred, _ = forecast_aqi(city, str(d))
    forecast_values.append(pred)

forecast_df = pd.DataFrame({
    "Date": future_dates,
    "AQI": forecast_values
})

fig, ax = plt.subplots(figsize=(10,5))

# Plot line
ax.plot(
    forecast_df["Date"],
    forecast_df["AQI"],
    marker="o",
    linewidth=2
)

# AQI category color zones
ax.axhspan(0, 50, alpha=0.1)
ax.axhspan(51, 100, alpha=0.1)
ax.axhspan(101, 200, alpha=0.1)
ax.axhspan(201, 300, alpha=0.1)
ax.axhspan(301, 500, alpha=0.1)

# Formatting
ax.set_title(f"7-Day AQI Forecast for {city}", fontsize=14)
ax.set_xlabel("Date")
ax.set_ylabel("AQI")

ax.grid(True)

# Rotate dates
plt.xticks(rotation=45)

plt.tight_layout()

st.pyplot(fig)

# ----------------------------------------------------
# BEST DAY INSIGHT
# ----------------------------------------------------

best_day = forecast_df.loc[forecast_df["AQI"].idxmin()]

st.subheader("Best Day for Outdoor Activity")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Best Date",
        best_day["Date"].strftime("%d %b %Y")
    )

with col2:
    st.metric(
        "Expected AQI",
        round(best_day["AQI"],2)
    )

# ----------------------------------------------------
# HISTORICAL TREND
# ----------------------------------------------------

st.subheader("30-Day Pollution Trend")

city_data = df[df["area"] == city].sort_values("date").tail(30)

fig2, ax2 = plt.subplots()

ax2.plot(city_data["date"], city_data["aqi_value"])

ax2.set_title(f"AQI Trend – {city}")

ax2.set_xlabel("Date")

ax2.set_ylabel("AQI")

st.pyplot(fig2)

# ----------------------------------------------------
# CITY POLLUTION RANKING
# ----------------------------------------------------

st.subheader("Most Polluted Cities")

ranking = (
    df.groupby("area")["aqi_value"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

ranking_df = ranking.reset_index()

ranking_df.columns = ["City", "Average AQI"]

st.dataframe(ranking_df)