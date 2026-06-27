"""
=========================================================================
File: server.py

Purpose
-------
This file creates the FastAPI application.

Why do we need this?
--------------------
The travel guide system needs an API so a frontend, Postman, or another
application can send chat requests and receive travel planning answers.

This file provides:
- GET /health
- POST /chat
- POST /chat/stream

Used By
--------
uvicorn server runtime
Docker container
Future frontend
=========================================================================
"""

# Import json for streaming JSON events
import json

# Import time for small streaming delay
import time

# Import generator typing
from typing import Generator

# Import FastAPI framework
from fastapi import FastAPI, HTTPException

# Import StreamingResponse for streaming endpoint
from fastapi.responses import StreamingResponse

# Import CORS middleware so frontend can call the API
from fastapi.middleware.cors import CORSMiddleware

# Import app settings
from app.core.config import settings

# Import request and response schemas
from app.schemas.chat_schema import ChatRequest, ChatResponse

# Import token validation helper
from app.utils.token_budget import validate_user_input_size

# Import compiled LangGraph workflow
from app.graph.travel_graph import travel_graph


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "Agentic AI travel guide chatbot using FastAPI, LangGraph, "
        "Groq, MCP, memory, streaming, and guardrails."
    ),
)


# Add CORS middleware.
# For local development we allow all origins.
# In production, replace "*" with your frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict:
    """
    Simple health check endpoint.

    Returns:
        API status
    """

    # Return health status
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "environment": settings.app_env,
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Normal non-streaming chat endpoint.

    Args:
        request: ChatRequest containing message and session_id

    Returns:
        ChatResponse with final answer and metadata
    """

    # Validate user input token size before running graph
    is_valid, validation_message = validate_user_input_size(request.message)

    # If input is too long, return HTTP 400 error
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=validation_message,
        )

    # Run LangGraph workflow
    result = travel_graph.invoke(
        {
            "session_id": request.session_id,
            "user_message": request.message,
        }
    )

    # Build API response
    return ChatResponse(
        answer=result.get("final_answer", ""),
        selected_agents=result.get("selected_agents", []),
        pii_detected=result.get("pii_detected", False),
        prompt_injection_detected=result.get("prompt_injection_detected", False),
        unsafe_travel_request_detected=result.get(
            "unsafe_travel_request_detected",
            False,
        ),
        output_pii_found=result.get("output_pii_found", False),
        unsafe_advice_found=result.get("unsafe_advice_found", False),
    )


def make_stream_event(event_type: str, data: dict) -> str:
    """
    Convert event data into Server-Sent Event text format.

    Args:
        event_type: Type of event, example: status, token, done, error
        data: Dictionary payload

    Returns:
        SSE formatted string
    """

    # Convert dictionary to JSON string
    json_data = json.dumps(data, ensure_ascii=False)

    # Return SSE formatted event
    return f"event: {event_type}\ndata: {json_data}\n\n"


def stream_text_as_tokens(text: str, delay_seconds: float = 0.01) -> Generator[str, None, None]:
    """
    Stream final answer word by word.

    Args:
        text: Final answer text
        delay_seconds: Small delay between chunks

    Yields:
        SSE token events
    """

    # Split answer into words
    words = text.split()

    # Stream each word
    for word in words:
        # Add space after each word
        token = word + " "

        # Yield token event
        yield make_stream_event(
            "token",
            {
                "content": token,
            },
        )

        # Small delay to make streaming visible during local testing
        time.sleep(delay_seconds)


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint.

    Important:
    This endpoint streams the final answer after graph execution.
    In the next improvement, we can stream internal graph progress too.

    Args:
        request: ChatRequest containing message and session_id

    Returns:
        StreamingResponse with SSE events
    """

    def event_generator() -> Generator[str, None, None]:
        """
        Internal generator for streaming events.
        """

        try:
            # Send start event
            yield make_stream_event(
                "status",
                {
                    "message": "Request received.",
                },
            )

            # Validate input size
            is_valid, validation_message = validate_user_input_size(request.message)

            # If invalid, stream error and stop
            if not is_valid:
                yield make_stream_event(
                    "error",
                    {
                        "message": validation_message,
                    },
                )
                return

            # Tell client graph started
            yield make_stream_event(
                "status",
                {
                    "message": "Running travel agent workflow.",
                },
            )

            # Run LangGraph workflow
            result = travel_graph.invoke(
                {
                    "session_id": request.session_id,
                    "user_message": request.message,
                }
            )

            # Extract final answer
            final_answer = result.get("final_answer", "")

            # Send selected agents metadata
            yield make_stream_event(
                "metadata",
                {
                    "selected_agents": result.get("selected_agents", []),
                    "pii_detected": result.get("pii_detected", False),
                    "prompt_injection_detected": result.get(
                        "prompt_injection_detected",
                        False,
                    ),
                    "unsafe_travel_request_detected": result.get(
                        "unsafe_travel_request_detected",
                        False,
                    ),
                    "output_pii_found": result.get("output_pii_found", False),
                    "unsafe_advice_found": result.get("unsafe_advice_found", False),
                },
            )

            # Stream final answer word by word
            yield from stream_text_as_tokens(final_answer)

            # Send done event
            yield make_stream_event(
                "done",
                {
                    "message": "Streaming completed.",
                },
            )

        except Exception as error:
            # Stream safe error message
            yield make_stream_event(
                "error",
                {
                    "message": str(error),
                },
            )

    # Return streaming response
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )