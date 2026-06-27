"""
=========================================================================
File: config.py

Purpose
-------
This file stores all environment-based settings for the application.

Why do we need this?
--------------------
Instead of reading environment variables in many files, we keep all app
configuration in one central place.

Used By
--------
LLM manager
Token budget utility
Memory database
FastAPI app
LangGraph workflow
=========================================================================
"""

# Import Field for defining environment variable mappings
from pydantic import Field

# Import BaseSettings to read values from .env file
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from .env file.
    """

    # Tell Pydantic to read environment variables from .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Application name
    app_name: str = Field(default="Travel Guide Agentic AI V2", alias="APP_NAME")

    # Application environment: dev, test, prod
    app_env: str = Field(default="dev", alias="APP_ENV")

    # Groq API key
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")

    # Fast model for small/simple tasks
    fast_model: str = Field(default="llama-3.1-8b-instant", alias="FAST_MODEL")

    # Stronger reasoning model for planning/reasoning
    reasoning_model: str = Field(default="llama-3.3-70b-versatile", alias="REASONING_MODEL")

    # Default fallback model
    default_model: str = Field(default="llama-3.1-8b-instant", alias="DEFAULT_MODEL")

    # Maximum input tokens for user message + memory context
    max_input_tokens: int = Field(default=4000, alias="MAX_INPUT_TOKENS")

    # Maximum final answer output tokens
    max_output_tokens: int = Field(default=1500, alias="MAX_OUTPUT_TOKENS")

    # Database URL for session memory
    database_url: str = Field(default="sqlite:///./travel_memory.db", alias="DATABASE_URL")

    # Number of previous messages to load as memory
    memory_message_limit: int = Field(default=10, alias="MEMORY_MESSAGE_LIMIT")


# Create one shared settings object
settings = Settings()