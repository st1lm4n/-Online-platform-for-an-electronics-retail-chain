#!/bin/bash

# Применение миграций
python manage.py migrate

# Создание суперпользователя
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin')" | python manage.py shell

# Сбор статики (для production)
python manage.py collectstatic --noinput