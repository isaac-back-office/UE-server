#!/usr/bin/env bash
# Render build step for the Django web service: install deps, collect static
# files, apply migrations, and seed the non-demo reference data the storefront
# needs on first boot (business settings, policy pages, delivery areas). The
# seed command is idempotent and never overwrites staff edits, and the demo
# catalogue/editorial flags are off for production.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py seed_urban_elite --no-sample-catalogue --no-demo-content
