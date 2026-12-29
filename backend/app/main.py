"""
FastAPI application for weather data retrieval and management.

This module provides RESTful API endpoints for:
- Health checks and project information
- Weather data retrieval and geocoding
- CRUD operations for weather requests
- Data export functionality
- Static file serving for web interface
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .db import engine
from .models import Base
from .schemas import CreateRequest, WeatherRequestOut, WeatherDetailOut

app = FastAPI(
    title="SkyLedger Weather API",
    description="A FastAPI backend for weather data retrieval and management",
    version="1.0.0"
)

# Enable CORS for all origins (for local development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables on startup
Base.metadata.create_all(bind=engine)

# Mount static files
STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/health")
async def health_check() -> Dict[str, bool]:
    """
    Health check endpoint to verify API availability.
    
    Returns:
        Dict containing health status with "ok" key set to True
    """
    return {"ok": True}

@app.get("/")
async def root():
    """Serve the main weather app interface"""
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/info")
async def info() -> Dict[str, str]:
    """
    Get information about the project and author.
    
    Returns:
        Dict containing author information, PM accelerator details, and project notes
    """
    return {
        "author": "Muhammad Salman Khan",
        "pm_accelerator": "See LinkedIn page: Product Manager Accelerator",
        "notes": "Built for AI Engineer Intern Technical Assessment"
    }

@app.get("/geocode/{name}")
async def geocode_location(name: str) -> Dict[str, Any]:
    """
    Geocode a location name using Open-Meteo API.
    
    Args:
        name: Location name to geocode (e.g., "London", "New York")
        
    Returns:
        Dict containing location data (name, country, admin1, latitude, longitude) 
        or error message if location not found
    """
    from .services.geocode import GeocodingService
    
    result = await GeocodingService.geocode_name(name)
    if result:
        return result
    else:
        return {"error": f"Location '{name}' not found"}

@app.get("/weather/current")
async def get_current_weather(
    query: Optional[str] = None, 
    lat: Optional[float] = None, 
    lon: Optional[float] = None
) -> Dict[str, Any]:
    """
    Get current weather and forecast for a location.
    
    Args:
        query: Location name to geocode and get weather for (e.g., "London")
        lat: Latitude coordinate (must be provided with lon)
        lon: Longitude coordinate (must be provided with lat)
        
    Returns:
        Dict containing location information and weather data (current + daily forecast)
        
    Raises:
        HTTPException: 400 if invalid parameters, 404 if location not found, 500 for server errors
    """
    from .services.geocode import GeocodingService
    from .services.weather import WeatherService
    from fastapi import HTTPException
    from .utils.validation import validate_location_params, validate_coordinates
    
    try:
        # Validate input parameters using the new validation function
        validate_location_params(query=query, lat=lat, lon=lon)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    location_info = None
    weather_data = None
    
    try:
        if query:
            # Geocode the query to get coordinates
            location_info = await GeocodingService.geocode_name(query)
            if not location_info:
                raise HTTPException(status_code=404, detail=f"Location '{query}' not found")
            
            lat = location_info["latitude"]
            lon = location_info["longitude"]
        else:
            # Use provided coordinates
            if not validate_coordinates(lat, lon):
                raise HTTPException(status_code=400, detail="Invalid coordinates")
            
            # Get location info by coordinates
            location_info = await GeocodingService.get_location_by_coordinates(lat, lon)
            if not location_info:
                # Create basic location info from coordinates
                location_info = {
                    "name": f"Location at {lat}, {lon}",
                    "country": None,
                    "admin1": None,
                    "latitude": lat,
                    "longitude": lon
                }
        
        # Fetch weather forecast
        weather_data = await WeatherService.fetch_forecast(lat, lon, days=5)
        
        return {
            "location": location_info,
            "weather": weather_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")

@app.post("/weather/request", response_model=dict)
async def create_weather_request(request: CreateRequest):
    """Create a new weather request"""
    from .services.geocode import GeocodingService
    from .services.weather import WeatherService
    from .models import Location, WeatherRequest, WeatherSnapshot
    from .db import get_db
    from fastapi import HTTPException, Depends
    from sqlalchemy.orm import Session
    from .utils.validation import validate_location_params, validate_dates
    import json
    from datetime import datetime
    
    try:
        # Validate location parameters
        validate_location_params(query=request.query, lat=request.lat, lon=request.lon)
        
        # Validate date range
        validate_dates(request.start_date, request.end_date, max_span_days=14)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    db = next(get_db())
    
    try:
        location_info = None
        lat = request.lat
        lon = request.lon
        
        if request.query:
            # Geocode the query to get coordinates
            location_info = await GeocodingService.geocode_name(request.query)
            if not location_info:
                raise HTTPException(status_code=404, detail=f"Location '{request.query}' not found")
            
            lat = location_info["latitude"]
            lon = location_info["longitude"]
        else:
            # Get location info by coordinates
            location_info = await GeocodingService.get_location_by_coordinates(lat, lon)
            if not location_info:
                # Create basic location info from coordinates
                location_info = {
                    "name": f"Location at {lat}, {lon}",
                    "country": None,
                    "admin1": None,
                    "latitude": lat,
                    "longitude": lon
                }
        
        # Create or get location record
        db_location = db.query(Location).filter(
            Location.latitude == lat,
            Location.longitude == lon
        ).first()
        
        if not db_location:
            db_location = Location(
                name=location_info["name"],
                country=location_info.get("country"),
                admin1=location_info.get("admin1"),
                latitude=lat,
                longitude=lon
            )
            db.add(db_location)
            db.commit()
            db.refresh(db_location)
        
        # Create weather request
        db_request = WeatherRequest(
            location_id=db_location.id,
            start_date=datetime.combine(request.start_date, datetime.min.time()),
            end_date=datetime.combine(request.end_date, datetime.min.time())
        )
        db.add(db_request)
        db.commit()
        db.refresh(db_request)
        
        # Fetch weather data and create snapshots
        weather_data = await WeatherService.fetch_forecast(lat, lon, days=5)
        
        if weather_data and weather_data.get("daily"):
            for day_data in weather_data["daily"]:
                snapshot = WeatherSnapshot(
                    request_id=db_request.id,
                    observed_at=datetime.fromisoformat(day_data["time"].replace("Z", "+00:00")),
                    temp_c=day_data.get("temperature_2m_max"),
                    precip_mm=day_data.get("precipitation_sum"),
                    raw_json=json.dumps(day_data)
                )
                db.add(snapshot)
            
            db.commit()
        
        return {
            "id": db_request.id,
            "location_id": db_location.id,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "location": {
                "name": db_location.name,
                "country": db_location.country,
                "admin1": db_location.admin1,
                "latitude": db_location.latitude,
                "longitude": db_location.longitude
            },
            "snapshots_count": len(weather_data.get("daily", [])) if weather_data else 0
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create weather request: {str(e)}")
    finally:
        db.close()

# CRUD Routes for Weather Requests

@app.post("/requests")
async def create_request(request: CreateRequest) -> Dict[str, int]:
    """
    Create a new weather request with location geocoding and data storage.
    
    Args:
        request: CreateRequest object containing location and date range information
        
    Returns:
        Dict containing the created request ID
        
    Raises:
        HTTPException: 400 if validation fails, 404 if location not found, 500 for server errors
    """
    from .services.geocode import GeocodingService
    from .services.weather import WeatherService
    from .models import Location, WeatherRequest, WeatherSnapshot
    from .db import get_db
    from fastapi import HTTPException
    from .utils.validation import validate_location_params, validate_dates
    import json
    from datetime import datetime
    
    try:
        # Validate location parameters
        validate_location_params(query=request.query, lat=request.lat, lon=request.lon)
        
        # Validate date range
        validate_dates(request.start_date, request.end_date, max_span_days=14)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    db = next(get_db())
    
    try:
        location_info = None
        lat = request.lat
        lon = request.lon
        
        if request.query:
            # Geocode the query to get coordinates
            location_info = await GeocodingService.geocode_name(request.query)
            if not location_info:
                raise HTTPException(status_code=404, detail=f"Location '{request.query}' not found")
            
            lat = location_info["latitude"]
            lon = location_info["longitude"]
        else:
            # Get location info by coordinates
            location_info = await GeocodingService.get_location_by_coordinates(lat, lon)
            if not location_info:
                # Create basic location info from coordinates
                location_info = {
                    "name": f"Location at {lat}, {lon}",
                    "country": None,
                    "admin1": None,
                    "latitude": lat,
                    "longitude": lon
                }
        
        # Create or get location record (dedupe)
        db_location = db.query(Location).filter(
            Location.latitude == lat,
            Location.longitude == lon
        ).first()
        
        if not db_location:
            db_location = Location(
                name=location_info["name"],
                country=location_info.get("country"),
                admin1=location_info.get("admin1"),
                latitude=lat,
                longitude=lon
            )
            db.add(db_location)
            db.commit()
            db.refresh(db_location)
        
        # Create weather request
        db_request = WeatherRequest(
            location_id=db_location.id,
            start_date=datetime.combine(request.start_date, datetime.min.time()),
            end_date=datetime.combine(request.end_date, datetime.min.time())
        )
        db.add(db_request)
        db.commit()
        db.refresh(db_request)
        
        # Calculate days for forecast
        days_needed = (request.end_date - request.start_date).days + 1
        days_needed = min(days_needed, 16)  # Open-Meteo max is 16 days
        
        # Fetch weather data and create snapshots
        weather_data = await WeatherService.fetch_forecast(lat, lon, days=days_needed)
        
        if weather_data and weather_data.get("daily"):
            for day_data in weather_data["daily"]:
                snapshot = WeatherSnapshot(
                    request_id=db_request.id,
                    observed_at=datetime.fromisoformat(day_data["time"].replace("Z", "+00:00")),
                    temp_c=day_data.get("temperature_2m_max"),
                    precip_mm=day_data.get("precipitation_sum"),
                    raw_json=json.dumps(day_data)
                )
                db.add(snapshot)
            
            db.commit()
        
        return {"request_id": db_request.id}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create weather request: {str(e)}")
    finally:
        db.close()

@app.get("/requests", response_model=List[WeatherRequestOut])
async def list_requests() -> List[WeatherRequestOut]:
    """
    Get all weather requests from the database.
    
    Returns:
        List of WeatherRequestOut objects containing request information
        
    Raises:
        HTTPException: 500 for database errors
    """
    from .models import WeatherRequest
    from .db import get_db
    from fastapi import HTTPException
    
    db = next(get_db())
    
    try:
        requests = db.query(WeatherRequest).all()
        return requests
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch requests: {str(e)}")
    finally:
        db.close()

@app.get("/requests/{request_id}", response_model=WeatherDetailOut)
async def get_request(request_id: int) -> WeatherDetailOut:
    """
    Get detailed weather request information including location and snapshots.
    
    Args:
        request_id: ID of the weather request to retrieve
        
    Returns:
        WeatherDetailOut object containing request, location, and snapshot data
        
    Raises:
        HTTPException: 404 if request not found, 500 for database errors
    """
    from .models import WeatherRequest, Location, WeatherSnapshot
    from .db import get_db
    from fastapi import HTTPException
    
    db = next(get_db())
    
    try:
        # Get request with location
        db_request = db.query(WeatherRequest).filter(WeatherRequest.id == request_id).first()
        if not db_request:
            raise HTTPException(status_code=404, detail=f"Weather request {request_id} not found")
        
        # Get location
        db_location = db.query(Location).filter(Location.id == db_request.location_id).first()
        if not db_location:
            raise HTTPException(status_code=404, detail="Location not found")
        
        # Get snapshots
        snapshots = db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request_id).all()
        
        return WeatherDetailOut(
            request={
                "id": db_request.id,
                "location_id": db_request.location_id,
                "start_date": db_request.start_date.date() if db_request.start_date else None,
                "end_date": db_request.end_date.date() if db_request.end_date else None,
                "created_at": db_request.created_at
            },
            location={
                "id": db_location.id,
                "name": db_location.name,
                "country": db_location.country,
                "admin1": db_location.admin1,
                "latitude": db_location.latitude,
                "longitude": db_location.longitude
            },
            snapshots=[
                {
                    "id": s.id,
                    "observed_at": s.observed_at.date() if s.observed_at else None,
                    "temp_c": s.temp_c,
                    "precip_mm": s.precip_mm
                }
                for s in snapshots
            ]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch request details: {str(e)}")
    finally:
        db.close()

@app.put("/requests/{request_id}")
async def update_request(request_id: int, request: CreateRequest) -> Dict[str, Any]:
    """
    Update an existing weather request with new parameters and re-fetch data.
    
    Args:
        request_id: ID of the weather request to update
        request: CreateRequest object containing new location and date range information
        
    Returns:
        Dict containing request ID and update confirmation
        
    Raises:
        HTTPException: 400 if validation fails, 404 if request not found, 500 for server errors
    """
    from .services.geocode import GeocodingService
    from .services.weather import WeatherService
    from .models import WeatherRequest, Location, WeatherSnapshot
    from .db import get_db
    from fastapi import HTTPException
    from .utils.validation import validate_location_params, validate_dates
    import json
    from datetime import datetime
    
    try:
        # Validate location parameters
        validate_location_params(query=request.query, lat=request.lat, lon=request.lon)
        
        # Validate date range
        validate_dates(request.start_date, request.end_date, max_span_days=14)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    db = next(get_db())
    
    try:
        # Check if request exists
        db_request = db.query(WeatherRequest).filter(WeatherRequest.id == request_id).first()
        if not db_request:
            raise HTTPException(status_code=404, detail=f"Weather request {request_id} not found")
        
        location_info = None
        lat = request.lat
        lon = request.lon
        
        if request.query:
            # Geocode the query to get coordinates
            location_info = await GeocodingService.geocode_name(request.query)
            if not location_info:
                raise HTTPException(status_code=404, detail=f"Location '{request.query}' not found")
            
            lat = location_info["latitude"]
            lon = location_info["longitude"]
        else:
            # Get location info by coordinates
            location_info = await GeocodingService.get_location_by_coordinates(lat, lon)
            if not location_info:
                # Create basic location info from coordinates
                location_info = {
                    "name": f"Location at {lat}, {lon}",
                    "country": None,
                    "admin1": None,
                    "latitude": lat,
                    "longitude": lon
                }
        
        # Create or get location record (dedupe)
        db_location = db.query(Location).filter(
            Location.latitude == lat,
            Location.longitude == lon
        ).first()
        
        if not db_location:
            db_location = Location(
                name=location_info["name"],
                country=location_info.get("country"),
                admin1=location_info.get("admin1"),
                latitude=lat,
                longitude=lon
            )
            db.add(db_location)
            db.commit()
            db.refresh(db_location)
        
        # Update weather request
        db_request.location_id = db_location.id
        db_request.start_date = datetime.combine(request.start_date, datetime.min.time())
        db_request.end_date = datetime.combine(request.end_date, datetime.min.time())
        
        # Delete old snapshots
        db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request_id).delete()
        
        # Calculate days for forecast
        days_needed = (request.end_date - request.start_date).days + 1
        days_needed = min(days_needed, 16)  # Open-Meteo max is 16 days
        
        # Fetch new weather data and create snapshots
        weather_data = await WeatherService.fetch_forecast(lat, lon, days=days_needed)
        
        if weather_data and weather_data.get("daily"):
            for day_data in weather_data["daily"]:
                snapshot = WeatherSnapshot(
                    request_id=db_request.id,
                    observed_at=datetime.fromisoformat(day_data["time"].replace("Z", "+00:00")),
                    temp_c=day_data.get("temperature_2m_max"),
                    precip_mm=day_data.get("precipitation_sum"),
                    raw_json=json.dumps(day_data)
                )
                db.add(snapshot)
        
        db.commit()
        
        return {"request_id": db_request.id, "updated": True}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update weather request: {str(e)}")
    finally:
        db.close()

@app.delete("/requests/{request_id}")
async def delete_request(request_id: int) -> Dict[str, int]:
    """
    Delete a weather request and all associated snapshots.
    
    Args:
        request_id: ID of the weather request to delete
        
    Returns:
        Dict containing the deleted request ID
        
    Raises:
        HTTPException: 404 if request not found, 500 for database errors
    """
    from .models import WeatherRequest, WeatherSnapshot
    from .db import get_db
    from fastapi import HTTPException
    
    db = next(get_db())
    
    try:
        # Check if request exists
        db_request = db.query(WeatherRequest).filter(WeatherRequest.id == request_id).first()
        if not db_request:
            raise HTTPException(status_code=404, detail=f"Weather request {request_id} not found")
        
        # Delete snapshots first (due to foreign key constraint)
        db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request_id).delete()
        
        # Delete request
        db.delete(db_request)
        db.commit()
        
        return {"deleted": request_id}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete weather request: {str(e)}")
    finally:
        db.close()

@app.get("/export")
async def export_data(format: str = "json") -> Any:
    """
    Export all weather data in the specified format.
    
    Args:
        format: Export format - "csv", "json", or "md" (default: "json")
        
    Returns:
        FastAPI Response object with appropriate content type and headers for file download
        
    Raises:
        HTTPException: 400 if format is unsupported, 500 for export errors
    """
    from .services.export import ExportService
    from .db import get_db
    from .utils.validation import validate_export_format
    from fastapi import HTTPException
    
    try:
        # Validate export format
        if not validate_export_format(format):
            raise HTTPException(status_code=400, detail=f"Unsupported format: {format}. Supported formats: csv, json, md")
        
        db = next(get_db())
        
        try:
            # Export data using the export service
            response = ExportService.export_data(db, format)
            return response
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to export data: {str(e)}")
        finally:
            db.close()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
