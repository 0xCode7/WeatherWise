# download_and_train.py

import os
import pandas as pd
import joblib
import numpy as np
from datetime import datetime
from nasa_data_service import NASADataService

# Define cities with coordinates
cities = {
    "New_York": {"lat": 40.7128, "lon": -74.0060, "country": "USA"},
    "Moscow": {"lat": 55.7558, "lon": 37.6176, "country": "Russia"},
    "Cairo": {"lat": 30.0444, "lon": 31.2357, "country": "Egypt"},
    "Muscat": {"lat": 23.6143, "lon": 58.5453, "country": "Oman"},
    "Riyadh": {"lat": 24.7136, "lon": 46.6753, "country": "KSA"},
    "Paris": {"lat": 48.8566, "lon": 2.3522, "country": "France"},
    "Madrid": {"lat": 40.4168, "lon": -3.7038, "country": "Spain"}
}

# Create data directory
os.makedirs("weather_data", exist_ok=True)
os.makedirs("models", exist_ok=True)

nasa_service = NASADataService()

all_data = {}

# Step 1: Download data for all cities
for name, loc in cities.items():
    print(f"Downloading data for {name}...")
    data = nasa_service.fetch_historical_data(
        lat=loc["lat"],
        lon=loc["lon"],
        start_date="2015-01-01",
        end_date="2024-12-31"
    )
    if data and 'historical_data' in data:
        df = pd.DataFrame(data['historical_data'])
        df['city'] = name
        df.to_csv(f"weather_data/{name}.csv", index=False)
        all_data[name] = df
        print(f"Saved {len(df)} records for {name}")
    else:
        print(f"Failed to fetch data for {name}")
