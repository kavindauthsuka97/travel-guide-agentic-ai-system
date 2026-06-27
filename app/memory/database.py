"""
=========================================================================
File: database.py

Purpose
-------
This file creates the database connection for chatbot memory.

Why do we need this?
--------------------
The travel chatbot needs to remember previous messages inside the same
chat session. For example, if the user first says "Plan a Japan trip" and
later says "Add Kyoto", the system should remember the earlier request.

Used By
--------
memory_store.py
models.py
FastAPI API layer
LangGraph workflow
=========================================================================
"""

# Import SQLAlchemy engine creator
from sqlalchemy import create_engine

# Import session factory
from sqlalchemy.orm import sessionmaker

# Import base class creator for database models
from sqlalchemy.orm import declarative_base

# Import app settings
from app.core.config import settings


# Create database engine.
# For MVP we use SQLite from DATABASE_URL.
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {},
)

# Create database session factory.
# Each database operation will use a session from here.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all database tables.
Base = declarative_base()


def get_db_session():
    """
    Create and return a database session.

    The caller should close the session after use.
    """

    # Create new database session
    db = SessionLocal()

    # Return database session
    return db


def init_database():
    """
    Create database tables if they do not exist.
    """

    # Import models here so SQLAlchemy knows about the tables
    from app.memory.models import ConversationMessage

    # Create all tables
    Base.metadata.create_all(bind=engine)