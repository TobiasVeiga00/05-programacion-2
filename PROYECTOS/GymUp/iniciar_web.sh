#!/bin/bash
# Arranque de la versión publicada de GymUp
set -e
export DJANGO_SETTINGS_MODULE=gym_con.settings_web
python manage.py migrate --noinput
python manage.py preparar_web
python manage.py collectstatic --noinput
exec python -m gunicorn gym_con.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 1 --threads 4 --access-logfile -
