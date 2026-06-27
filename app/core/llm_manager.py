"""
=========================================================================
File: llm_manager.py

Purpose
-------
This file manages all LLM creation for the project.

Why do we need this?
--------------------
Different agents should not create Groq models manually. This file gives
each agent the correct model, temperature, and max output token limit.

This makes the system:
- cleaner
- easier to maintain
- easier to debug
- easier to change later
- better for token budgeting

Used By
--------
Supervisor Agent
Specialist Agents
ReAct Agent
Reflection Agent
Synthesizer Agent
Output Guardrail
=========================================================================
"""

# Import Groq chat model from LangChain
from langchain_groq import ChatGroq

# Import project settings
from app.core.config import settings

# Import token limit helper
from app.utils.token_budget import get_agent_output_token_limit


class LLMManager:
    """
    Central LLM manager for all agents.
    """

    def create_llm(
        self,
        model_name: str,
        agent_name: str,
        temperature: float,
    ) -> ChatGroq:
        """
        Create a Groq LLM with the correct settings.

        Args:
            model_name: Groq model name
            agent_name: Name of the agent using the model
            temperature: Creativity level

        Returns:
            Configured ChatGroq model
        """

        # Get max output tokens for this agent
        max_tokens = get_agent_output_token_limit(agent_name)

        # Create Groq model
        return ChatGroq(
            api_key=settings.groq_api_key,
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def get_supervisor_llm(self) -> ChatGroq:
        """
        Return model for supervisor routing.

        Supervisor should be fast and low-cost.
        """

        return self.create_llm(
            model_name=settings.fast_model,
            agent_name="supervisor",
            temperature=0.0,
        )

    def get_simple_agent_llm(self, agent_name: str) -> ChatGroq:
        """
        Return model for simple specialist agents.

        Used for:
        - destination
        - accommodation
        - attraction
        """

        return self.create_llm(
            model_name=settings.fast_model,
            agent_name=agent_name,
            temperature=0.3,
        )

    def get_reasoning_agent_llm(self, agent_name: str) -> ChatGroq:
        """
        Return stronger model for complex reasoning agents.

        Used for:
        - budget
        - itinerary
        - react
        - reflection
        - synthesizer
        """

        return self.create_llm(
            model_name=settings.reasoning_model,
            agent_name=agent_name,
            temperature=0.3,
        )

    def get_guardrail_llm(self) -> ChatGroq:
        """
        Return model for guardrail rewriting if needed.
        """

        return self.create_llm(
            model_name=settings.fast_model,
            agent_name="output_guardrail",
            temperature=0.0,
        )

    def get_default_llm(self, agent_name: str = "default") -> ChatGroq:
        """
        Return fallback model.
        """

        return self.create_llm(
            model_name=settings.default_model,
            agent_name=agent_name,
            temperature=0.2,
        )


# Create one shared LLM manager object
llm_manager = LLMManager()