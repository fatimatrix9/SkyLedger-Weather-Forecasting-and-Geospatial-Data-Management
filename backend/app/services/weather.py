import httpx
import json
from typing import Optional, Dict, Any
from datetime import datetime
from ..utils.validation import validate_coordinates

class WeatherService:
    """Service for fetching weather data using Open-Meteo API"""
    
    BASE_URL = "https://api.open-meteo.com/v1"
    
    @staticmethod
    async def get_current_weather(lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get current weather data for given coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Weather data or None if error occurs
        """
        if not validate_coordinates(lat, lon):
            return None
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{WeatherService.BASE_URL}/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current": "temperature_2m,relative_humidity_2m,pressure_msl,wind_speed_10m,wind_direction_10m,weather_code",
                        "timezone": "auto"
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                current = data.get("current", {})
                if current:
                    return {
                        "temperature": current.get("temperature_2m"),
                        "humidity": current.get("relative_humidity_2m"),
                        "pressure": current.get("pressure_msl"),
                        "wind_speed": current.get("wind_speed_10m"),
                        "wind_direction": current.get("wind_direction_10m"),
                        "weather_code": current.get("weather_code"),
                        "description": WeatherService._get_weather_description(current.get("weather_code")),
                        "recorded_at": datetime.fromisoformat(current.get("time").replace("Z", "+00:00")),
                        "raw_data": data
                    }
                return None
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                return None
            except Exception as e:
                print(f"Error fetching weather data: {e}")
                return None
    
    @staticmethod
    async def get_weather_forecast(lat: float, lon: float, days: int = 7) -> Optional[Dict[str, Any]]:
        """
        Get weather forecast for given coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            days: Number of days to forecast (1-16)
            
        Returns:
            Forecast data or None if error occurs
        """
        if not validate_coordinates(lat, lon) or not 1 <= days <= 16:
            return None
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{WeatherService.BASE_URL}/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
                        "timezone": "auto",
                        "forecast_days": days
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "forecast": data.get("daily", {}),
                    "raw_data": data
                }
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                return None
            except Exception as e:
                print(f"Error fetching forecast data: {e}")
                return None
    
    @staticmethod
    def _get_weather_description(code: int) -> str:
        """Convert weather code to human-readable description"""
        weather_codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            77: "Snow grains",
            80: "Slight rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Slight snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail"
        }
        return weather_codes.get(code, "Unknown")

    @staticmethod
    async def fetch_forecast(lat: float, lon: float, days: int = 5) -> Dict[str, Any]:
        """
        Fetch weather forecast for given coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            days: Number of days to forecast (default: 5)
            
        Returns:
            Dictionary with "current" and "daily" weather data
        """
        if not validate_coordinates(lat, lon):
            raise ValueError("Invalid coordinates")
            
        if not 1 <= days <= 16:
            raise ValueError("Days must be between 1 and 16")
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{WeatherService.BASE_URL}/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current_weather": "true",
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
                        "timezone": "auto",
                        "forecast_days": days
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                # Process current weather
                current_weather = data.get("current_weather", {})
                current = {
                    "temperature": current_weather.get("temperature"),
                    "time": current_weather.get("time"),
                    "weathercode": current_weather.get("weathercode")
                }
                
                # Process daily forecast
                daily_data = data.get("daily", {})
                daily = []
                
                if daily_data:
                    times = daily_data.get("time", [])
                    max_temps = daily_data.get("temperature_2m_max", [])
                    min_temps = daily_data.get("temperature_2m_min", [])
                    precip = daily_data.get("precipitation_sum", [])
                    
                    for i in range(len(times)):
                        daily.append({
                            "time": times[i],
                            "temperature_2m_max": max_temps[i] if i < len(max_temps) else None,
                            "temperature_2m_min": min_temps[i] if i < len(min_temps) else None,
                            "precipitation_sum": precip[i] if i < len(precip) else None
                        })
                
                return {
                    "current": current,
                    "daily": daily
                }
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                raise Exception(f"Failed to fetch weather data: {e}")
            except Exception as e:
                print(f"Error fetching forecast data: {e}")
                raise Exception(f"Failed to fetch weather data: {e}")
