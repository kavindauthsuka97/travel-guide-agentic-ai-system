"""
=========================================================================
File: memory_store.py

Purpose
-------
This file provides simple functions to save and load conversation memory.

Why do we need this?
--------------------
The chatbot needs session-based memory. This means it should remember
messages inside the same chat session, but not automatically carry them
to a new chat.

Used By
--------
FastAPI API layer
LangGraph workflow
Agents that need previous conversation context
=========================================================================
"""

# Import SQLAlchemy sorting helper
from sqlalchemy import asc

# Import database session helper
from app.memory.database import get_db_session, init_database

# Import memory database model
from app.memory.models import ConversationMessage

# Import token trimming helper
from app.utils.token_budget import trim_text_to_token_limit


class MemoryStore:
    """
    Simple database-backed memory store.
    """

    def __init__(self):
        """
        Initialize memory database tables.
        """

        # Create database tables if they do not exist
        init_database()

    def save_message(self, session_id: str, role: str, content: str) -> None:
        """
        Save a chat message to memory.

        Args:
            session_id: Unique chat session ID
            role: "user" or "assistant"
            content: Message text
        """

        # Open database session
        db = get_db_session()

        try:
            # Create message record
            message = ConversationMessage(
                session_id=session_id,
                role=role,
                content=content,
            )

            # Add message to database
            db.add(message)

            # Save changes
            db.commit()

        finally:
            # Always close database connection
            db.close()

    def get_messages(self, session_id: str, limit: int = 10) -> list[ConversationMessage]:
        """
        Get latest messages for a session.

        Args:
            session_id: Chat session ID
            limit: Maximum number of messages to return

        Returns:
            List of ConversationMessage objects
        """

        # Open database session
        db = get_db_session()

        try:
            # Get latest messages ordered by ID descending
            messages = (
                db.query(ConversationMessage)
                .filter(ConversationMessage.session_id == session_id)
                .order_by(ConversationMessage.id.desc())
                .limit(limit)
                .all()
            )

            # Reverse so messages are in normal conversation order
            return list(reversed(messages))

        finally:
            # Close database session
            db.close()

    def get_memory_context(self, session_id: str, limit: int = 10, max_tokens: int = 1200) -> str:
        """
        Convert previous messages into a short memory context string.

        Args:
            session_id: Chat session ID
            limit: Number of recent messages to include
            max_tokens: Maximum memory tokens

        Returns:
            Formatted memory context string
        """

        # Load recent messages
        messages = self.get_messages(session_id=session_id, limit=limit)

        # If no messages exist, return empty memory
        if not messages:
            return ""

        # Convert messages into readable text
        memory_lines = []

        # Loop through messages
        for message in messages:
            # Add each message as "role: content"
            memory_lines.append(f"{message.role}: {message.content}")

        # Join all messages
        memory_text = "\n".join(memory_lines)

        # Trim memory so it does not become too large
        return trim_text_to_token_limit(memory_text, max_tokens)

    def clear_session(self, session_id: str) -> None:
        """
        Delete all messages from one session.

        Args:
            session_id: Chat session ID
        """

        # Open database session
        db = get_db_session()

        try:
            # Delete messages for this session
            db.query(ConversationMessage).filter(
                ConversationMessage.session_id == session_id
            ).delete()

            # Save changes
            db.commit()

        finally:
            # Close database session
            db.close()


# Create one shared memory store object
memory_store = MemoryStore()