#!/bin/sh
set -e

# Any explicit command (e.g. `docker compose run --rm web python manage.py shell`)
# replaces the default start-up sequence.
if [ "$#" -gt 0 ]; then
    exec "$@"
fi

echo "Waiting for the database at ${DB_HOST:-localhost}:${DB_PORT:-5432}..."
python - <<'PY'
import os
import sys
import time

import psycopg2

timeout = int(os.getenv('DB_WAIT_TIMEOUT') or 60)
deadline = time.monotonic() + timeout
while True:
    try:
        psycopg2.connect(
            dbname=os.environ['POSTGRES_NAME'],
            user=os.environ['POSTGRES_USER'],
            password=os.environ['POSTGRES_PASSWORD'],
            host=os.getenv('DB_HOST') or 'localhost',
            port=os.getenv('DB_PORT') or '5432',
            connect_timeout=3,
        ).close()
        break
    except psycopg2.OperationalError as exc:
        if time.monotonic() >= deadline:
            sys.exit(f'Database is not available after {timeout}s: {exc}')
        time.sleep(1)
PY
echo "Database is ready."

python manage.py migrate --noinput
python manage.py collectstatic --noinput --verbosity 0

exec gunicorn personal_manager.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-2}" \
    --timeout "${GUNICORN_TIMEOUT:-60}" \
    --preload \
    --max-requests 1000 \
    --max-requests-jitter 100 \
    --worker-tmp-dir /dev/shm \
    --access-logfile - \
    --error-logfile -
