FROM python:3.12.10-slim AS dependencias
ENV VIRTUAL_ENV=/opt/venv PATH=/opt/venv/bin:$PATH
RUN python -m venv "$VIRTUAL_ENV"
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

FROM python:3.12.10-slim AS ejecucion
ARG SERVICE
ENV VIRTUAL_ENV=/opt/venv PATH=/opt/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --system edificare && useradd --system --gid edificare --home-dir /app edificare
WORKDIR /app
COPY --from=dependencias /opt/venv /opt/venv
COPY seguridad /app/seguridad
COPY migrate_locked.py /app/migrate_locked.py
COPY ${SERVICE}/ /app/${SERVICE}/
WORKDIR /app/${SERVICE}
USER edificare
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "45", "--access-logfile", "-", "--error-logfile", "-"]
