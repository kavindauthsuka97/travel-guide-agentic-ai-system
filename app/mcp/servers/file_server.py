"""
=========================================================================
File: file_server.py

Purpose
-------
This file creates a real MCP file server for saving travel itineraries.

Why do we need this?
--------------------
The travel chatbot may generate a useful itinerary that the user wants to
save. This tool saves the itinerary as a local Markdown file.

For safety, this server only saves files inside the "saved_itineraries"
folder. It does not allow arbitrary file paths.

Used By
--------
ReAct Agent
Future Synthesizer Agent
=========================================================================
"""

# Import Path for safe file handling
from pathlib import Path

# Import FastMCP server class
from mcp.server.fastmcp import FastMCP


# Create MCP server instance
mcp = FastMCP("file-server")


# Create safe output folder path
OUTPUT_DIR = Path("saved_itineraries")


# Make sure output folder exists
OUTPUT_DIR.mkdir(exist_ok=True)


def clean_session_id(session_id: str) -> str:
    """
    Clean session ID so it is safe for file names.

    Args:
        session_id: Chat session ID

    Returns:
        Safe session ID string
    """

    # Keep only safe characters
    safe_chars = []

    # Loop through each character
    for char in session_id:
        # Allow letters, numbers, dash, and underscore
        if char.isalnum() or char in ["-", "_"]:
            safe_chars.append(char)

    # Join safe characters
    cleaned = "".join(safe_chars)

    # Return cleaned ID or default if empty
    return cleaned or "default_session"


@mcp.tool()
def save_itinerary_markdown(session_id: str, itinerary_text: str) -> str:
    """
    Save itinerary text as a Markdown file.

    Args:
        session_id: Chat session ID
        itinerary_text: Itinerary content to save

    Returns:
        Saved file path
    """

    # Clean session ID for safe file name
    safe_session_id = clean_session_id(session_id)

    # Create file path inside safe output folder
    file_path = OUTPUT_DIR / f"itinerary_{safe_session_id}.md"

    # Write itinerary text to file
    file_path.write_text(itinerary_text, encoding="utf-8")

    # Return saved path
    return f"Itinerary saved successfully: {file_path}"


@mcp.tool()
def read_saved_itinerary(session_id: str) -> str:
    """
    Read a previously saved itinerary for the session.

    Args:
        session_id: Chat session ID

    Returns:
        Saved itinerary text or not-found message
    """

    # Clean session ID for safe file name
    safe_session_id = clean_session_id(session_id)

    # Create file path
    file_path = OUTPUT_DIR / f"itinerary_{safe_session_id}.md"

    # If file does not exist, return message
    if not file_path.exists():
        return f"No saved itinerary found for session: {safe_session_id}"

    # Read and return file content
    return file_path.read_text(encoding="utf-8")


# Run MCP server
if __name__ == "__main__":
    # Start server using stdio transport
    mcp.run(transport="stdio")