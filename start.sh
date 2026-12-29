#!/bin/bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
