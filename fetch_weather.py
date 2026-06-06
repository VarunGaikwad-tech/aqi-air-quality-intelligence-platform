import pandas as pd
import requests
import time
import os
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

# 1. SETUP GEOCODER
geolocator = Nominatim(user_agent="air_guard_pro")

def get_coords(city_name):
    """Automatically finds Lat/Long for any city name."""
    try:
        # We add "India" to ensure we get the right city
        location = geolocator.geocode(f"{city_name}, India")
        if location:
            return location.latitude, location.longitude
        return None, None
    except:
        return None, None

# 2. LOAD DATA
data_path = "data/processed/cleaned_data.csv"
if not os.path.exists(data_path):
    print("❌ Error: cleaned_data.csv not found. Run Notebook 01 first!")
    exit()

df = pd.read_csv(data_path)
df['date'] = pd.to_datetime(df['date'])

unique_cities = df['area'].unique()
all_weather = []

print(f"🌍 Found {len(unique_cities)} unique cities in your dataset.")
print("🔍 Step 1: Automatically finding coordinates for ALL cities...")

# Create a mapping dictionary to avoid looking up the same city twice
city_map = {}
for city in unique_cities:
    lat, lon = get_coords(city)
    if lat:
        city_map[city] = [lat, lon]
        print(f"📍 Found: {city} ({lat}, {lon})")
    else:
        print(f"⚠️ Could not find coordinates for: {city}")
    time.sleep(1) # Geopy requires a delay to avoid getting banned

print(f"\n🚀 Step 2: Fetching weather history for {len(city_map)} matched cities...")

for city, coords in city_map.items():
    lat, lon = coords
    city_df = df[df['area'] == city]
    start_str = city_df['date'].min().strftime('%Y-%m-%d')
    end_str = city_df['date'].max().strftime('%Y-%m-%d')
    
    url = (f"https://archive.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
           f"&start_date={start_str}&end_date={end_str}"
           f"&daily=temperature_2m_mean,relative_humidity_2m_mean,wind_speed_10m_max,precipitation_sum"
           f"&timezone=Asia%2FKolkata")
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()['daily']
            for i in range(len(data['time'])):
                all_weather.append({
                    'date': data['time'][i],
                    'area': city,
                    'temp': data['temperature_2m_mean'][i],
                    'humidity': data['relative_humidity_2m_mean'][i],
                    'windspeed': data['wind_speed_10m_max'][i],
                    'precip': data['precipitation_sum'][i]
                })
            print(f"✅ History Synced: {city}")
        else:
            print(f"❌ API Error on {city}")
        time.sleep(0.2)
    except Exception as e:
        print(f"⚠️ Error on {city}: {e}")

# 3. MERGE AND SAVE
if all_weather:
    weather_df = pd.DataFrame(all_weather)
    weather_df['date'] = pd.to_datetime(weather_df['date'])
    enriched_df = pd.merge(df, weather_df, on=['date', 'area'], how='inner')
    
    enriched_df.to_csv("data/processed/enriched_aqi_weather.csv", index=False)
    print(f"\n✨ DONE! Saved {len(enriched_df)} records to 'enriched_aqi_weather.csv'")