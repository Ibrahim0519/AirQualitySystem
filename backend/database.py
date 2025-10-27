from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# Define the SQLite database file
DATABASE_URL = "sqlite:///backend/airquality.db"

# Create a database engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create a base class for the database tables
Base = declarative_base()

# Define the Prediction table structure
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    PM10 = Column(Float)
    # New: PM2.5 support
    PM2_5 = Column(Float, nullable=True)
    NO2 = Column(Float)
    SO2 = Column(Float)
    CO = Column(Float)
    O3 = Column(Float)
    temperature = Column(Float)
    humidity = Column(Float)
    wind_speed = Column(Float)
    predicted_AQI = Column(Float)
    category = Column(String)
    # New: optional region field to support filtering by location
    region = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.now)

# Create the table if it doesn't exist
Base.metadata.create_all(bind=engine)


def ensure_region_column():
    """Ensure the SQLite table has a `region` column. If missing, ALTER TABLE to add it.

    This is a simple, non-destructive migration for SQLite where adding a column is supported.
    """
    with engine.connect() as conn:
        # PRAGMA table_info returns rows where second column is name
        result = conn.execute(text("PRAGMA table_info('predictions')"))
        columns = [row[1] for row in result.fetchall()]
        # add region if missing
        if "region" not in columns:
            conn.execute(text("ALTER TABLE predictions ADD COLUMN region VARCHAR"))
            print("[database] Added 'region' column to predictions table")
        # add PM2_5 if missing
        if "PM2_5" not in columns:
            conn.execute(text("ALTER TABLE predictions ADD COLUMN PM2_5 FLOAT"))
            print("[database] Added 'PM2_5' column to predictions table")


# Ensure the region column exists (safe for first-run)
ensure_region_column()

# Create a session to interact with the database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
