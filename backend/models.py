from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime

from backend.database import Base


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    start_date = Column(String, nullable=False)
    end_date = Column(String, nullable=False)
    average_temperature = Column(Float, nullable=True)
    max_temperature = Column(Float, nullable=True)
    min_temperature = Column(Float, nullable=True)
    weather_summary = Column(Text, nullable=True)
    raw_weather_data = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)