#!/bin/bash

# Ожидание доступности PostgreSQL
echo "Waiting for PostgreSQL to start..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 1
done

echo "PostgreSQL started"

# Применение миграций
python manage.py migrate

# Создание суперпользователя (если не существует)
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin') if not User.objects.filter(username='admin').exists() else print('Superuser already exists')" | python manage.py shell

# Запуск сервера разработки
python manage.py runserver 0.0.0.0:8000