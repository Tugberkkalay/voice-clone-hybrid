#!/bin/bash
set -e

cd /workspace/voice-clone-hybrid

echo "Starting Hybrid Voice Clone API..."
uvicorn app.api:app --host 0.0.0.0 --port 8000
