"""
=========================================================================
File: directions_server.py

Purpose
-------
This file creates a real MCP directions server.

Why do we need this?
--------------------
The travel chatbot needs route distance and travel duration.

Used By
--------
ReAct Agent
Itinerary Agent
=========================================================================
"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("directions-server")

HEADERS = {
    "User-Agent": "travel-guide-agentic-ai-v2/1.0"
}


async def geocode_location(place_name: str) -> dict | None:
    """
    Convert a place name into coordinates.
    """

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": place_name,
        "format": "json",
        "limit": 1,
    }

    async with httpx.AsyncClient(timeout=20, headers=HEADERS) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    if not data:
        return None

    result = data[0]

    return {
        "lat": float(result["lat"]),
        "lon": float(result["lon"]),
        "display_name": result.get("display_name", place_name),
    }


@mcp.tool()
async def get_route_directions(origin: str, destination: str, travel_mode: str = "driving") -> str:
    """
    Get route distance and estimated duration between two places.
    """

    travel_mode = str(travel_mode).lower().strip()

    if travel_mode not in ["driving", "walking", "cycling"]:
        travel_mode = "driving"

    profile_map = {
        "driving": "driving",
        "walking": "foot",
        "cycling": "bike",
    }

    profile = profile_map.get(travel_mode, "driving")

    origin_geo = await geocode_location(origin)
    destination_geo = await geocode_location(destination)

    if origin_geo is None:
        return f"Could not find origin location: {origin}"

    if destination_geo is None:
        return f"Could not find destination location: {destination}"

    url = (
        f"https://router.project-osrm.org/route/v1/{profile}/"
        f"{origin_geo['lon']},{origin_geo['lat']};"
        f"{destination_geo['lon']},{destination_geo['lat']}"
    )

    params = {
        "overview": "false",
        "alternatives": "false",
        "steps": "false",
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    routes = data.get("routes", [])

    if not routes:
        return f"No route found from {origin} to {destination}."

    route = routes[0]

    distance_km = route["distance"] / 1000
    duration_min = route["duration"] / 60

    return (
        f"Route from {origin} to {destination}:\n"
        f"- Mode: {travel_mode}\n"
        f"- Distance: {distance_km:.1f} km\n"
        f"- Estimated duration: {duration_min:.0f} minutes\n"
        f"Note: This is an estimate and should be verified before travel."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")