"""
=========================================================================
File: state.py

Purpose
-------
This file defines the shared state used by the LangGraph workflow.

Why do we need this?
--------------------
LangGraph passes one state object between nodes. Each node reads from the
state and writes new values into the state.

For example:
- Input guardrail writes safe_message
- Supervisor writes selected_agents
- Destination Agent writes destination_answer
- Synthesizer writes final_answer

Used By
--------
LangGraph workflow
FastAPI API layer
Agents
Guardrails
=========================================================================
"""

# Import TypedDict for dictionary-style state typing
from typing import TypedDict, List


class TravelGraphState(TypedDict, total=False):
    """
    Shared state for the travel guide graph.

    total=False means every field is optional.
    This is useful because different nodes add fields step by step.
    """

    # Unique chat session ID
    session_id: str

    # Original user message before guardrails
    user_message: str

    # Safe user message after PII masking
    safe_message: str

    # Previous conversation memory
    memory_context: str

    # True if input PII was detected
    pii_detected: bool

    # True if prompt injection was detected
    prompt_injection_detected: bool

    # True if unsafe travel request was detected
    unsafe_travel_request_detected: bool

    # True if input request was blocked
    input_blocked: bool

    # Reason for input block or input result
    input_guardrail_reason: str

    # Agents selected by supervisor
    selected_agents: List[str]

    # Output from Destination Agent
    destination_answer: str

    # Output from Accommodation Agent
    accommodation_answer: str

    # Output from Attraction Agent
    attraction_answer: str

    # Output from Budget Agent
    budget_answer: str

    # Output from Itinerary Agent
    itinerary_answer: str

    # Output from ReAct Agent
    react_answer: str

    # Output from Reflection Agent
    reflection_answer: str

    # Draft combined answer before output guardrail
    raw_final_answer: str

    # Final safe answer after output guardrail
    final_answer: str

    # True if output guardrail found PII
    output_pii_found: bool

    # True if unsafe advice was found in final output
    unsafe_advice_found: bool

    # Token usage or debug metadata
    metadata: dict