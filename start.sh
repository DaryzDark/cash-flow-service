#!/bin/sh

set -e

echo "Применение миграций..."
python manage.py migrate --noinput

echo "Загрузка справочников (seed)..."
python manage.py seed_references

echo "Сборка статики..."
python manage.py collectstatic --noinput

echo "Запуск gunicorn..."
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
