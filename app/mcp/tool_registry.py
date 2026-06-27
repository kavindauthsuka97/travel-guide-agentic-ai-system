"""
=========================================================================
File: tool_registry.py

Purpose
-------
This file controls which MCP tools each agent is allowed to use.

Why do we need this?
--------------------
Not every agent should access every tool. For example, the Budget Agent
needs currency tools, but it does not need file-saving tools.

This follows the principle of least privilege:
Each agent only gets the tools it actually needs.

Used By
--------
ReAct Agent
Future tool-enabled specialist agents
=========================================================================
"""

# Import all MCP tools loader
from app.mcp.mcp_client import load_all_mcp_tools


# Agent-to-tool mapping.
# Tool names must match the MCP function names from server files.
AGENT_ALLOWED_TOOLS = {
    "destination": {
        "get_weather_forecast",
        "search_places",
        "fetch_webpage_text",
        #"check_travel_safety",
    },
    "accommodation": {
        "search_places",
        "fetch_webpage_text",
    },
    "attraction": {
        "search_places",
        "get_weather_forecast",
        "fetch_webpage_text",
    },
    "budget": {
        "convert_currency",
        "fetch_webpage_text",
    },
    "itinerary": {
        "get_weather_forecast",
        "search_places",
        "get_route_directions",
        "save_itinerary_markdown",
        "read_saved_itinerary",
    },
    "react": {
        "get_weather_forecast",
        "geocode_place",
        "search_places",
        "get_route_directions",
        "convert_currency",
        "fetch_webpage_text",
        "save_itinerary_markdown",
        "read_saved_itinerary",
    },
}


async def get_tools_for_agent(agent_name: str):
    """
    Return approved MCP tools for one agent.

    Args:
        agent_name: Name of the agent

    Returns:
        Filtered list of tools
    """

    # Load all tools from all MCP servers
    all_tools = await load_all_mcp_tools()

    # Get allowed tool names for this agent
    allowed_names = AGENT_ALLOWED_TOOLS.get(agent_name, set())

    # Filter tools by allowed names
    allowed_tools = [
        tool for tool in all_tools if tool.name in allowed_names
    ]

    # Return filtered tools
    return allowed_tools


async def get_all_tool_names() -> list[str]:
    """
    Return all available MCP tool names.

    Useful for testing.
    """

    # Load all tools
    all_tools = await load_all_mcp_tools()

    # Return tool names
    return [tool.name for tool in all_tools]


async def get_agent_tool_names(agent_name: str) -> list[str]:
    """
    Return tool names allowed for one agent.

    Useful for debugging.
    """

    # Load allowed tools
    tools = await get_tools_for_agent(agent_name)

    # Return tool names
    return [tool.name for tool in tools]