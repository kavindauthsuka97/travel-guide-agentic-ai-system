"""
=========================================================================
File: travel_graph.py

Purpose
-------
This file builds the main LangGraph workflow for the travel guide chatbot.

Why do we need this?
--------------------
LangGraph lets us connect multiple steps into one controlled workflow.

The workflow is:
1. Input guardrail
2. Load session memory
3. Supervisor routing
4. Specialist agents
5. Reflection
6. Synthesis
7. Output guardrail

Used By
--------
FastAPI chat endpoint
Streaming endpoint later
=========================================================================
"""

# Import StateGraph and END from LangGraph
from langgraph.graph import StateGraph, END

# Import shared graph state type
from app.graph.state import TravelGraphState

# Import input guardrail
from app.guardrails.input_guardrail import input_guardrail

# Import output guardrail
from app.guardrails.output_guardrail import output_guardrail

# Import memory store
from app.memory.memory_store import memory_store

# Import settings
from app.core.config import settings

# Import supervisor agent
from app.agents.supervisor_agent import supervisor_agent

# Import specialist agent runner
from app.agents.specialist_agents import run_specialist_agent

# Import ReAct Agent
from app.agents.react_agent import react_agent

# Import review and synthesis agents
from app.agents.review_agents import (
    reflection_agent,
    synthesizer_agent,
    build_agent_outputs_text,
)


def input_guardrail_node(state: TravelGraphState) -> dict:
    """
    Run input guardrail on the original user message.
    """

    # Get original user message from state
    user_message = state.get("user_message", "")

    # Run input guardrail
    result = input_guardrail.run(user_message)

    # Return updated state values
    return {
        "safe_message": result.safe_message,
        "pii_detected": result.pii_detected,
        "prompt_injection_detected": result.prompt_injection_detected,
        "unsafe_travel_request_detected": result.unsafe_travel_request_detected,
        "input_blocked": result.blocked,
        "input_guardrail_reason": result.reason,
    }


def should_continue_after_input_guardrail(state: TravelGraphState) -> str:
    """
    Decide whether to continue workflow or stop after input guardrail.
    """

    # If input is blocked, go directly to blocked response
    if state.get("input_blocked", False):
        return "blocked_response"

    # Otherwise continue to memory loading
    return "load_memory"


def blocked_response_node(state: TravelGraphState) -> dict:
    """
    Create safe response when input is blocked.
    """

    # Get block reason
    reason = state.get("input_guardrail_reason", "Input blocked.")

    # Create safe response
    answer = (
        "Sorry, I cannot process that request. "
        f"Reason: {reason}"
    )

    # Return final answer
    return {
        "raw_final_answer": answer,
        "final_answer": answer,
        "output_pii_found": False,
        "unsafe_advice_found": False,
    }


def load_memory_node(state: TravelGraphState) -> dict:
    """
    Load previous conversation memory for the same session_id.
    """

    # Get session ID
    session_id = state.get("session_id", "default-session")

    # Load memory context from database
    memory_context = memory_store.get_memory_context(
        session_id=session_id,
        limit=settings.memory_message_limit,
    )

    # Return memory context
    return {
        "memory_context": memory_context,
    }


def supervisor_node(state: TravelGraphState) -> dict:
    """
    Run Supervisor Agent to select required specialist agents.
    """

    # Get safe message
    safe_message = state.get("safe_message", "")

    # Route message to specialist agents
    selected_agents = supervisor_agent.route(safe_message)

    # Return selected agents
    return {
        "selected_agents": selected_agents,
    }


def destination_node(state: TravelGraphState) -> dict:
    """
    Run Destination Agent if selected.
    """

    # Check if destination agent is selected
    if "destination" not in state.get("selected_agents", []):
        return {}

    # Run destination agent
    answer = run_specialist_agent(
        agent_name="destination",
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
    )

    # Return agent answer
    return {
        "destination_answer": answer,
    }


def accommodation_node(state: TravelGraphState) -> dict:
    """
    Run Accommodation Agent if selected.
    """

    # Check if accommodation agent is selected
    if "accommodation" not in state.get("selected_agents", []):
        return {}

    # Run accommodation agent
    answer = run_specialist_agent(
        agent_name="accommodation",
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
    )

    # Return agent answer
    return {
        "accommodation_answer": answer,
    }


def attraction_node(state: TravelGraphState) -> dict:
    """
    Run Attraction Agent if selected.
    """

    # Check if attraction agent is selected
    if "attraction" not in state.get("selected_agents", []):
        return {}

    # Run attraction agent
    answer = run_specialist_agent(
        agent_name="attraction",
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
    )

    # Return agent answer
    return {
        "attraction_answer": answer,
    }


def budget_node(state: TravelGraphState) -> dict:
    """
    Run Budget Agent if selected.
    """

    # Check if budget agent is selected
    if "budget" not in state.get("selected_agents", []):
        return {}

    # Run budget agent
    answer = run_specialist_agent(
        agent_name="budget",
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
    )

    # Return agent answer
    return {
        "budget_answer": answer,
    }


def itinerary_node(state: TravelGraphState) -> dict:
    """
    Run Itinerary Agent if selected.
    """

    # Check if itinerary agent is selected
    if "itinerary" not in state.get("selected_agents", []):
        return {}

    # Run itinerary agent
    answer = run_specialist_agent(
        agent_name="itinerary",
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
    )

    # Return agent answer
    return {
        "itinerary_answer": answer,
    }


def react_node(state: TravelGraphState) -> dict:
    """
    Run ReAct Agent if selected.

    This agent can use real MCP tools through the tool registry.
    """

    # Check if react agent is selected
    if "react" not in state.get("selected_agents", []):
        return {}

    # Run ReAct agent
    answer = react_agent.run(
        user_message=state.get("safe_message", ""),
        memory_context=state.get("memory_context", ""),
        session_id=state.get("session_id", "default"),
    )

    # Return ReAct output
    return {
        "react_answer": answer,
    }

def reflection_node(state: TravelGraphState) -> dict:
    """
    Run Reflection Agent to review specialist outputs.
    """

    # Build specialist outputs text
    agent_outputs = build_agent_outputs_text(state)

    # If no agent outputs exist, skip reflection
    if not agent_outputs.strip():
        return {
            "reflection_answer": "No specialist outputs available to review."
        }

    # Run reflection agent
    reflection = reflection_agent.run(
        user_message=state.get("safe_message", ""),
        selected_agents=state.get("selected_agents", []),
        agent_outputs=agent_outputs,
    )

    # Return reflection answer
    return {
        "reflection_answer": reflection,
    }


def synthesizer_node(state: TravelGraphState) -> dict:
    """
    Run Synthesizer Agent to create final combined answer.
    """

    # Build specialist outputs text
    agent_outputs = build_agent_outputs_text(state)

    # If no outputs exist, return fallback
    if not agent_outputs.strip():
        return {
            "raw_final_answer": "Sorry, I could not generate a travel answer."
        }

    # Run synthesizer
    final_answer = synthesizer_agent.run(
        user_message=state.get("safe_message", ""),
        selected_agents=state.get("selected_agents", []),
        agent_outputs=agent_outputs,
        reflection_answer=state.get("reflection_answer", ""),
    )

    # Return raw final answer before output guardrail
    return {
        "raw_final_answer": final_answer,
    }


def output_guardrail_node(state: TravelGraphState) -> dict:
    """
    Run output guardrail on final answer.
    """

    # Get raw final answer
    raw_answer = state.get("raw_final_answer", "")

    # Run output guardrail
    result = output_guardrail.run(raw_answer)

    # Return safe answer and flags
    return {
        "final_answer": result.safe_answer,
        "output_pii_found": result.output_pii_found,
        "unsafe_advice_found": result.unsafe_advice_found,
    }


def save_memory_node(state: TravelGraphState) -> dict:
    """
    Save user message and assistant answer to session memory.
    """

    # Get session ID
    session_id = state.get("session_id", "default-session")

    # Get original user message
    user_message = state.get("user_message", "")

    # Get final answer
    final_answer = state.get("final_answer", "")

    # Save user message
    if user_message:
        memory_store.save_message(
            session_id=session_id,
            role="user",
            content=user_message,
        )

    # Save assistant answer
    if final_answer:
        memory_store.save_message(
            session_id=session_id,
            role="assistant",
            content=final_answer,
        )

    # Return unchanged state
    return {}


def build_travel_graph():
    """
    Build and compile LangGraph workflow.
    """

    # Create graph builder with shared state type
    graph = StateGraph(TravelGraphState)

    # Add graph nodes
    graph.add_node("input_guardrail", input_guardrail_node)
    graph.add_node("blocked_response", blocked_response_node)
    graph.add_node("load_memory", load_memory_node)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("destination", destination_node)
    graph.add_node("accommodation", accommodation_node)
    graph.add_node("attraction", attraction_node)
    graph.add_node("budget", budget_node)
    graph.add_node("itinerary", itinerary_node)
    graph.add_node("react", react_node)
    graph.add_node("reflection", reflection_node)
    graph.add_node("synthesizer", synthesizer_node)
    graph.add_node("output_guardrail", output_guardrail_node)
    graph.add_node("save_memory", save_memory_node)

    # Set starting node
    graph.set_entry_point("input_guardrail")

    # Conditional route after input guardrail
    graph.add_conditional_edges(
        "input_guardrail",
        should_continue_after_input_guardrail,
        {
            "blocked_response": "blocked_response",
            "load_memory": "load_memory",
        },
    )

    # Normal workflow edges
    graph.add_edge("blocked_response", END)
    graph.add_edge("load_memory", "supervisor")
    graph.add_edge("supervisor", "destination")
    graph.add_edge("destination", "accommodation")
    graph.add_edge("accommodation", "attraction")
    graph.add_edge("attraction", "budget")
    graph.add_edge("budget", "itinerary")
    graph.add_edge("itinerary", "react")
    graph.add_edge("react", "reflection")
    graph.add_edge("reflection", "synthesizer")
    graph.add_edge("synthesizer", "output_guardrail")
    graph.add_edge("output_guardrail", "save_memory")
    graph.add_edge("save_memory", END)

    # Compile graph
    return graph.compile()


# Create shared compiled graph
travel_graph = build_travel_graph()