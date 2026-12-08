# EdifiCare

Proyecto universitario para administrar edificios, cuotas de mantenimiento y áreas comunes. La arquitectura separa tres proyectos Django: Auth, Finance y Community; React consume sus API y cada servicio usa una base PostgreSQL independiente.

En este equipo, el respaldo de evidencias para el informe académico se conserva fuera del repositorio, en `Downloads/EdifiCare_Evidencias/`. No es necesario para ejecutar la aplicación.

Están implementadas la autenticación, el catálogo de edificios, gastos, cuotas, pagos, balance y los módulos de reservas y comunicados. El cierre definitivo y el despliegue de producción siguen pendientes; consulte [el plan](docs/plan_desarrollo.md).

## Docker Compose: entorno académico local

Configure `.env` a partir de `.env.example` con valores propios y conserve las claves locales `backend/auth_service/keys/auth_private.pem` y `auth_public.pem` como se indica en [autenticación](docs/autenticacion.md). No regenere las claves sobre una instalación existente. El primer inicio del volumen inicializa las tres bases y sus usuarios; cambiar contraseñas en `.env` después no modifica las contraseñas ya guardadas en PostgreSQL.

```powershell
docker compose build
docker compose up -d --no-build
docker compose ps -a
```

Abra **http://localhost:8088/**. Nginx sirve React y enruta `/auth/`, `/finance/` y `/community/`; las rutas SPA funcionan al recargar. Los servicios Django no publican puertos y reciben solo sus credenciales necesarias. Auth monta las claves privada y pública; Finance y Community montan únicamente la pública. Las migraciones son tareas separadas con bloqueo de PostgreSQL y deben terminar con código cero antes de iniciar los servicios. PostgreSQL conserva el volumen `edificare_pgdata` y su puerto local `127.0.0.1:55432` para compatibilidad con el desarrollo existente. No elimine el volumen para reiniciar el proyecto.

Esta configuración es **HTTP académico local**, no producción: el gateway solo escucha en `127.0.0.1`, la cookie de desarrollo no es `Secure` y los secretos se entregan mediante el entorno local y montajes de archivos. Antes de exponerlo, implemente HTTPS, cookies `Secure`, gestión y rotación de secretos, tráfico interno autenticado y cifrado, configuración apropiada de hosts y orígenes y límites de acceso compartidos entre réplicas. No use los valores de demostración en producción.

## Kubernetes local con Minikube

Los manifiestos de `infrastructure/kubernetes/` utilizan el contexto exclusivo `edificare`, un namespace propio y un PVC independiente del volumen de Compose. Requieren las imágenes locales construidas con Compose, `.env`, `.env.demo`, las claves JWT locales y el entorno `.venv` con `python-dotenv` instalado. No versionan los valores de los secretos.

```powershell
minikube start -p edificare --driver=docker --cpus=2 --memory=3072 --keep-context
minikube image load -p edificare edificare-auth:local
minikube image load -p edificare edificare-finance:local
minikube image load -p edificare edificare-community:local
minikube image load -p edificare edificare-frontend:local
minikube image load -p edificare postgres:15
kubectl --context edificare apply -f infrastructure/kubernetes/base.json
.\.venv\Scripts\python.exe infrastructure/kubernetes/crear_secretos.py
kubectl --context edificare -n edificare rollout status deployment/postgres --timeout=180s
kubectl --context edificare apply -f infrastructure/kubernetes/migraciones.json
kubectl --context edificare -n edificare wait --for=condition=complete job/auth-migrate job/finance-migrate job/community-migrate --timeout=180s
kubectl --context edificare apply -f infrastructure/kubernetes/datos_demo.json
kubectl --context edificare -n edificare wait --for=condition=complete job/auth-demo job/finance-demo job/community-demo --timeout=180s
kubectl --context edificare apply -f infrastructure/kubernetes/aplicaciones.json
kubectl --context edificare -n edificare port-forward service/frontend 8089:8080 --address 127.0.0.1
```

Con el port-forward activo, abra **http://localhost:8089/**. Los trabajos completados no se vuelven a ejecutar simplemente al reaplicar el mismo manifiesto; para migraciones futuras cree trabajos con nombres nuevos y espere su finalización antes de actualizar los despliegues. Los comandos de datos ficticios no sobrescriben registros existentes. Para la demostración de escalado use `kubectl --context edificare -n edificare scale deployment/finance --replicas=2`. No elimine el PVC si desea conservar la base Kubernetes.

Los Secret de este entorno académico se crean mediante la API local de Kubernetes; requieren control de acceso y cifrado apropiados antes de usar un clúster de producción. Las contraseñas de demostración solo se entregan al trabajo de inicialización de Auth y la clave privada solo a Auth y su trabajo de migración. Este despliegue usa HTTP local y no reemplaza los requisitos HTTPS y de seguridad de producción mencionados arriba.

## Inicio local en Windows

Requisitos: Python 3.12, Node.js, npm, Docker Desktop y Docker Compose. Desde la raíz del proyecto, copie `.env.example` a `.env` y reemplace cada marcador con un valor aleatorio diferente y suficientemente largo. No comparta ni versione `.env`. La primera inicialización del volumen crea los usuarios y bases; cambiar contraseñas en `.env` después no cambia las del volumen existente.

```powershell
Copy-Item .env.example .env
# Edite .env antes de continuar.
docker compose up -d postgres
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
