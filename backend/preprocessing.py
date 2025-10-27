"""
Preprocessing Module
--------------------
This module handles all data preparation tasks before model training or prediction.

It includes:
 - Data cleaning (handling missing values, removing duplicates)
 - Encoding categorical variables (like region)
 - Normalization / feature scaling
 - Feature selection and ordering

Currently works with mock data, but ready for real dataset integration.
"""

import pandas as pd
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from typing import List


def preprocess_data(csv_path: str) -> pd.DataFrame:
    """
    Load and preprocess air quality data from a CSV file.

    Parameters
    ----------
    csv_path : str
        Path to the input dataset (mock or real).

    Returns
    -------
    pd.DataFrame
        Cleaned and preprocessed dataset ready for training or prediction.
    """

    print(f"📂 Loading dataset from: {csv_path}")
    df = pd.read_csv(csv_path)

    # -----------------------------
    # 1️⃣ Handle Missing Values
    # -----------------------------
    print("🧹 Cleaning missing values...")
    df = df.drop_duplicates()
    # Replace missing numeric values with mean (safe for mock data)
    df = df.fillna(df.mean(numeric_only=True))

    # -----------------------------
    # 2️⃣ Encode Categorical Columns
    # -----------------------------
    if "region" in df.columns:
        print("🏷️ Encoding region labels...")
        encoder = LabelEncoder()
        df["region_encoded"] = encoder.fit_transform(df["region"].astype(str))
    else:
        df["region_encoded"] = 0  # Placeholder if no region column yet

    # -----------------------------
    # 3️⃣ Normalize Numerical Features
    # -----------------------------
    print("📏 Scaling numerical features...")
    numeric_cols: List[str] = ["PM10", "PM2_5", "NO2", "SO2", "CO", "O3", "temperature", "humidity", "wind_speed"]
    scaler = MinMaxScaler()
    present_numeric = [c for c in numeric_cols if c in df.columns]
    if present_numeric:
        df[present_numeric] = scaler.fit_transform(df[present_numeric])

    # -----------------------------
    # 4️⃣ Final Feature Selection
    # -----------------------------
    feature_cols = [c for c in numeric_cols if c in df.columns] + ["region_encoded"]
    if "AQI" in df.columns:
        df = df[feature_cols + ["AQI"]]  # Keep target column if present
    else:
        df = df[feature_cols]  # For prediction input only

    print("✅ Preprocessing complete.")
    return df


# Example usage (can be commented out later)
if __name__ == "__main__":
    clean_data = preprocess_data("data/mock_data.csv")
    print(clean_data.head())
