# EdifiCare

Proyecto universitario para administrar edificios, cuotas de mantenimiento y áreas comunes. La arquitectura separa tres proyectos Django: Auth, Finance y Community; React consume sus API y cada servicio usa una base PostgreSQL independiente.

Están implementadas la autenticación, el catálogo de edificios, gastos, cuotas, pagos, balance y los módulos de reservas y comunicados. El cierre definitivo y el despliegue de producción siguen pendientes; consulte [el plan](docs/plan_desarrollo.md).

## Inicio local en Windows

Requisitos: Python 3.12, Node.js, npm, Docker Desktop y Docker Compose. Desde la raíz del proyecto, copie `.env.example` a `.env` y reemplace cada marcador con un valor aleatorio diferente y suficientemente largo. No comparta ni versione `.env`. La primera inicialización del volumen crea los usuarios y bases; cambiar contraseñas en `.env` después no cambia las del volumen existente.

```powershell
Copy-Item .env.example .env
# Edite .env antes de continuar.
docker compose up -d
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe backend/auth_service/manage.py migrate
.\.venv\Scripts\python.exe backend/finance_service/manage.py migrate
.\.venv\Scripts\python.exe backend/community_service/manage.py migrate
```

Abra tres terminales en la raíz para iniciar los servicios:

```powershell
.\.venv\Scripts\python.exe backend/auth_service/manage.py runserver 127.0.0.1:18001
.\.venv\Scripts\python.exe backend/finance_service/manage.py runserver 127.0.0.1:18002
.\.venv\Scripts\python.exe backend/community_service/manage.py runserver 127.0.0.1:18003
```

En otra terminal:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev -- --host localhost --port 5173 --strictPort
```

Abra http://localhost:5173. Para otras direcciones, copie `frontend/.env.example` a `frontend/.env.local` y ajuste las URL públicas; configure también `DJANGO_CORS_ALLOWED_ORIGINS` en el `.env` raíz. Nunca incluya secretos en variables `VITE_`. Reinicie los servidores tras modificar variables.

El inicio de sesión está en http://localhost:5173/login. Para desarrollo HTTP, configure `AUTH_COOKIE_SECURE=false` en el `.env` local y mantenga `localhost` tanto para el navegador como para Auth. En producción use HTTPS y `AUTH_COOKIE_SECURE=true`. Las cuentas ficticias y su configuración se describen en [autenticación](docs/autenticacion.md).

Los módulos de gastos, cuotas, pagos y balance consultan Finance. El registro de pagos no integra pasarelas: un administrador valida operaciones realizadas externamente. El periodo de demostración 12/2026 se prepara en borrador mediante `python backend/finance_service/manage.py crear_gastos_demo`; no genera cuotas automáticamente. Los periodos técnicos de pruebas se excluyen de la operación normal. Más detalles en [API financiera](docs/api_finanzas.md).

Para preparar áreas y comunicados ficticios ejecute `.\.venv\Scripts\python.exe backend/community_service/manage.py crear_comunidad_demo`. El comando no sobreescribe registros existentes. Sus identificadores de usuario predeterminados corresponden a los usuarios de demostración locales; consulte [API de comunidad](docs/api_comunidad.md) para ajustarlos.

Para comprobar el frontend: `npm.cmd run build`, `npm.cmd exec tsc -- --noEmit -p tsconfig.app.json` y `npm.cmd run lint`. Los endpoints de salud están en `/health/` de cada servicio. PostgreSQL utiliza el volumen persistente `edificare_pgdata`; no lo elimine si desea conservar los datos.
