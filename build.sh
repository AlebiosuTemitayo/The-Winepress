#!/usr/bin/env bash
# Render build script — set as the "Build Command" in Render's dashboard:
#   ./build.sh
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
python manage.py createsuperuser --noinput || true