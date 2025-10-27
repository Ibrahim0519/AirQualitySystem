import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

# Make sure folders exist
os.makedirs("data", exist_ok=True)
os.makedirs("backend/model", exist_ok=True)

# Step 1: Generate mock air quality data
np.random.seed(42)
# Increase sample size for richer dataset used in demos and training
N_SAMPLES = 1000
data = {
    'PM10': np.random.uniform(10, 150, N_SAMPLES),
    'PM2_5': np.random.uniform(5, 100, N_SAMPLES),
    'NO2': np.random.uniform(5, 40, N_SAMPLES),
    'SO2': np.random.uniform(2, 20, N_SAMPLES),
    'CO': np.random.uniform(0.2, 2.0, N_SAMPLES),
    'O3': np.random.uniform(10, 70, N_SAMPLES),
    'temperature': np.random.uniform(25, 35, N_SAMPLES),
    'humidity': np.random.uniform(60, 90, N_SAMPLES),
    'wind_speed': np.random.uniform(0.5, 3.0, N_SAMPLES),
}

df = pd.DataFrame(data)

# Step 2: Create a fake AQI column
df['AQI'] = (
    0.35 * df['PM10'] +
    0.25 * df['PM2_5'] +
    0.2 * df['NO2'] +
    0.2 * df['CO'] * 100 +
    np.random.uniform(0, 10, N_SAMPLES)
)

# Step 3: Save dataset
df.to_csv("data/mock_data.csv", index=False)

# Step 4: Train a mock Random Forest model
X = df.drop(columns=['AQI'])
y = df['AQI']

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Step 5: Save the model
joblib.dump(model, "backend/model/mock_model.pkl")

print("✅ Mock model and dataset created successfully!")
