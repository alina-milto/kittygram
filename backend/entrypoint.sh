#!/bin/sh
# Prepare the database and static files, then start the web server.
set -e

python manage.py migrate --noinput
python manage.py collectstatic --noinput

# The gateway (nginx) serves Django admin files from the shared volume.
mkdir -p /backend_static/static
cp -r /app/collected_static/. /backend_static/static/

exec gunicorn --bind 0.0.0.0:8000 kittygram_backend.wsgi
