"""
=========================================================================
File: token_budget.py

Purpose
-------
This file manages token counting and token limits.

Why do we need this?
--------------------
LLMs have token limits. Long user messages and long memory can make requests
fail or become expensive. This file helps us control input and output size.

Used By
--------
LLM manager
FastAPI API layer
LangGraph workflow
Agents
Memory store
=========================================================================
"""

# Import tiktoken for approximate token counting
import tiktoken

# Import project settings
from app.core.config import settings


# Create approximate tokenizer
tokenizer = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    """
    Count approximate number of tokens in text.
    """

    # Empty text has zero tokens
    if not text:
        return 0

    # Encode text and count tokens
    return len(tokenizer.encode(text))


def trim_text_to_token_limit(text: str, max_tokens: int) -> str:
    """
    Trim text to a maximum number of tokens.
    """

    # Return empty string if text is empty
    if not text:
        return ""

    # Convert text to tokens
    tokens = tokenizer.encode(text)

    # Return original text if it is already short enough
    if len(tokens) <= max_tokens:
        return text

    # Keep only allowed tokens
    trimmed_tokens = tokens[:max_tokens]

    # Convert tokens back to text
    return tokenizer.decode(trimmed_tokens)


def validate_user_input_size(user_message: str) -> tuple[bool, str]:
    """
    Validate user message token length.
    """

    # Count user message tokens
    token_count = count_tokens(user_message)

    # Check if message is too long
    if token_count > settings.max_input_tokens:
        return (
            False,
            f"Your message is too long. Token count: {token_count}, "
            f"limit: {settings.max_input_tokens}. Please shorten it.",
        )

    # Message is valid
    return True, "Input size is valid."


def get_agent_output_token_limit(agent_name: str) -> int:
    """
    Return max output tokens for each agent.
    """

    # Different agents need different output lengths
    limits = {
        "supervisor": 300,
        "destination": 600,
        "accommodation": 600,
        "attraction": 700,
        "budget": 800,
        "itinerary": 1200,
        "react": 1200,
        "reflection": 500,
        "synthesizer": settings.max_output_tokens,
        "output_guardrail": 300,
        "default": settings.max_output_tokens,
    }

    # Return agent-specific limit or default limit
    return limits.get(agent_name, settings.max_output_tokens)


def prepare_context_for_agent(
    user_message: str,
    memory_context: str = "",
    agent_name: str = "default",
) -> dict:
    """
    Prepare safe context for an agent.
    """

    # Combine memory and current message
    combined_context = f"""
Memory Context:
{memory_context}

Current User Message:
{user_message}
""".strip()

    # Count combined tokens
    total_tokens = count_tokens(combined_context)

    # If too long, trim memory first
    if total_tokens > settings.max_input_tokens:
        # Count current user message tokens
        user_tokens = count_tokens(user_message)

        # Keep some buffer for system prompt and formatting
        remaining_for_memory = max(settings.max_input_tokens - user_tokens - 300, 0)

        # Trim memory context
        trimmed_memory = trim_text_to_token_limit(memory_context, remaining_for_memory)

        # Rebuild context
        combined_context = f"""
Memory Context:
{trimmed_memory}

Current User Message:
{user_message}
""".strip()

        # Recount tokens
        total_tokens = count_tokens(combined_context)

    # Return prepared context and metadata
    return {
        "context": combined_context,
        "input_tokens": total_tokens,
        "max_output_tokens": get_agent_output_token_limit(agent_name),
    }