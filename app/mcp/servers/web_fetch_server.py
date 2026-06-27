"""
=========================================================================
File: web_fetch_server.py

Purpose
-------
This file creates a real MCP web fetch server.

Why do we need this?
--------------------
The travel chatbot sometimes needs to read public webpages.

This version is robust because it accepts max_chars as int or string.

Used By
--------
ReAct Agent
Destination Agent
Attraction Agent
Accommodation Agent
Budget Agent
=========================================================================
"""

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("web-fetch-server")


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
async def fetch_webpage_text(url: str, max_chars: int | str = 4000) -> str:
    """
    Fetch readable text from a public webpage.
    """

    max_chars = safe_int(max_chars, default=4000, minimum=500, maximum=8000)

    headers = {
        "User-Agent": "travel-guide-agentic-ai-v2/1.0"
    }

    async with httpx.AsyncClient(timeout=25, follow_redirects=True, headers=headers) as client:
        try:
            response = await client.get(url)
            response.raise_for_status()
        except Exception as error:
            return f"Could not fetch webpage. Error: {str(error)}"

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    cleaned_text = "\n".join(lines)

    if not cleaned_text:
        return "No readable webpage text found."

    return cleaned_text[:max_chars]


if __name__ == "__main__":
    mcp.run(transport="stdio")