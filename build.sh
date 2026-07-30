#!/usr/bin/env bash
# Render build script — set as the "Build Command" in Render's dashboard:
#   ./build.sh
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
python -c "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'winepress.settings'); django.setup(); from accounts.models import User; u, _ = User.objects.get_or_create(email=os.environ.get('DJANGO_SUPERUSER_EMAIL', 'alebiosutemitayoischs@gmail.com')); u.set_password(os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'AdminPass123!')); u.role = User.Role.ADMIN; u.status = User.Status.APPROVED; u.is_staff = True; u.is_superuser = True; u.save(); print('Admin account successfully updated/created!')" || true