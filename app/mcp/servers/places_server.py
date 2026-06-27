"""
=========================================================================
File: places_server.py

Purpose
-------
This file creates a real MCP places/maps server.

Why do we need this?
--------------------
The travel chatbot needs location information such as attractions,
restaurants, hotels, museums, temples, beaches, and coordinates.

This version is robust because it accepts numeric values even if the LLM
sends them as strings.

Used By
--------
ReAct Agent
Specialist Agents
=========================================================================
"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("places-server")

HEADERS = {
    "User-Agent": "travel-guide-agentic-ai-v2/1.0"
}


def safe_int(value, default: int, minimum: int, maximum: int) -> int:
    """
    Convert value to int safely and keep it within range.
    """

    try:
        value = int(value)
    except Exception:
        value = default

    return max(minimum, min(value, maximum))


@mcp.tool()
async def geocode_place(place_name: str) -> str:
    """
    Convert a place name into latitude and longitude.
    """

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": place_name,
        "format": "json",
        "limit": 1,
        "addressdetails": 1,
    }

    async with httpx.AsyncClient(timeout=20, headers=HEADERS) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    if not data:
        return f"No location found for: {place_name}"

    result = data[0]

    return (
        f"Place: {result.get('display_name')}\n"
        f"Latitude: {result.get('lat')}\n"
        f"Longitude: {result.get('lon')}"
    )


@mcp.tool()
async def search_places(destination: str, place_type: str = "attractions", limit: int | str = 5) -> str:
    """
    Search places in or near a destination.
    """

    limit = safe_int(limit, default=5, minimum=1, maximum=10)

    query = f"{place_type} in {destination}"

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": query,
        "format": "json",
        "limit": limit,
        "addressdetails": 1,
    }

    async with httpx.AsyncClient(timeout=20, headers=HEADERS) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    if not data:
        return f"No places found for {place_type} in {destination}."

    lines = [f"Places found for '{place_type}' in {destination}:"]

    for index, item in enumerate(data, start=1):
        lines.append(
            f"{index}. {item.get('display_name')}\n"
            f"   Latitude: {item.get('lat')}, Longitude: {item.get('lon')}"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")