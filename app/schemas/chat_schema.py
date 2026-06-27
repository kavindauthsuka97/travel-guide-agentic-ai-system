"""
=========================================================================
File: chat_schema.py

Purpose
-------
This file defines request and response schemas for the FastAPI chat API.

Why do we need this?
--------------------
FastAPI uses Pydantic models to validate incoming requests and structure
outgoing responses.

This file supports:
- Normal chat endpoint
- Streaming chat endpoint

Used By
--------
app/api/server.py
=========================================================================
"""

# Import Pydantic BaseModel for schema creation
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Request body for both normal and streaming chat endpoints.
    """

    # User message sent to the travel chatbot
    message: str = Field(..., description="User travel question or request")

    # Session ID used for conversation memory
    session_id: str = Field(
        default="default-session",
        description="Unique chat session ID",
    )


class ChatResponse(BaseModel):
    """
    Response body returned by normal chat endpoint.
    """

    # Final safe answer from the chatbot
    answer: str

    # Agents selected by Supervisor Agent
    selected_agents: list[str]

    # Whether input PII was detected
    pii_detected: bool

    # Whether prompt injection was detected
    prompt_injection_detected: bool

    # Whether unsafe travel request was detected
    unsafe_travel_request_detected: bool

    # Whether output PII was found
    output_pii_found: bool

    # Whether unsafe advice was found in output
    unsafe_advice_found: bool