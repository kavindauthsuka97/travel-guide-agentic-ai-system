"""
=========================================================================
File: react_agent.py

Purpose
-------
This file contains the ReAct Agent for the travel chatbot.

Why do we need this?
--------------------
Specialist agents handle predictable tasks such as destination, budget,
or itinerary planning.

The ReAct Agent handles complex tool-based tasks where the system must:
1. Reason about what information is needed
2. Select the correct MCP tool
3. Observe the tool result
4. Continue reasoning if needed
5. Return a final useful answer

Used By
--------
LangGraph workflow
MCP tool registry
=========================================================================
"""

# Import asyncio so we can run async MCP tool loading from sync workflow
import asyncio

# Import ReAct agent creator from LangGraph
from langgraph.prebuilt import create_react_agent

# Import LLM manager
from app.core.llm_manager import llm_manager

# Import MCP tool registry
from app.mcp.tool_registry import get_tools_for_agent


class ReActTravelAgent:
    """
    ReAct Agent for complex travel reasoning and MCP tool usage.
    """

    def __init__(self):
        """
        Create the ReAct agent manager.

        We create the LLM here, but tools are loaded at runtime because
        MCP tools are async and may depend on server startup.
        """

        # Use stronger reasoning model for tool reasoning
        self.llm = llm_manager.get_reasoning_agent_llm("react")

    async def arun(
        self,
        user_message: str,
        memory_context: str = "",
        session_id: str = "default",
    ) -> str:
        """
        Run ReAct Agent asynchronously.

        Args:
            user_message: Safe user request after input guardrail
            memory_context: Previous conversation memory for same session
            session_id: Current chat session ID

        Returns:
            Final ReAct answer as text
        """

        # Load only tools allowed for ReAct Agent
        tools = await get_tools_for_agent("react")

        # Create ReAct agent with LLM and MCP tools
        agent = create_react_agent(
            model=self.llm,
            tools=tools,
        )

        # Build prompt for the ReAct agent
        prompt = f"""
You are the ReAct Agent for a travel planning chatbot.

You can use real MCP tools for:
- weather forecasts
- place search and geocoding
- route directions
- currency conversion
- webpage reading
- itinerary file saving

Important rules:
- Use tools only when they are useful.
- Do not call tools unnecessarily.
- Do not invent live prices, hotel availability, flight availability, weather, entry rules, or opening hours.
- If a tool provides an estimate, clearly say it is an estimate.
- Prefer official or public sources when reading webpages.
- Give safe and legal travel advice only.
- If the user asks to save an itinerary, use this session_id: {session_id}

Memory context:
{memory_context}

User request:
{user_message}
"""

        # Run the ReAct agent
        result = await agent.ainvoke(
            {
                "messages": [
                    ("user", prompt)
                ]
            }
        )

        # Get the final message from the ReAct result
        final_message = result["messages"][-1]

        # Return final response content
        return final_message.content

    def run(
        self,
        user_message: str,
        memory_context: str = "",
        session_id: str = "default",
    ) -> str:
        """
        Synchronous wrapper for LangGraph workflow.

        Args:
            user_message: Safe user request after input guardrail
            memory_context: Previous conversation memory for same session
            session_id: Current chat session ID

        Returns:
            Final ReAct answer as text
        """

        # Run async ReAct logic from normal sync code
        return asyncio.run(
            self.arun(
                user_message=user_message,
                memory_context=memory_context,
                session_id=session_id,
            )
        )


# Create one shared ReAct agent object
react_agent = ReActTravelAgent()