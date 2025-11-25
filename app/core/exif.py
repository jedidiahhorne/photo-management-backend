"""EXIF data extraction utilities."""
from io import BytesIO
from typing import Any

import exifread
from PIL import Image

from app.core.storage import get_file_content


def extract_exif_data(file_content: bytes) -> dict[str, Any]:
    """
    Extract EXIF data from image file content.

    Returns:
        Dictionary containing EXIF metadata including GPS coordinates
    """
    exif_data: dict[str, Any] = {}

    try:
        # Try using exifread for detailed EXIF data
        tags = exifread.process_file(BytesIO(file_content), details=False)
        
        # Extract GPS coordinates
        if "GPS GPSLatitude" in tags and "GPS GPSLatitudeRef" in tags:
            lat = _convert_to_degrees(tags["GPS GPSLatitude"].values)
            if tags["GPS GPSLatitudeRef"].values == "S":
                lat = -lat
            exif_data["latitude"] = lat

        if "GPS GPSLongitude" in tags and "GPS GPSLongitudeRef" in tags:
            lon = _convert_to_degrees(tags["GPS GPSLongitude"].values)
            if tags["GPS GPSLongitudeRef"].values == "W":
                lon = -lon
            exif_data["longitude"] = lon

        # Extract other useful metadata
        if "EXIF DateTimeOriginal" in tags:
            exif_data["date_taken"] = str(tags["EXIF DateTimeOriginal"])
        elif "Image DateTime" in tags:
            exif_data["date_taken"] = str(tags["Image DateTime"])

        if "EXIF Make" in tags:
            exif_data["camera_make"] = str(tags["EXIF Make"])
        if "EXIF Model" in tags:
            exif_data["camera_model"] = str(tags["EXIF Model"])

    except Exception:
        # Fallback to PIL for basic EXIF
        try:
            image = Image.open(BytesIO(file_content))
            exif = image.getexif()
            
            if exif:
                # GPS Info (tag 34853)
                gps_info = exif.get(34853)
                if gps_info:
                    lat_ref = gps_info.get(1, "N")
                    lat_data = gps_info.get(2)
                    lon_ref = gps_info.get(3, "E")
                    lon_data = gps_info.get(4)
                    
                    if lat_data:
                        lat = _convert_to_degrees(lat_data)
                        if lat_ref == "S":
                            lat = -lat
                        exif_data["latitude"] = lat
                    
                    if lon_data:
                        lon = _convert_to_degrees(lon_data)
                        if lon_ref == "W":
                            lon = -lon
                        exif_data["longitude"] = lon

                # DateTime (tag 306)
                if 306 in exif:
                    exif_data["date_taken"] = exif[306]
        except Exception:
            pass

    return exif_data


def _convert_to_degrees(value: tuple | list) -> float:
    """Convert GPS coordinate from degrees/minutes/seconds to decimal degrees."""
    if isinstance(value, (list, tuple)) and len(value) == 3:
        d, m, s = value
        return float(d) + float(m) / 60.0 + float(s) / 3600.0
    return 0.0

