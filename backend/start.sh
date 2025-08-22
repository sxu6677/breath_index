#!/bin/sh
echo "Starting backend service..."
cd /app
export PYTHONPATH=/app
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000