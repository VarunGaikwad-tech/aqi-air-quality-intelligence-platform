# import pandas as pd
# import numpy as np
# import joblib
# import streamlit as st

# model = joblib.load("../models/aqi_regressionTimeSeries_model.pkl")

# area_encoder = joblib.load("../models/area_encoder.pkl")
# state_encoder = joblib.load("../models/state_encoder.pkl")
# pollutant_encoder = joblib.load("../models/pollutant_encoder.pkl")

# df = pd.read_csv("../data/processed/cleaned_data.csv")
# df['date'] = pd.to_datetime(df['date'])


# def get_aqi_category(aqi):
#     if aqi <= 50:
#         return "Good"
#     elif aqi <= 100:
#         return "Satisfactory"
#     elif aqi <= 200:
#         return "Moderate"
#     elif aqi <= 300:
#         return "Poor"
#     elif aqi <= 400:
#         return "Very Poor"
#     else:
#         return "Severe"


# @st.cache_data(show_spinner=False)
# def forecast_aqi(city, target_date):

#     target_date = pd.to_datetime(target_date)

#     city_data = df[df["area"] == city].sort_values("date").copy()

#     if city_data.empty:
#         raise ValueError(f"No data available for city: {city}")

#     last_dataset_date = city_data["date"].max()

#     # --------------------------------------------------
#     # CASE 1: DATE EXISTS IN HISTORICAL DATA
#     # --------------------------------------------------

#     if target_date <= last_dataset_date:

#         row = city_data[city_data["date"] == target_date]

#         if not row.empty:
#             aqi = float(row["aqi_value"].values[0])
#             return aqi, get_aqi_category(aqi)

#         # If exact date missing, use closest previous
#         prev_row = city_data[city_data["date"] < target_date].iloc[-1]
#         aqi = float(prev_row["aqi_value"])
#         return aqi, get_aqi_category(aqi)

#     # --------------------------------------------------
#     # CASE 2: FUTURE FORECAST
#     # --------------------------------------------------

#     last_year_date = target_date - pd.DateOffset(years=1)

#     start_row = city_data.iloc[(city_data["date"] - last_year_date).abs().argsort()[:1]]

#     start_date = start_row["date"].values[0]

#     history_rows = city_data[city_data["date"] <= start_date].tail(7)

#     history = history_rows["aqi_value"].tolist()

#     current_date = pd.to_datetime(start_date)

#     last_row = history_rows.iloc[-1]

#     area_encoded = area_encoder.transform([city])[0]
#     state_encoded = state_encoder.transform([last_row["state"]])[0]

#     pollutant = last_row["prominent_pollutants"].split(",")[0]
#     pollutant_encoded = pollutant_encoder.transform([pollutant])[0]

#     stations = last_row["number_of_monitoring_stations"]

#     while current_date < target_date:

#         current_date += pd.Timedelta(days=1)

#         lag1 = history[-1]
#         avg3 = np.mean(history[-3:])
#         avg7 = np.mean(history[-7:])

#         year = current_date.year
#         month = current_date.month
#         day = current_date.day
#         day_of_week = current_date.dayofweek

#         features = pd.DataFrame([{
#             "area_encoded": area_encoded,
#             "state_encoded": state_encoded,
#             "pollutant_encoded": pollutant_encoded,
#             "number_of_monitoring_stations": stations,
#             "year": year,
#             "month": month,
#             "day": day,
#             "day_of_week": day_of_week,
#             "aqi_lag1": lag1,
#             "aqi_3day_avg": avg3,
#             "aqi_7day_avg": avg7
#         }])

#         prediction = float(model.predict(features)[0])

#         history.append(prediction)

#         if len(history) > 7:
#             history.pop(0)

#     final_aqi = history[-1]

#     return final_aqi, get_aqi_category(final_aqi)


# if __name__ == "__main__":
#     date = "2026-08-08"
#     aqi, category = forecast_aqi("Delhi", date)
#     print(f"Forecasted AQI for Delhi on {date}:")
#     print("Forecasted AQI:", round(aqi, 2))
#     print("Category:", category)

from pyexpat import features

import pandas as pd
import numpy as np
import joblib
import streamlit as st

# =====================================================
# LOAD & CACHE RESOURCES
# =====================================================

@st.cache_resource
def load_model():
    return joblib.load("../models/aqi_regressionTimeSeries_model.pkl")


@st.cache_resource
def load_encoders():
    area_encoder = joblib.load("../models/area_encoder.pkl")
    state_encoder = joblib.load("../models/state_encoder.pkl")
    pollutant_encoder = joblib.load("../models/pollutant_encoder.pkl")
    return area_encoder, state_encoder, pollutant_encoder


@st.cache_data
def load_data():
    df = pd.read_csv("../data/processed/cleaned_data.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


# Load once (cached)
model = load_model()
area_encoder, state_encoder, pollutant_encoder = load_encoders()
df = load_data()

# =====================================================
# AQI CATEGORY FUNCTION
# =====================================================

def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Satisfactory"
    elif aqi <= 150:
        return "Moderate"
    elif aqi <= 200:
        return "Poor"
    elif aqi <= 300:
        return "Very Poor"
    else:
        return "Severe"


# =====================================================
# FORECAST FUNCTION
# =====================================================

@st.cache_data(show_spinner=False)
def forecast_aqi(city, target_date):

    target_date = pd.to_datetime(target_date)

    # Filter city data
    city_data = df[df["area"] == city].sort_values("date").copy()

    if city_data.empty:
        raise ValueError(f"No data available for city: {city}")

    last_dataset_date = city_data["date"].max()

    # =====================================================
    # CASE 1: HISTORICAL DATA
    # =====================================================

    if target_date <= last_dataset_date:

        # Exact match
        row = city_data[city_data["date"] == target_date]

        if not row.empty:
            aqi = float(row["aqi_value"].values[0])
            return aqi, get_aqi_category(aqi)

        # Closest previous
        prev_row = city_data[city_data["date"] < target_date].iloc[-1]
        aqi = float(prev_row["aqi_value"])
        return aqi, get_aqi_category(aqi)

    # =====================================================
    # CASE 2: FUTURE FORECAST
    # =====================================================

    # Start from last available data (efficient)
    history_rows = city_data.tail(7)
    history = history_rows["aqi_value"].tolist()

    current_date = last_dataset_date
    last_row = history_rows.iloc[-1]

    # Encode static features
    area_encoded = area_encoder.transform([city])[0]
    state_encoded = state_encoder.transform([last_row["state"]])[0]

    pollutant = last_row["prominent_pollutants"].split(",")[0].strip()
    pollutant_encoded = pollutant_encoder.transform([pollutant])[0]

    stations = last_row["number_of_monitoring_stations"]

    # Forecast loop
    while current_date < target_date:

        current_date += pd.Timedelta(days=1)

        # Lag features
        lag1 = history[-1]
        avg3 = np.mean(history[-3:])
        avg7 = np.mean(history[-7:])
        trend = history[-1] - history[-3]
        # Create feature row
        features = pd.DataFrame([{
            "area_encoded": area_encoded,
            "state_encoded": state_encoded,
            "pollutant_encoded": pollutant_encoded,
            "number_of_monitoring_stations": stations,
            "year": current_date.year,
            "month": current_date.month,
            "day": current_date.day,
            "day_of_week": current_date.dayofweek,
            "aqi_lag1": lag1,
            "aqi_3day_avg": avg3,
            "aqi_7day_avg": avg7,
            "aqi_trend": trend,
            "day_of_year": current_date.dayofyear
        }])    
        prediction = float(model.predict(features)[0])
        prediction += 0.5 * trend
        prediction += np.random.normal(0, 4)

        prediction = max(50, min(prediction, 300))

        # Update history
        history.append(prediction)
        if len(history) > 7:
            history.pop(0)

    final_aqi = history[-1]
    return final_aqi, get_aqi_category(final_aqi)


# =====================================================
# TEST RUN (OPTIONAL)
# =====================================================

if __name__ == "__main__":
    test_date = "2026-08-08"
    aqi, category = forecast_aqi("Delhi", test_date)

    print(f"Forecasted AQI for Delhi on {test_date}:")
    print("AQI:", round(aqi, 2))
    print("Category:", category)