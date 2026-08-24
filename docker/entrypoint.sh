#!/bin/bash

set -e

echo "Starting Tender Tracker..."

# Wait for PostgreSQL
until pg_isready -h ${POSTGRES_HOST} -U ${POSTGRES_USER} -d ${POSTGRES_DB}; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done
echo "PostgreSQL is ready!"

# Wait for Redis using Python (НЕ redis-cli!)
echo "Waiting for Redis..."
until python -c "import redis; r=redis.Redis(host='${REDIS_HOST}', port=${REDIS_PORT}); r.ping()" 2>/dev/null; do
    echo "Redis is not ready, waiting 2 seconds..."
    sleep 2
done
echo "Redis is ready!"

# Run migrations
python /app/scripts/wait_for_db.py
python /app/scripts/init_db.py

# Install dev dependencies if DEBUG mode
if [ "$DEBUG" = "True" ] || [ "$DEBUG" = "true" ] || [ "$DEBUG" = "1" ]; then
    echo "DEBUG mode: Installing development dependencies..."
    pip install --no-cache-dir -r requirements-dev.txt
    echo "Dev dependencies installed"
    
    echo "Starting with hot reload (DEBUG mode)"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    echo "Starting in production mode"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers ${WORKERS:-4}
fi