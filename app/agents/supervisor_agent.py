"""
=========================================================================
File: supervisor_agent.py

Purpose
-------
This file contains the Supervisor Agent.

Why do we need this?
--------------------
The user may ask different types of travel questions. Instead of sending
every question to every agent, the Supervisor Agent decides which specialist
agents should run.

This reduces:
- cost
- latency
- unnecessary LLM calls
- unnecessary tool usage

Used By
--------
LangGraph workflow
FastAPI chat endpoint
=========================================================================
"""

# Import json to parse structured LLM output
import json

# Import list typing
from typing import List

# Import prompt template from LangChain
from langchain_core.prompts import ChatPromptTemplate

# Import shared LLM manager
from app.core.llm_manager import llm_manager


# Valid agent names allowed in this system
VALID_AGENTS = [
    "destination",
    "accommodation",
    "attraction",
    "budget",
    "itinerary",
    "react",
]


class SupervisorAgent:
    """
    Supervisor Agent for routing user queries to specialist agents.
    """

    def __init__(self):
        """
        Create supervisor LLM.
        """

        # Use fast model because routing is a classification task
        self.llm = llm_manager.get_supervisor_llm()

        # Create routing prompt
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """
You are the Supervisor Agent for a travel planning AI system.

Your job is to select which specialist agents should handle the user's request.

Available agents:

1. destination
Use when the user asks about destinations, where to go, travel style, culture, food,
or destination recommendations.

2. accommodation
Use when the user asks about hotels, where to stay, neighbourhoods, areas,
hostels, resorts, or accommodation advice.

3. attraction
Use when the user asks about places to visit, tourist attractions, activities,
restaurants, museums, temples, beaches, nature, or things to do.

4. budget
Use when the user asks about cost, budget, expenses, cheap travel, daily spending,
currency, flights, hotel cost, or affordability.

5. itinerary
Use when the user asks for a plan, schedule, day-by-day trip, route, travel order,
or multi-day travel plan.

6. react
Use when the request needs current/latest information, web lookup, MCP tools,
multi-step reasoning, unclear planning, comparison across sources, or tool-heavy planning.

Rules:
- Return ONLY valid JSON.
- Do not explain your answer.
- JSON format must be:
  {{"agents": ["destination", "budget"]}}
- Select one or more agents.
- Do not include agents that are not needed.
- If the request is a full trip plan, include destination, attraction, budget, itinerary.
- If the request asks for current/latest/live information, include react.
- If unsure, choose destination, attraction, budget, itinerary.
                    """,
                ),
                (
                    "human",
                    """
User request:
{user_message}

Return selected agents as JSON only.
                    """,
                ),
            ]
        )

    def parse_agents(self, raw_output: str) -> List[str]:
        """
        Parse selected agents from LLM output.

        Args:
            raw_output: Raw text returned by LLM

        Returns:
            List of valid selected agent names
        """

        try:
            # Try to convert LLM text to JSON
            data = json.loads(raw_output)

            # Get agents list from JSON
            agents = data.get("agents", [])

            # Keep only valid agent names
            selected_agents = [
                agent for agent in agents if agent in VALID_AGENTS
            ]

            # If no valid agents found, use safe default
            if not selected_agents:
                return ["destination", "attraction", "budget", "itinerary"]

            # Return selected agents
            return selected_agents

        except Exception:
            # If JSON parsing fails, use safe default route
            return ["destination", "attraction", "budget", "itinerary"]

    def route(self, user_message: str) -> List[str]:
        """
        Route user request to correct specialist agents.

        Args:
            user_message: Safe user message after input guardrail

        Returns:
            List of selected agent names
        """

        # Format prompt with user message
        chain = self.prompt | self.llm

        # Call LLM
        response = chain.invoke({"user_message": user_message})

        # Extract text content from response
        raw_output = response.content

        # Parse and return selected agents
        return self.parse_agents(raw_output)


# Create shared supervisor object
supervisor_agent = SupervisorAgent()