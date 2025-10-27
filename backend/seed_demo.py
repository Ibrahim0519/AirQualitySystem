import random
from datetime import datetime, timedelta
from backend.database import SessionLocal, Prediction
from backend.utils import categorize_aqi

def create_random_record(region: str):
    # Random realistic-ish pollutant values
    pm10 = round(random.uniform(10, 150), 2)
    pm25 = round(random.uniform(5, 100), 2)
    no2 = round(random.uniform(5, 40), 2)
    so2 = round(random.uniform(2, 20), 2)
    co = round(random.uniform(0.2, 2.0), 3)
    o3 = round(random.uniform(10, 70), 2)
    temp = round(random.uniform(25, 35), 2)
    hum = round(random.uniform(60, 90), 2)
    wind = round(random.uniform(0.5, 3.0), 2)

    # Simple AQI formula similar to train_mock
    aqi = round(0.35 * pm10 + 0.25 * pm25 + 0.2 * no2 + 0.2 * co * 100 + random.uniform(0, 10), 2)
    category, _ = categorize_aqi(aqi)

    return Prediction(
        PM10=pm10,
        PM2_5=pm25,
        NO2=no2,
        SO2=so2,
        CO=co,
        O3=o3,
        temperature=temp,
        humidity=hum,
        wind_speed=wind,
        predicted_AQI=aqi,
        category=category,
        region=region,
        timestamp=(datetime.now() - timedelta(minutes=random.randint(0, 10000)))
    )

def seed(regions=None, per_region=5):
    if regions is None:
        regions = ["Kuala_Lumpur", "Penang", "Johor"]

    db = SessionLocal()
    try:
        inserted = 0
        for region in regions:
            for _ in range(per_region):
                rec = create_random_record(region)
                db.add(rec)
                inserted += 1
        db.commit()
        print(f"Inserted {inserted} demo prediction records across regions: {', '.join(regions)}")
    except Exception as e:
        db.rollback()
        print("Error seeding demo data:", e)
    finally:
        db.close()

if __name__ == '__main__':
    seed(per_region=6)
