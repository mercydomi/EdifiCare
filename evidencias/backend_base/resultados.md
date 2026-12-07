# Evidencias de la base backend

Fecha: 7 de diciembre de 2026 (America/Lima).

- Docker Engine: 29.10.1; Docker Desktop.
- `netstat -ano -p tcp | findstr ":55432"`: sin coincidencias antes del arranque.
- `docker compose up -d`: volumen, red y contenedor EdifiCare creados; contenedor iniciado.
- `docker inspect --format '{{.State.Health.Status}}' edificare-postgres`: `healthy`.
- Consulta de `pg_database`: edificare_auth, edificare_community, edificare_finance.
- `manage.py check` en cada servicio: `System check identified no issues (0 silenced).`
- `manage.py migrate --noinput` en cada servicio: migraciones iniciales de admin, auth, contenttypes y sessions aplicadas con OK.
- GET `http://127.0.0.1:18001/health/`: HTTP 200, `{"estado": "ok", "base_datos": "conectada"}`.
- GET `http://127.0.0.1:18002/health/`: HTTP 200, misma respuesta.
- GET `http://127.0.0.1:18003/health/`: HTTP 200, misma respuesta.
- Los tres servidores de prueba se detuvieron tras la comprobación. PostgreSQL permanece activo.
- `git check-ignore .env .venv/pyvenv.cfg`: ambos archivos ignorados.

Dependencias verificadas: Django 5.2.19, Django REST Framework 3.16.1, psycopg y psycopg-binary 3.3.9, python-dotenv 1.2.4 y django-cors-headers 4.9.0.
