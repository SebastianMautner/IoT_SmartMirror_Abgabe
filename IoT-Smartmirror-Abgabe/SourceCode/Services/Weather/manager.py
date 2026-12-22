import json
from pathlib import Path

import requests
from rapidfuzz import fuzz
from Services.updater import update_display

GEOCODING_API = "https://geocoding-api.open-meteo.com/v1/search"
LOCATION_FILE = (
    Path(__file__).resolve().parents[3]
    / "Config"
    / "weather_location.json"
)

def resolve_location(city: str) -> list[dict]:
    if not city or len(city.strip()) < 2:
        return[]

    params = {
        "name": city.strip(),
        "count": 5,
        "language": "de"
    }

    try:
        response = requests.get(
            GEOCODING_API,
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException:
        return []
    except ValueError:
        return []

    results = data.get("results", [])

    if not isinstance(results, list):
        return []

    return [
        {
            "name": result.get("name"),
            "latitude": result.get("latitude"),
            "longitude": result.get("longitude"),
            "country": result.get("country"),
            "admin1": result.get("admin1"),
            "timezone": result.get("timezone")
        }
        for result in results
        if isinstance(result, dict)
    ]


def validate_location(location: dict) -> bool:
    if not isinstance(location, dict):
            return False

    # Required string fields
    required_strings = ("name", "country")

    for field in required_strings:
        value = location.get(field)

        if not isinstance(value, str) or not value.strip():
            return False

    # Validate latitude
    latitude = location.get("latitude")

    if (
        isinstance(latitude, bool)
        or not isinstance(latitude, (int, float))
        or not -90 <= latitude <= 90
    ):
        return False

    # Validate longitude
    longitude = location.get("longitude")

    if (  # noqa: SIM103
        isinstance(longitude, bool)
        or not isinstance(longitude, (int, float))
        or not -180 <= longitude <= 180
    ):
        return False

    return True


def save_location(lat: float, lon: float):
    location_data = {
        "latitude": lat,
        "longitude": lon
    }

    LOCATION_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = LOCATION_FILE.with_suffix(".tmp")

    try:
        temp_file.write_text(
            json.dumps(location_data, indent=4),
            encoding="utf-8"
        )

        temp_file.replace(LOCATION_FILE)

    except Exception:
        if temp_file.exists():
            temp_file.unlink()
        raise

def resolve_city_candidates(candidates: list[str]) -> list[dict]:
    results = []
    seen = set()

    for candidate in candidates:
        if not isinstance(candidate, str):
            continue

        candidate = candidate.strip().casefold()

        if len(candidate) < 2 or candidate in seen:
            continue

        seen.add(candidate)

        locations = resolve_location(candidate)

        for location in locations:
            if validate_location(location):
                results.append({
                    "input": candidate,
                    "location": location
                })

    return results

def compare_city_names(
    recognized_name: str,
    geocoded_name: str
) -> int:

    return fuzz.ratio(
        recognized_name.casefold(),
        geocoded_name.casefold()
    )

def select_best_location(candidates: list[str]) -> dict | None:
    for candidate in candidates:
        if not isinstance(candidate, str):
            continue

        candidate = candidate.strip()

        if len(candidate) < 2:
            continue

        locations = resolve_location(candidate)

        for location in locations:
            if validate_location(location):
                return location

    return None

def weather_core(candidates: list[str]) -> tuple[bool, str]:
    final = select_best_location(candidates)

    if final is None:
        return (False, "Location could not be determined unambigously")

    lat = final["latitude"]
    lon = final["longitude"]

    if not isinstance(lat, (int, float)) or isinstance(lat, bool):
        return (False, f"Invalid latitude; {lat}")

    if not isinstance(lon, (int, float)) or isinstance(lon, bool):
        return (False, f"Invalid longitude; {lon}")

    try:
        save_location(lat, lon)
    except OSError:
        return (False, "Could not access the location file")

    if not update_display():
        return (False, "Display could not be updated")

    return (True, f"Weather update successful for {final['name']}")
