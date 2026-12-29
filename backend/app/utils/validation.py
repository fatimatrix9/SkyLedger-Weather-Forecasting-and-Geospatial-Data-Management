import re
from datetime import datetime, date
from typing import Optional, Tuple, Union

def validate_coordinates(lat: float, lon: float) -> bool:
    """
    Validate latitude and longitude coordinates
    
    Args:
        lat: Latitude value
        lon: Longitude value
        
    Returns:
        True if coordinates are valid, False otherwise
    """
    try:
        lat_float = float(lat)
        lon_float = float(lon)
        
        # Check latitude range (-90 to 90)
        if not -90 <= lat_float <= 90:
            return False
            
        # Check longitude range (-180 to 180)
        if not -180 <= lon_float <= 180:
            return False
            
        return True
    except (ValueError, TypeError):
        return False

def validate_date_string(date_str: str, format: str = "%Y-%m-%d") -> bool:
    """
    Validate date string format
    
    Args:
        date_str: Date string to validate
        format: Expected date format
        
    Returns:
        True if date string is valid, False otherwise
    """
    try:
        datetime.strptime(date_str, format)
        return True
    except ValueError:
        return False

def validate_datetime_string(datetime_str: str, format: str = "%Y-%m-%dT%H:%M:%S") -> bool:
    """
    Validate datetime string format
    
    Args:
        datetime_str: Datetime string to validate
        format: Expected datetime format
        
    Returns:
        True if datetime string is valid, False otherwise
    """
    try:
        datetime.strptime(datetime_str, format)
        return True
    except ValueError:
        return False

def parse_coordinates(coord_str: str) -> Optional[Tuple[float, float]]:
    """
    Parse coordinates from string format
    
    Args:
        coord_str: String in format "lat,lon" or "lat, lon"
        
    Returns:
        Tuple of (latitude, longitude) or None if invalid
    """
    try:
        # Remove whitespace and split by comma
        coords = coord_str.replace(" ", "").split(",")
        if len(coords) != 2:
            return None
            
        lat = float(coords[0])
        lon = float(coords[1])
        
        if validate_coordinates(lat, lon):
            return (lat, lon)
        return None
    except (ValueError, IndexError):
        return None

def validate_location_query(query: str) -> bool:
    """
    Validate location query string
    
    Args:
        query: Location query string
        
    Returns:
        True if query is valid, False otherwise
    """
    if not query or not isinstance(query, str):
        return False
        
    # Remove leading/trailing whitespace
    query = query.strip()
    
    # Check if it's empty after trimming
    if not query:
        return False
        
    # Check if it's too long (reasonable limit)
    if len(query) > 100:
        return False
        
    return True

def validate_export_format(format_str: str) -> bool:
    """
    Validate export format string
    
    Args:
        format_str: Export format string
        
    Returns:
        True if format is valid, False otherwise
    """
    valid_formats = ["csv", "json", "md"]
    return format_str.lower() in valid_formats

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file operations
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    
    # Ensure filename is not empty
    if not filename:
        filename = "export"
    
    return filename

def validate_date_range(start_date: Union[str, datetime, date], 
                       end_date: Union[str, datetime, date]) -> bool:
    """
    Validate that start_date is before end_date
    
    Args:
        start_date: Start date
        end_date: End date
        
    Returns:
        True if date range is valid, False otherwise
    """
    try:
        # Convert to datetime objects if they're strings
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        elif isinstance(start_date, date):
            start_date = datetime.combine(start_date, datetime.min.time())
            
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        elif isinstance(end_date, date):
            end_date = datetime.combine(end_date, datetime.min.time())
        
        return start_date <= end_date
    except (ValueError, TypeError):
        return False

def validate_dates(start_date: date, end_date: date, max_span_days: int = 14) -> None:
    """
    Validate date range with maximum span constraint
    
    Args:
        start_date: Start date
        end_date: End date
        max_span_days: Maximum allowed span in days (default: 14)
        
    Raises:
        ValueError: If start_date > end_date or span exceeds max_span_days
    """
    if start_date > end_date:
        raise ValueError("Start date must be before or equal to end date")
    
    span_days = (end_date - start_date).days
    if span_days > max_span_days:
        raise ValueError(f"Date span ({span_days} days) exceeds maximum allowed span ({max_span_days} days)")

def validate_location_params(query: Optional[str] = None, lat: Optional[float] = None, lon: Optional[float] = None) -> None:
    """
    Validate that either query or both lat and lon are provided
    
    Args:
        query: Location query string (optional)
        lat: Latitude value (optional)
        lon: Longitude value (optional)
        
    Raises:
        ValueError: If neither query nor both lat/lon are provided, or if only one coordinate is provided
    """
    has_query = query is not None and query.strip() != ""
    has_lat = lat is not None
    has_lon = lon is not None
    
    if not has_query and not (has_lat and has_lon):
        if has_lat or has_lon:
            raise ValueError("Both latitude and longitude must be provided together")
        else:
            raise ValueError("Either 'query' or both 'lat' and 'lon' must be provided")
