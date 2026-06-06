"""
retrain_model.py
----------------
Run this ONCE from inside your venv to retrain and re-save all models.

Usage:
    cd D:\\aqiPred\\ML-DL
    .venv\\Scripts\\activate
    python retrain_model.py

This script:
1. Reads raw aqi_data.csv
2. Cleans and preprocesses it
3. Does feature engineering
4. Trains Random Forest Regressor
5. Saves the model + encoders to the models/ folder

After this, the Streamlit app will load without MemoryError.
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# -------------------------------------------------------
# PATHS  — adjust if your folder structure is different
# -------------------------------------------------------
RAW_DATA_PATH   = "data/raw/aqi_data.csv"
MODELS_DIR      = "models"
PROCESSED_DIR   = "data/processed"

os.makedirs(MODELS_DIR,    exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

print("=" * 50)
print("  AirGuard — Model Retraining Script")
print("=" * 50)

# -------------------------------------------------------
# STEP 1 — LOAD RAW DATA
# -------------------------------------------------------
print("\n[1/6] Loading raw data...")

df = pd.read_csv(RAW_DATA_PATH)
print(f"      Loaded {df.shape[0]:,} rows, {df.shape[1]} columns")

# -------------------------------------------------------
# STEP 2 — PREPROCESSING
# -------------------------------------------------------
print("\n[2/6] Preprocessing...")

# Drop columns we don't need
df.drop(columns=["unit", "note"], inplace=True, errors="ignore")

# Parse date
df["date"] = pd.to_datetime(df["date"], dayfirst=True)

# Drop nulls in key columns
df.dropna(subset=["aqi_value", "area", "state", "prominent_pollutants"], inplace=True)

# Drop duplicates
df.drop_duplicates(inplace=True)

# Clean up prominent_pollutants — keep only the first pollutant if comma-separated
df["prominent_pollutants"] = df["prominent_pollutants"].str.split(",").str[0].str.strip()

print(f"      After cleaning: {df.shape[0]:,} rows")

# Save cleaned data
df.to_csv(f"{PROCESSED_DIR}/cleaned_data.csv", index=False)
print(f"      Saved cleaned_data.csv")

# -------------------------------------------------------
# STEP 3 — ENCODE CATEGORICALS
# -------------------------------------------------------
print("\n[3/6] Encoding categorical features...")

area_encoder      = LabelEncoder()
state_encoder     = LabelEncoder()
pollutant_encoder = LabelEncoder()

df["area_encoded"]      = area_encoder.fit_transform(df["area"])
df["state_encoded"]     = state_encoder.fit_transform(df["state"])
df["pollutant_encoded"] = pollutant_encoder.fit_transform(df["prominent_pollutants"])

# Save encoders
joblib.dump(area_encoder,      f"{MODELS_DIR}/area_encoder.pkl")
joblib.dump(state_encoder,     f"{MODELS_DIR}/state_encoder.pkl")
joblib.dump(pollutant_encoder, f"{MODELS_DIR}/pollutant_encoder.pkl")

print(f"      Encoders saved — {len(area_encoder.classes_)} cities, "
      f"{len(state_encoder.classes_)} states, "
      f"{len(pollutant_encoder.classes_)} pollutants")

# -------------------------------------------------------
# STEP 4 — FEATURE ENGINEERING
# -------------------------------------------------------
print("\n[4/6] Feature engineering...")

df = df.sort_values(["area", "date"]).reset_index(drop=True)

# Temporal features
df["year"]        = df["date"].dt.year
df["month"]       = df["date"].dt.month
df["day"]         = df["date"].dt.day
df["day_of_week"] = df["date"].dt.dayofweek

# Lag and rolling features — per city
df["aqi_lag1"]    = df.groupby("area")["aqi_value"].shift(1)
df["aqi_3day_avg"] = df.groupby("area")["aqi_value"].transform(
    lambda x: x.shift(1).rolling(3, min_periods=1).mean()
)
df["aqi_7day_avg"] = df.groupby("area")["aqi_value"].transform(
    lambda x: x.shift(1).rolling(7, min_periods=1).mean()
)

# Drop rows where lag features are NaN (first row per city)
df.dropna(subset=["aqi_lag1"], inplace=True)

print(f"      Feature data: {df.shape[0]:,} rows")

# Save final feature data
df.to_csv(f"{PROCESSED_DIR}/final_feature_data.csv", index=False)
print(f"      Saved final_feature_data.csv")

# -------------------------------------------------------
# STEP 5 — TRAIN RANDOM FOREST
# -------------------------------------------------------
print("\n[5/6] Training Random Forest Regressor...")

FEATURE_COLS = [
    "area_encoded",
    "state_encoded",
    "pollutant_encoded",
    "number_of_monitoring_stations",
    "year", "month", "day", "day_of_week",
    "aqi_lag1", "aqi_3day_avg", "aqi_7day_avg"
]

X = df[FEATURE_COLS]
y = df["aqi_value"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

rf = RandomForestRegressor(
    n_estimators=300,
    max_depth=20,
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train, y_train)

# Evaluate
y_pred = rf.predict(X_test)
mae    = mean_absolute_error(y_test, y_pred)
rmse   = np.sqrt(mean_squared_error(y_test, y_pred))
r2     = r2_score(y_test, y_pred)

print(f"      MAE  : {mae:.2f}")
print(f"      RMSE : {rmse:.2f}")
print(f"      R²   : {r2:.4f}")

# -------------------------------------------------------
# STEP 6 — SAVE MODEL
# -------------------------------------------------------
print("\n[6/6] Saving model...")

joblib.dump(rf, f"{MODELS_DIR}/aqi_regressionTimeSeries_model.pkl")

print(f"      Model saved to {MODELS_DIR}/aqi_regressionTimeSeries_model.pkl")

print("\n" + "=" * 50)
print("  Done! All files saved.")
print("  Now run: cd app && streamlit run Streamlit_App.py")
print("=" * 50)