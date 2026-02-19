#!/bin/bash
# Run the full stack with Docker Compose.
# Usage: ./run.sh   or   sudo ./run.sh  (if Docker requires sudo)

set -e
cd "$(dirname "$0")"

# Ensure .env exists for docker-compose (optional env overrides)
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from .env.example"
fi
if [ ! -f backend/.env ]; then
    cp .env.example backend/.env
    echo "Created backend/.env from .env.example"
fi

echo "Starting services (db, redis, minio, api, worker, frontend)..."
echo "This may take a few minutes on first run (building images, downloading deps)."
echo ""

docker-compose up --build

# To run in background instead: docker-compose up -d --build
# Then open: Frontend http://localhost:3000  |  API docs http://localhost:8000/docs  |  Login: admin@example.com / admin123
