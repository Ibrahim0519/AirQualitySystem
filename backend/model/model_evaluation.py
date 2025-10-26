"""
Model Evaluation Module
-----------------------
This module is a placeholder for model evaluation.
Once the real dataset is available, this script will:
 - Train and test the Random Forest model
 - Calculate performance metrics
 - Save results for comparison
"""

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os

def evaluate_model(data_path: str, save_model: bool = True):
    """
    Evaluate the Random Forest model using real dataset once available.

    Parameters:
    -----------
    data_path : str
        Path to your air quality dataset CSV file.
    save_model : bool
        Whether to save the trained model as a .pkl file.
    """

    if not os.path.exists(data_path):
        print(f"❌ Dataset not found at {data_path}")
        return

    print(f"📊 Loading dataset from {data_path} ...")
    data = pd.read_csv(data_path)

    # ✅ Define your features and target
    feature_cols = ["PM10", "NO2", "SO2", "CO", "O3", "temperature", "humidity", "wind_speed"]
    target_col = "AQI"

    if not all(col in data.columns for col in feature_cols + [target_col]):
        print("⚠️ Dataset is missing required columns. Please verify your CSV file.")
        return

    X = data[feature_cols]
    y = data[target_col]

    # ✅ Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # ✅ Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # ✅ Predictions
    y_pred = model.predict(X_test)

    # ✅ Performance Metrics
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print("\n📈 Model Evaluation Results:")
    print(f"Mean Absolute Error (MAE): {mae:.2f}")
    print(f"Mean Squared Error (MSE): {mse:.2f}")
    print(f"R² Score: {r2:.2f}")

    if save_model:
        model_path = "backend/model/final_model.pkl"
        joblib.dump(model, model_path)
        print(f"\n✅ Model saved as: {model_path}")

    print("\n✅ Evaluation complete!")

# turn this into comment for now
# Example usage (you can comment this out later)
#if __name__ == "__main__":
#    evaluate_model("data/your_dataset.csv")


if __name__ == "__main__":
    # Temporary test using mock data (you can change this later)
    evaluate_model("data/mock_data.csv")
