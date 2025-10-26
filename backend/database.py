from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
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
    NO2 = Column(Float)
    SO2 = Column(Float)
    CO = Column(Float)
    O3 = Column(Float)
    temperature = Column(Float)
    humidity = Column(Float)
    wind_speed = Column(Float)
    predicted_AQI = Column(Float)
    category = Column(String)
    timestamp = Column(DateTime, default=datetime.now)

# Create the table if it doesn't exist
Base.metadata.create_all(bind=engine)

# Create a session to interact with the database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
