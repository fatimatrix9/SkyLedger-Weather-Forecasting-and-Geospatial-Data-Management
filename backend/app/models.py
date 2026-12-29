from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base

class Location(Base):
    """Location model for storing geocoded locations"""
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    country = Column(String)
    admin1 = Column(String)  # State/province
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    weather_requests = relationship("WeatherRequest", back_populates="location")

class WeatherRequest(Base):
    """Weather request model for tracking weather data requests"""
    __tablename__ = "weather_requests"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    location = relationship("Location", back_populates="weather_requests")
    weather_snapshots = relationship("WeatherSnapshot", back_populates="weather_request")

class WeatherSnapshot(Base):
    """Weather snapshot model for storing weather data points"""
    __tablename__ = "weather_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("weather_requests.id"), nullable=False)
    observed_at = Column(DateTime(timezone=True), nullable=False)
    temp_c = Column(Float, nullable=True)
    precip_mm = Column(Float, nullable=True)
    raw_json = Column(Text)  # Store complete API response as JSON string

    # Relationships
    weather_request = relationship("WeatherRequest", back_populates="weather_snapshots")
