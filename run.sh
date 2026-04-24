#!/bin/bash
set -e
cd "$(dirname "$0")"
exec uv run python manage.py runserver
