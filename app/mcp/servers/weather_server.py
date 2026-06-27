"""
=========================================================================
File: weather_server.py

Purpose
-------
This file creates a real MCP weather server.

Why do we need this?
--------------------
The travel chatbot needs real weather forecast information.

This version is robust because it accepts days as int or string.

Used By
--------
ReAct Agent
Destination Agent
Itinerary Agent
=========================================================================
"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather-server")


def safe_int(value, default: int, minimum: int, maximum: int) -> int:
    """
    Convert value to int safely and keep it within range.
    """

    try:
        value = int(value)
    except Exception:
        value = default

    return max(minimum, min(value, maximum))


async def geocode_location(location: str) -> dict | None:
    """
    Convert a location name into latitude and longitude.
    """

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    results = data.get("results", [])

    if not results:
        return None

    return results[0]


@mcp.tool()
async def get_weather_forecast(location: str, days: int | str = 3) -> str:
    """
    Get real weather forecast for a travel destination.
    """

    days = safe_int(days, default=3, minimum=1, maximum=7)

    place = await geocode_location(location)

    if place is None:
        return f"Could not find weather location for: {location}"

    latitude = place["latitude"]
    longitude = place["longitude"]
    place_name = place.get("name", location)

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
        "forecast_days": days,
        "timezone": "auto",
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    daily = data.get("daily", {})

    dates = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    rain_probs = daily.get("precipitation_probability_max", [])

    forecast_lines = [f"Weather forecast for {place_name}:"]

    for index, date in enumerate(dates):
        forecast_lines.append(
            f"- {date}: {min_temps[index]}°C to {max_temps[index]}°C, "
            f"rain chance {rain_probs[index]}%"
        )

    return "\n".join(forecast_lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")