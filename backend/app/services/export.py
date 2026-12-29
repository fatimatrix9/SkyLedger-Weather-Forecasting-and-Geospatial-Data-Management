import csv
import json
import io
from typing import List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import Response
from ..models import WeatherRequest, Location, WeatherSnapshot

class ExportService:
    """Service for exporting weather data in various formats"""
    
    @staticmethod
    def export_data(db: Session, format: str) -> Response:
        """
        Export all weather requests and snapshots in the specified format
        
        Args:
            db: Database session
            format: Export format ('csv', 'json', or 'md')
            
        Returns:
            FastAPI Response with appropriate content and headers
        """
        if format.lower() == 'csv':
            return ExportService._export_csv(db)
        elif format.lower() == 'json':
            return ExportService._export_json(db)
        elif format.lower() == 'md':
            return ExportService._export_markdown(db)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    @staticmethod
    def _export_csv(db: Session) -> Response:
        """Export data to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "Request ID", "Location Name", "Country", "Admin1", "Latitude", "Longitude",
            "Start Date", "End Date", "Created At", "Snapshot ID", "Observed At",
            "Temperature (°C)", "Precipitation (mm)"
        ])
        
        # Get all requests with locations and snapshots
        requests = db.query(WeatherRequest).join(Location).all()
        
        for request in requests:
            location = request.location
            snapshots = db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request.id).all()
            
            if snapshots:
                for snapshot in snapshots:
                    writer.writerow([
                        request.id,
                        location.name,
                        location.country or "",
                        location.admin1 or "",
                        location.latitude,
                        location.longitude,
                        request.start_date.date() if request.start_date else "",
                        request.end_date.date() if request.end_date else "",
                        request.created_at.strftime('%Y-%m-%d %H:%M:%S') if request.created_at else "",
                        snapshot.id,
                        snapshot.observed_at.strftime('%Y-%m-%d') if snapshot.observed_at else "",
                        snapshot.temp_c or "",
                        snapshot.precip_mm or ""
                    ])
            else:
                # Write request without snapshots
                writer.writerow([
                    request.id,
                    location.name,
                    location.country or "",
                    location.admin1 or "",
                    location.latitude,
                    location.longitude,
                    request.start_date.date() if request.start_date else "",
                    request.end_date.date() if request.end_date else "",
                    request.created_at.strftime('%Y-%m-%d %H:%M:%S') if request.created_at else "",
                    "", "", "", ""
                ])
        
        content = output.getvalue()
        output.close()
        
        return Response(
            content=content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            }
        )
    
    @staticmethod
    def _export_json(db: Session) -> Response:
        """Export data to JSON format"""
        # Get all requests with locations and snapshots
        requests = db.query(WeatherRequest).join(Location).all()
        
        export_data = {
            "exported_at": datetime.now().isoformat(),
            "total_requests": len(requests),
            "requests": []
        }
        
        for request in requests:
            location = request.location
            snapshots = db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request.id).all()
            
            request_data = {
                "id": request.id,
                "location": {
                    "id": location.id,
                    "name": location.name,
                    "country": location.country,
                    "admin1": location.admin1,
                    "latitude": location.latitude,
                    "longitude": location.longitude
                },
                "start_date": request.start_date.date().isoformat() if request.start_date else None,
                "end_date": request.end_date.date().isoformat() if request.end_date else None,
                "created_at": request.created_at.isoformat() if request.created_at else None,
                "snapshots": [
                    {
                        "id": snapshot.id,
                        "observed_at": snapshot.observed_at.date().isoformat() if snapshot.observed_at else None,
                        "temp_c": snapshot.temp_c,
                        "precip_mm": snapshot.precip_mm,
                        "raw_json": json.loads(snapshot.raw_json) if snapshot.raw_json else None
                    }
                    for snapshot in snapshots
                ]
            }
            
            export_data["requests"].append(request_data)
        
        return Response(
            content=json.dumps(export_data, indent=2),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            }
        )
    
    @staticmethod
    def _export_markdown(db: Session) -> Response:
        """Export data to Markdown format"""
        output = []
        output.append("# Weather Data Export")
        output.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Get all requests with locations and snapshots
        requests = db.query(WeatherRequest).join(Location).all()
        
        if not requests:
            output.append("No weather requests found.")
            content = "\n".join(output)
            return Response(
                content=content,
                media_type="text/markdown",
                headers={
                    "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
                }
            )
        
        output.append(f"Total requests: {len(requests)}")
        output.append("")
        
        for request in requests:
            location = request.location
            snapshots = db.query(WeatherSnapshot).filter(WeatherSnapshot.request_id == request.id).all()
            
            output.append(f"## Request {request.id}: {location.name}")
            output.append(f"**Location:** {location.name}, {location.country or 'Unknown'}")
            output.append(f"**Coordinates:** {location.latitude}, {location.longitude}")
            output.append(f"**Date Range:** {request.start_date.date() if request.start_date else 'N/A'} to {request.end_date.date() if request.end_date else 'N/A'}")
            output.append(f"**Created:** {request.created_at.strftime('%Y-%m-%d %H:%M:%S') if request.created_at else 'N/A'}")
            output.append("")
            
            if snapshots:
                output.append("### Weather Snapshots")
                output.append("| Date | Temperature (°C) | Precipitation (mm) |")
                output.append("|------|------------------|-------------------|")
                
                for snapshot in snapshots:
                    output.append(
                        f"| {snapshot.observed_at.date() if snapshot.observed_at else 'N/A'} | "
                        f"{snapshot.temp_c or 'N/A'} | "
                        f"{snapshot.precip_mm or 'N/A'} |"
                    )
            else:
                output.append("*No weather snapshots available*")
            
            output.append("")
            output.append("---")
            output.append("")
        
        content = "\n".join(output)
        
        return Response(
            content=content,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename=weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            }
        )
