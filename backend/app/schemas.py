from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date

# Request schemas
class LocationRequest(BaseModel):
    location: str = Field(..., description="City name or coordinates (lat,lon)")

class WeatherRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    location_name: Optional[str] = Field(None, description="Human-readable location name")

# Response schemas
class WeatherData(BaseModel):
    temperature: float
    humidity: Optional[float] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[float] = None
    description: Optional[str] = None
    recorded_at: datetime

class LocationInfo(BaseModel):
    name: str
    latitude: float
    longitude: float
    country: Optional[str] = None
    state: Optional[str] = None

class WeatherResponse(BaseModel):
    location: LocationInfo
    weather: WeatherData
    raw_data: Optional[dict] = None

class SearchHistoryItem(BaseModel):
    id: int
    query: str
    location: str
    latitude: float
    longitude: float
    searched_at: datetime

    class Config:
        from_attributes = True

class WeatherRecordItem(BaseModel):
    id: int
    location: str
    latitude: float
    longitude: float
    temperature: float
    humidity: Optional[float] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[float] = None
    description: Optional[str] = None
    created_at: datetime
    recorded_at: datetime

    class Config:
        from_attributes = True

# Export schemas
class ExportRequest(BaseModel):
    format: str = Field(..., pattern="^(csv|json|md)$", description="Export format")
    location: Optional[str] = Field(None, description="Filter by location")
    start_date: Optional[datetime] = Field(None, description="Start date for filtering")
    end_date: Optional[datetime] = Field(None, description="End date for filtering")

# New schemas for weather requests
class CreateRequest(BaseModel):
    query: Optional[str] = Field(None, description="Location query string")
    lat: Optional[float] = Field(None, ge=-90, le=90, description="Latitude")
    lon: Optional[float] = Field(None, ge=-180, le=180, description="Longitude")
    start_date: date = Field(..., description="Start date for weather data")
    end_date: date = Field(..., description="End date for weather data")

class WeatherRequestOut(BaseModel):
    id: int = Field(..., description="Weather request ID")
    location_id: int = Field(..., description="Location ID")
    start_date: Optional[date] = Field(None, description="Start date")
    end_date: Optional[date] = Field(None, description="End date")

    class Config:
        from_attributes = True

class WeatherDetailOut(BaseModel):
    request: Dict[str, Any] = Field(..., description="Weather request details")
    location: Dict[str, Any] = Field(..., description="Location details")
    snapshots: List[Dict[str, Any]] = Field(..., description="Weather snapshots")
