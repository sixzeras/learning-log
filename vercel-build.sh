#!/bin/sh
set -eu
# Prefer the direct connection when available. Scope the override to migrations.
DJANGO_MIGRATION_DATABASE_URL="${DATABASE_URL_UNPOOLED:-${POSTGRES_URL_NON_POOLING:-${POSTGRES_URL_UNPOOLED:-}}}" \
  python manage.py migrate --noinput
