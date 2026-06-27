"""
=========================================================================
File: mcp_client.py

Purpose
-------
This file connects the application to all MCP tool servers.

Why do we need this?
--------------------
The travel chatbot uses several real tools such as weather, places,
directions, currency, webpage fetch, and itinerary file saving.

Instead of connecting to these servers inside each agent, we centralize
MCP server loading here.

Used By
--------
tool_registry.py
ReAct Agent
Future tool-enabled specialist agents
=========================================================================
"""

# Import MCP client adapter
from langchain_mcp_adapters.client import MultiServerMCPClient


def get_mcp_server_config() -> dict:
    """
    Return MCP server configuration.

    Each server runs as a Python module using uv.
    """

    # Return all MCP server definitions
    return {
        "weather": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/weather_server.py"],
            "transport": "stdio",
        },
        "places": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/places_server.py"],
            "transport": "stdio",
        },
        "directions": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/directions_server.py"],
            "transport": "stdio",
        },
        "currency": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/currency_server.py"],
            "transport": "stdio",
        },
        "web_fetch": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/web_fetch_server.py"],
            "transport": "stdio",
        },
        "file": {
            "command": "uv",
            "args": ["run", "python", "app/mcp/servers/file_server.py"],
            "transport": "stdio",
        },
    }


async def load_all_mcp_tools():
    """
    Load all tools from all MCP servers.

    Returns:
        List of LangChain-compatible tools
    """

    # Create MCP client using server config
    client = MultiServerMCPClient(get_mcp_server_config())

    # Load all tools from all servers
    tools = await client.get_tools()

    # Return tools
    return tools