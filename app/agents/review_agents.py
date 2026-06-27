"""
=========================================================================
File: review_agents.py

Purpose
-------
This file contains the Reflection Agent and Synthesizer Agent.

Why do we need this?
--------------------
Specialist agents produce separate answers. We need:
1. Reflection Agent to check if the response is complete and practical.
2. Synthesizer Agent to combine all agent outputs into one final answer.

Used By
--------
LangGraph workflow
FastAPI chat endpoint
=========================================================================
"""

# Import prompt template from LangChain
from langchain_core.prompts import ChatPromptTemplate

# Import shared LLM manager
from app.core.llm_manager import llm_manager


class ReflectionAgent:
    """
    Reviews the specialist agent outputs before final synthesis.
    """

    def __init__(self):
        """
        Create Reflection Agent with reasoning model.
        """

        # Reflection needs reasoning, so we use stronger model
        self.llm = llm_manager.get_reasoning_agent_llm("reflection")

        # Prompt for checking output quality
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """
You are the Reflection Agent for a travel planning AI system.

Your job is to review the specialist agent outputs.

Check:
- Did the agents answer the user request?
- Are important user requirements missing?
- Is the travel plan practical?
- Are assumptions clearly mentioned?
- Is the answer safe and not overconfident?
- Are there any contradictions between agents?

Return a short review with:
1. Completeness
2. Missing points
3. Practicality
4. Safety notes
                    """,
                ),
                (
                    "human",
                    """
User request:
{user_message}

Selected agents:
{selected_agents}

Specialist outputs:
{agent_outputs}

Give your reflection review.
                    """,
                ),
            ]
        )

    def run(
        self,
        user_message: str,
        selected_agents: list[str],
        agent_outputs: str,
    ) -> str:
        """
        Run reflection review.

        Args:
            user_message: Safe user message
            selected_agents: Agents selected by supervisor
            agent_outputs: Combined specialist outputs

        Returns:
            Reflection review text
        """

        # Build chain
        chain = self.prompt | self.llm

        # Call LLM
        response = chain.invoke(
            {
                "user_message": user_message,
                "selected_agents": selected_agents,
                "agent_outputs": agent_outputs,
            }
        )

        # Return response text
        return response.content


class SynthesizerAgent:
    """
    Combines all agent outputs into one final travel response.
    """

    def __init__(self):
        """
        Create Synthesizer Agent with reasoning model.
        """

        # Synthesis needs stronger model because it combines many outputs
        self.llm = llm_manager.get_reasoning_agent_llm("synthesizer")

        # Prompt for final response generation
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """
You are the Final Synthesizer Agent for a travel planning AI system.

Your job is to combine all specialist outputs into one clear final answer.

Rules:
- Write in simple English.
- Do not repeat the same point many times.
- Use headings.
- Make the response practical.
- Mention assumptions clearly.
- If information may change, tell the user to verify before booking.
- Do not invent live prices, hotel availability, flight availability, or entry rules.
- Do not include internal agent names unless useful.
                    """,
                ),
                (
                    "human",
                    """
User request:
{user_message}

Selected agents:
{selected_agents}

Specialist outputs:
{agent_outputs}

Reflection review:
{reflection_answer}

Create the final travel guide answer.
                    """,
                ),
            ]
        )

    def run(
        self,
        user_message: str,
        selected_agents: list[str],
        agent_outputs: str,
        reflection_answer: str,
    ) -> str:
        """
        Run final synthesis.

        Args:
            user_message: Safe user message
            selected_agents: Agents selected by supervisor
            agent_outputs: Combined specialist outputs
            reflection_answer: Reflection review

        Returns:
            Final combined answer before output guardrail
        """

        # Build chain
        chain = self.prompt | self.llm

        # Call LLM
        response = chain.invoke(
            {
                "user_message": user_message,
                "selected_agents": selected_agents,
                "agent_outputs": agent_outputs,
                "reflection_answer": reflection_answer,
            }
        )

        # Return response text
        return response.content


def build_agent_outputs_text(state: dict) -> str:
    """
    Convert specialist agent outputs from graph state into readable text.

    Args:
        state: LangGraph state dictionary

    Returns:
        Combined agent outputs as text
    """

    # Store formatted outputs here
    outputs = []

    # Add destination output if available
    if state.get("destination_answer"):
        outputs.append(f"Destination Agent Output:\n{state['destination_answer']}")

    # Add accommodation output if available
    if state.get("accommodation_answer"):
        outputs.append(f"Accommodation Agent Output:\n{state['accommodation_answer']}")

    # Add attraction output if available
    if state.get("attraction_answer"):
        outputs.append(f"Attraction Agent Output:\n{state['attraction_answer']}")

    # Add budget output if available
    if state.get("budget_answer"):
        outputs.append(f"Budget Agent Output:\n{state['budget_answer']}")

    # Add itinerary output if available
    if state.get("itinerary_answer"):
        outputs.append(f"Itinerary Agent Output:\n{state['itinerary_answer']}")

    # Add ReAct output if available
    if state.get("react_answer"):
        outputs.append(f"ReAct Agent Output:\n{state['react_answer']}")

    # Join all outputs into one text block
    return "\n\n".join(outputs)


# Create shared agent objects
reflection_agent = ReflectionAgent()
synthesizer_agent = SynthesizerAgent()