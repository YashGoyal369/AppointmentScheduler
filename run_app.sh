#!/bin/bash
# Script to run the FastAPI application with virtual environment activated

# Activate virtual environment
source venv/bin/activate

# Run the FastAPI application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
