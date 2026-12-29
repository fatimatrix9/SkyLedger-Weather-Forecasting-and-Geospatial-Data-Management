import httpx
from typing import Optional, Dict, Any, Union
from ..utils.validation import validate_coordinates

class GeocodingService:
    """Service for geocoding locations using Open-Meteo API"""
    
    BASE_URL = "https://geocoding-api.open-meteo.com/v1"
    
    @staticmethod
    async def search_location(query: str) -> Optional[Dict[str, Any]]:
        """
        Search for a location by name
        
        Args:
            query: Location name to search for
            
        Returns:
            Location data or None if not found
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{GeocodingService.BASE_URL}/search",
                    params={"name": query, "count": 1, "language": "en", "format": "json"}
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("results") and len(data["results"]) > 0:
                    result = data["results"][0]
                    return {
                        "name": result.get("name"),
                        "latitude": result.get("latitude"),
                        "longitude": result.get("longitude"),
                        "country": result.get("country"),
                        "state": result.get("admin1"),
                        "raw_data": result
                    }
                return None
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                return None
            except Exception as e:
                print(f"Error during geocoding: {e}")
                return None
    
    @staticmethod
    async def get_location_by_coordinates(lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """
        Get location information by coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Location data or None if not found
        """
        if not validate_coordinates(lat, lon):
            return None
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{GeocodingService.BASE_URL}/reverse",
                    params={"latitude": lat, "longitude": lon, "language": "en", "format": "json"}
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("name"):
                    return {
                        "name": data.get("name"),
                        "latitude": lat,
                        "longitude": lon,
                        "country": data.get("country"),
                        "state": data.get("admin1"),
                        "raw_data": data
                    }
                return None
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                return None
            except Exception as e:
                print(f"Error during reverse geocoding: {e}")
                return None

    @staticmethod
    async def geocode_name(name: str) -> Union[Dict[str, Any], None]:
        """
        Geocode a location name using Open-Meteo API
        
        Args:
            name: Location name to geocode
            
        Returns:
            Dictionary with location data or None if not found
            Format: {"name", "country", "admin1", "latitude", "longitude"}
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{GeocodingService.BASE_URL}/search",
                    params={"name": name, "count": 1, "language": "en", "format": "json"}
                )
                response.raise_for_status()
                data = response.json()
                
                if data.get("results") and len(data["results"]) > 0:
                    result = data["results"][0]
                    return {
                        "name": result.get("name"),
                        "country": result.get("country"),
                        "admin1": result.get("admin1"),
                        "latitude": result.get("latitude"),
                        "longitude": result.get("longitude")
                    }
                return None
                
            except httpx.HTTPStatusError as e:
                print(f"HTTP error occurred: {e}")
                return None
            except Exception as e:
                print(f"Error during geocoding: {e}")
                return None
