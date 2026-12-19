#!/bin/sh
set -e

echo "Running Alembic migrations..."
alembic upgrade head

if [ "$APP_ENV" = "dev" ]; then
  echo "Running idempotent dev seed..."
  python -m scripts.seed_dev
fi

echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload