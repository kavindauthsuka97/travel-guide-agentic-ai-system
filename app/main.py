"""
=========================================================================
File: main.py

Purpose
-------
This file exposes the FastAPI app object.

Why do we need this?
--------------------
Uvicorn needs a clear import path to start the API server.

Used By
--------
uvicorn
Docker
=========================================================================
"""

# Import FastAPI app from server.py
from app.api.server import app