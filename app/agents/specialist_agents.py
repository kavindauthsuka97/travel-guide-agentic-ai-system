"""
=========================================================================
File: specialist_agents.py

Purpose
-------
This file contains MCP-enabled specialist travel agents.

Why do we need this?
--------------------
Each travel agent should have its own responsibility and only access the
tools it needs. This makes the system safer, cheaper, and easier to debug.

Used By
--------
LangGraph workflow
Supervisor-selected routing
FastAPI chat endpoint
=========================================================================
"""

# Import asyncio to run async MCP tool loading
import asyncio

# Import ReAct agent creator from LangGraph
from langgraph.prebuilt import create_react_agent

# Import shared LLM manager
from app.core.llm_manager import llm_manager

# Import MCP tool registry
from app.mcp.tool_registry import get_tools_for_agent

# Import context preparation helper
from app.utils.token_budget import prepare_context_for_agent


class MCPEnabledTravelAgent:
    """
    Base class for specialist agents with MCP tool access.
    """

    def __init__(self, agent_name: str, llm_type: str, system_prompt: str):
        """
        Create an MCP-enabled travel agent.
        """

        # Store agent name
        self.agent_name = agent_name

        # Store system prompt
        self.system_prompt = system_prompt

        # Select simple or reasoning model
        if llm_type == "simple":
            self.llm = llm_manager.get_simple_agent_llm(agent_name)
        else:
            self.llm = llm_manager.get_reasoning_agent_llm(agent_name)

    async def arun(self, user_message: str, memory_context: str = "") -> str:
        """
        Run the agent asynchronously with MCP tools.
        """

        # Load only tools allowed for this agent
        tools = await get_tools_for_agent(self.agent_name)

        # Create a ReAct-style tool-enabled agent
        agent = create_react_agent(
            model=self.llm,
            tools=tools,
        )

        # Prepare token-safe context
        prepared = prepare_context_for_agent(
            user_message=user_message,
            memory_context=memory_context,
            agent_name=self.agent_name,
        )

        # Build final prompt
        prompt = f"""
{self.system_prompt}

Tool usage rules:
- Use tools only when they are useful.
- Do not call tools unnecessarily.
- Do not invent live/current information.
- If a tool result is an estimate, say it is an estimate.
- If tool information is unavailable, answer with clear assumptions.

{prepared["context"]}
"""

        # Run the tool-enabled agent
        result = await agent.ainvoke(
            {
                "messages": [
                    ("user", prompt)
                ]
            }
        )

        # Get final message
        final_message = result["messages"][-1]

        # Return final text
        return final_message.content

    def run(self, user_message: str, memory_context: str = "") -> str:
        """
        Synchronous wrapper used by LangGraph.
        """

        # Run async logic from sync workflow
        return asyncio.run(
            self.arun(
                user_message=user_message,
                memory_context=memory_context,
            )
        )


# ---------------------------------------------------------------------
# Destination Agent
# Tools: weather, places, webpage fetch
# ---------------------------------------------------------------------

destination_agent = MCPEnabledTravelAgent(
    agent_name="destination",
    llm_type="simple",
    system_prompt="""
You are the Destination Recommendation Agent.

Your responsibility:
- Recommend suitable destinations or destination areas.
- Use weather tools when climate or travel season matters.
- Use places tools when attraction/location information is useful.
- Use webpage fetch when the user gives a URL or asks for public webpage information.
- Explain why each place matches the user request.
- Do not create a full itinerary unless asked.
""",
)


# ---------------------------------------------------------------------
# Accommodation Agent
# Tools: places, webpage fetch
# ---------------------------------------------------------------------

accommodation_agent = MCPEnabledTravelAgent(
    agent_name="accommodation",
    llm_type="simple",
    system_prompt="""
You are the Accommodation Agent.

Your responsibility:
- Suggest best areas or neighbourhoods to stay.
- Use places tools to identify areas, hotels, landmarks, or nearby locations.
- Use webpage fetch when the user gives a hotel or travel page URL.
- Explain pros and cons of each area.
- Do not claim live hotel availability or exact prices unless a tool provides them.
""",
)


# ---------------------------------------------------------------------
# Attraction Agent
# Tools: places, weather, webpage fetch
# ---------------------------------------------------------------------

attraction_agent = MCPEnabledTravelAgent(
    agent_name="attraction",
    llm_type="simple",
    system_prompt="""
You are the Attraction Agent.

Your responsibility:
- Suggest attractions, activities, food experiences, museums, beaches, temples, and parks.
- Use places tools to find real place information.
- Use weather tools when outdoor activity planning matters.
- Use webpage fetch when the user gives a URL or asks about a public page.
- Group suggestions clearly.
""",
)


# ---------------------------------------------------------------------
# Budget Agent
# Tools: currency, webpage fetch
# ---------------------------------------------------------------------

budget_agent = MCPEnabledTravelAgent(
    agent_name="budget",
    llm_type="reasoning",
    system_prompt="""
You are the Budget Estimation Agent.

Your responsibility:
- Estimate travel costs clearly.
- Use currency conversion tools when the user mentions currencies.
- Use webpage fetch when the user gives public pages with prices or fees.
- Break down costs into accommodation, food, transport, attractions, and emergency buffer.
- Do not present estimated prices as guaranteed.
""",
)


# ---------------------------------------------------------------------
# Itinerary Agent
# Tools: weather, places, directions, file save/read
# ---------------------------------------------------------------------

itinerary_agent = MCPEnabledTravelAgent(
    agent_name="itinerary",
    llm_type="reasoning",
    system_prompt="""
You are the Itinerary Planning Agent.

Your responsibility:
- Create practical day-by-day travel plans.
- Use places tools to find attractions and nearby locations.
- Use directions tools to estimate travel time and distance.
- Use weather tools when outdoor planning matters.
- Use file tools only if the user asks to save or read an itinerary.
- Keep the itinerary realistic and easy to follow.
""",
)


# ---------------------------------------------------------------------
# Agent registry
# ---------------------------------------------------------------------

SPECIALIST_AGENT_REGISTRY = {
    "destination": destination_agent,
    "accommodation": accommodation_agent,
    "attraction": attraction_agent,
    "budget": budget_agent,
    "itinerary": itinerary_agent,
}


def run_specialist_agent(
    agent_name: str,
    user_message: str,
    memory_context: str = "",
) -> str:
    """
    Run selected specialist agent.
    """

    # Get agent from registry
    agent = SPECIALIST_AGENT_REGISTRY.get(agent_name)

    # Return empty string if agent does not exist
    if agent is None:
        return ""

    # Run selected agent
    return agent.run(
        user_message=user_message,
        memory_context=memory_context,
    )