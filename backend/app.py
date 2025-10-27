from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi import FastAPI, Depends, Query
from pydantic import BaseModel
from typing import Optional
import joblib
import pandas as pd
from backend.utils import categorize_aqi
from backend.database import Prediction, SessionLocal
from sqlalchemy.orm import Session

# Create FastAPI app
app = FastAPI(title="Air Quality Prediction API with Visualization")

# mount frontend static files
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Load your trained model
model = joblib.load("backend/model/mock_model.pkl")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Input data structure
class AirQualityInput(BaseModel):
    PM10: float
    PM2_5: float
    NO2: float
    SO2: float
    CO: float
    O3: float
    temperature: float
    humidity: float
    wind_speed: float
    # optional free-text region field for location
    region: Optional[str] = None


@app.get("/")
def home():
    return {"message": "Air Quality Prediction API is running 🚀"}


@app.post("/predict")
def predict(data: AirQualityInput, db: Session = Depends(get_db)):
    """Predict AQI and save result in database"""
    # Prepare DataFrame for model prediction. Drop non-feature fields like `region`.
    df = pd.DataFrame([data.dict()])
    if 'region' in df.columns:
        df = df.drop(columns=['region'])

    # Ensure column order matches training features (PM10, PM2_5, NO2, SO2, CO, O3, temperature, humidity, wind_speed)
    feature_order = ["PM10", "PM2_5", "NO2", "SO2", "CO", "O3", "temperature", "humidity", "wind_speed"]
    df = df[[c for c in feature_order if c in df.columns]]
    pred = model.predict(df)[0]
    category, message = categorize_aqi(pred)

    # Save prediction result to database
    new_record = Prediction(
        PM10=data.PM10,
        PM2_5=data.PM2_5,
        NO2=data.NO2,
        SO2=data.SO2,
        CO=data.CO,
        O3=data.O3,
        temperature=data.temperature,
        humidity=data.humidity,
        wind_speed=data.wind_speed,
        predicted_AQI=round(pred, 2),
        category=category,
        region=data.region,
    )
    db.add(new_record)
    db.commit()

    return {
        "predicted_AQI": round(pred, 2),
        "category": category,
        "health_message": message
    }


@app.get("/history")
def get_history(db: Session = Depends(get_db)):
    """Retrieve all past predictions (full records)"""
    records = db.query(Prediction).all()
    return records

# NEW ENDPOINT: summarized history for visualization
@app.get("/api/aqi_history")
def get_aqi_history(region: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Return simplified AQI history for visualization. If `region` is provided, filter by region."""
    query = db.query(Prediction)
    if region:
        query = query.filter(Prediction.region == region)
    records = query.all()
    data = [
        {
            "timestamp": record.timestamp.isoformat(),
            "predicted_AQI": record.predicted_AQI,
            "category": record.category
        }
        for record in records
    ]
    return data


@app.get("/api/pollutant_summary")
def get_pollutant_summary(region: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Return recent pollutant readings for bar chart visualization. If `region` provided, filter by region."""
    query = db.query(Prediction)
    if region:
        query = query.filter(Prediction.region == region)
    records = query.order_by(Prediction.timestamp.desc()).limit(5).all()
    data = [
        {
            "timestamp": record.timestamp.isoformat(),
            "PM10": record.PM10,
            "NO2": record.NO2,
            "SO2": record.SO2,
            "CO": record.CO,
            "O3": record.O3
        }
        for record in records
    ]
    return data

from backend.model.model_evaluation import evaluate_model

@app.get("/evaluate")
def evaluate():
    """
    Endpoint to evaluate the model performance using current dataset.
    This is useful for demonstration or testing purposes.
    """
    data_path = "data/mock_data.csv"  # Replace with your real dataset later
    try:
        evaluate_model(data_path, save_model=False)
        return {"message": "Model evaluation completed successfully. Check console for results."}
    except Exception as e:
        return {"error": str(e)}

# Serve frontend dashboard
@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)
