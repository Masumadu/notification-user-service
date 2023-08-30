#!/bin/sh

if python3 run_migration.py 2>&1; then
    gunicorn --worker-class uvicorn.workers.UvicornWorker --workers 4 --bind 0.0.0.0:8000 --log-level info app.asgi:app
else
    echo "an error occurred while starting application."
    exit 1
fi
