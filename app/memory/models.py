"""
=========================================================================
File: models.py

Purpose
-------
This file defines database tables used for chatbot memory.

Why do we need this?
--------------------
We need to store user and assistant messages by session_id so the chatbot
can remember previous messages inside the same chat.

Used By
--------
database.py
memory_store.py
=========================================================================
"""

# Import datetime for message timestamps
from datetime import datetime

# Import SQLAlchemy column types
from sqlalchemy import Column, Integer, String, Text, DateTime

# Import database base class
from app.memory.database import Base


class ConversationMessage(Base):
    """
    Database table for storing chat messages.
    """

    # Table name in SQLite/PostgreSQL
    __tablename__ = "conversation_messages"

    # Auto-increment primary key
    id = Column(Integer, primary_key=True, index=True)

    # Session ID groups messages into one chat conversation
    session_id = Column(String(100), index=True, nullable=False)

    # Role is either "user" or "assistant"
    role = Column(String(20), nullable=False)

    # Actual message content
    content = Column(Text, nullable=False)

    # Timestamp when message was created
    created_at = Column(DateTime, default=datetime.utcnow)