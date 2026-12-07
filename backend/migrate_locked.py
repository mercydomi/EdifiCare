"""Serializa migraciones por base de datos con un bloqueo de sesión PostgreSQL."""
import os
import sys

sys.path.insert(0, os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.core.management import call_command
from django.db import connection

with connection.cursor() as cursor:
    cursor.execute('SELECT pg_advisory_lock(%s)', [73910420])
    try:
        call_command('migrate', interactive=False)
    finally:
        cursor.execute('SELECT pg_advisory_unlock(%s)', [73910420])
