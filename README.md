# EdifiCare - Gestión residencial Fabre

EdifiCare es una plataforma web de administración residencial desarrollada como caso práctico académico de Inmobiliaria Fabre, Huancayo, Perú. Centraliza la gestión de departamentos, residentes, gastos de mantenimiento, pagos y espacios comunes. No gestiona la venta de inmuebles ni créditos hipotecarios.

## Funcionalidades

- **Administrador general:** gestión de administradores y residentes, creación y edición de cuentas, restablecimiento de contraseñas, activación y desactivación de usuarios y balance financiero consolidado por residencial y periodo.
- **Administrador de edificio:** gestión de departamentos, residentes de su edificio, gastos, cuotas, validación de pagos, balance, áreas comunes, reservas y comunicados. No puede restablecer contraseñas de cuentas existentes.
- **Residente:** consulta de recibos, saldos, pagos, balance de su edificio, comunicados, reservas de áreas comunes y solicitudes de servicios adicionales.
- **Finanzas:** prorrateo según coeficientes de participación, pagos completos y parciales, seguimiento de vencimientos y gráficos de recaudación, ingresos y egresos.
- **Comunidad:** calendario de disponibilidad, control de horarios y aforo, historial de reservas y tarifas configurables por área.
- **Seguridad:** autenticación JWT, renovación mediante cookie HttpOnly, protección CSRF y permisos por rol y edificio.

## Caso de estudio

| Proyecto | Departamentos simulados | Estado en el caso práctico |
|---|---:|---|
| Brindizi | 16 | Operativo |
| Wabi Sabi | 20 | Operativo |
| Lumen Park | 0 | No operativo |

Se incluyen datos de demostración de julio a diciembre de 2026: residentes, gastos ordinarios y periódicos, cuotas, pagos, reservas y comunicados. Los importes, usuarios e instalaciones son simulados.

## Tecnologías y arquitectura

- Frontend: React, TypeScript, Vite, Tailwind CSS, Recharts y Lucide.
- Backend: Python, Django, Django REST Framework y Simple JWT.
- Base de datos: PostgreSQL 15.
- Infraestructura: Docker Compose, Gunicorn, Nginx, Kubernetes (Minikube) y Metrics Server.
- Interfaz y consumo de API: Axios y SweetAlert2.

```text
EdifiCare/
├── backend/
│   ├── auth_service/        # Autenticación y usuarios
│   ├── finance_service/     # Inmuebles, cuotas, gastos y pagos
│   └── community_service/   # Áreas, reservas y comunicados
├── frontend/                # Aplicación web
├── infrastructure/          # Inicialización PostgreSQL
├── kubernetes/              # Manifiestos de despliegue y HPA
└── docker-compose.yml
```

## Instalación y ejecución

Requisitos: Git, Docker Desktop con Docker Compose y, para desarrollo local del frontend, Node.js y npm.

```bash
git clone -b Brittany_Gonzales https://github.com/mercydomi/EdifiCare.git
cd EdifiCare
cp .env.example .env
```

Configurar las variables de `.env` según el archivo de ejemplo, con secretos aleatorios independientes. No publicar estos valores. Antes de iniciar, generar el par RSA que utiliza Auth (requiere OpenSSL en Git Bash); no sobrescribir claves existentes: 

```bash
mkdir -p backend/auth_service/keys
if [ ! -f backend/auth_service/keys/auth_private.pem ]; then
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out backend/auth_service/keys/auth_private.pem
fi
openssl pkey -in backend/auth_service/keys/auth_private.pem -pubout -out backend/auth_service/keys/auth_public.pem
```

Mantener la clave privada fuera de Git.

```bash
docker compose up -d --build
docker compose ps
```

Si las migraciones no se ejecutaron automáticamente, aplicarlas con `docker compose exec <servicio> python manage.py migrate`, sustituyendo `<servicio>` por `auth`, `finance` o `community`.

Portal web: **http://localhost:8088**.

### Datos de demostración (base nueva)

Ejecutar los comandos en orden, con los servicios operativos:

```bash
docker compose exec finance python manage.py crear_inmuebles_fabre
docker compose exec auth python manage.py crear_usuarios_fabre
docker compose exec auth python manage.py completar_residentes_fabre
docker compose exec auth python manage.py crear_admin_general
docker compose exec community python manage.py crear_comunidad_fabre
docker compose exec community python manage.py configurar_tarifas_fabre --force
docker compose exec community python manage.py crear_servicios_fabre --brindizi UUID_BRINDIZI --wabi UUID_WABI
```

Obtener los ID de Claudia y Ricardo desde Auth:

```bash
docker compose exec auth python manage.py shell -c "from django.contrib.auth import get_user_model; print(list(get_user_model().objects.filter(email__in=['claudia.salazar@fabre.example','ricardo.torres@fabre.example']).values('id','email')))"
```

Sustituir `ID_BRINDIZI` e `ID_WABI` por sus identificadores numéricos:

```bash
docker compose exec finance python manage.py crear_finanzas_fabre --admin-brindizi ID_BRINDIZI --admin-wabi ID_WABI
docker compose exec finance python manage.py completar_finanzas_fabre
docker compose exec community python manage.py crear_comunicados_fabre --admin-brindizi ID_BRINDIZI --admin-wabi ID_WABI
```

Los comandos Fabre conservan los registros que ya existen. Para actualizar intencionalmente inmuebles, áreas, gastos o tarifas use su opción `--force`; la creación de usuarios sólo renueva claves con `--renovar-claves`. Las claves generadas no se escriben en archivos temporales.

Para cargar las reservas simuladas, exportar los perfiles y copiar el JSON temporal al contenedor (Git Bash):

```bash
docker compose exec -T auth python manage.py shell -c "import json; from cuentas.models import Perfil; print(json.dumps(list(Perfil.objects.filter(usuario__email__endswith='@fabre.example').values('usuario_id','rol','edificio_id','departamento_id')),default=str))" > fabre_usuarios.json
MSYS_NO_PATHCONV=1 docker compose cp fabre_usuarios.json community:/tmp/fabre_usuarios.json
docker compose exec community python manage.py crear_reservas_fabre
rm fabre_usuarios.json
```

### Acceso al sistema

| Rol | Correo de prueba | Panel |
|---|---|---|
| Administrador general | general@fabre.example | `/general` |
| Administradora Brindizi | claudia.salazar@fabre.example | `/admin` |
| Administrador Wabi Sabi | ricardo.torres@fabre.example | `/admin` |
| Residente | andrea.gutierrez@fabre.example | `/residente` |

Usar las contraseñas generadas por los comandos de creación o configuradas localmente. No se incluyen contraseñas en el repositorio.

### Servicios adicionales

| Servicio | Brindizi | Wabi Sabi | Tarifa referencial |
|---|---|---|---|
| Paseo de mascotas | No | Sí | S/ 10 por servicio |
| Limpieza de departamento | Sí | Sí | S/ 50 por servicio |
| Alquiler de estacionamiento | Sí | Sí | S/ 60 por mes |

El residente solicita servicios y consulta su historial; el administrador configura el catálogo y procesa solicitudes. El precio se conserva al registrar la solicitud. No se realizan cobros bancarios ni renovaciones automáticas. El paquete de servicios fue descartado del alcance final.

Para inicializar el catálogo en una base nueva, después de crear los edificios y comprobar que el comando de creación ya no incluya el paquete:

```bash
BRINDIZI=$(docker compose exec -T finance python manage.py shell -c "from inmuebles.models import Edificio; print(Edificio.objects.get(nombre__icontains='brindizi').id)" | tail -n 1 | tr -d '\r')
WABI=$(docker compose exec -T finance python manage.py shell -c "from inmuebles.models import Edificio; print(Edificio.objects.get(nombre__icontains='wabi').id)" | tail -n 1 | tr -d '\r')
docker compose exec community python manage.py crear_servicios_fabre --brindizi "$BRINDIZI" --wabi "$WABI"
```

## API REST

Nginx expone las APIs a través del mismo origen del frontend. Las rutas siguientes incluyen el prefijo público; las operaciones protegidas requieren una sesión autorizada.

| Método | Ruta pública | Operación |
|---|---|---|
| POST | `/auth/api/session/login/` | Inicio de sesión con CSRF |
| GET | `/auth/api/auth/me/` | Perfil autenticado |
| GET / POST | `/auth/api/auth/users/` | Listado / registro de usuarios |
| PATCH | `/auth/api/auth/users/{id}/` | Actualización de usuario |
| GET / POST | `/finance/api/departamentos/` | Listado / creación de departamentos |
| PATCH | `/finance/api/departamentos/{id}/` | Actualización parcial |
| GET | `/finance/api/balance/` | Balance financiero |
| GET / POST | `/finance/api/pagos/` | Consulta / registro de pagos |
| GET / POST | `/community/api/reservas/` | Consulta / solicitud de reserva |
| GET / POST | `/community/api/servicios/` | Catálogo de servicios |
| PATCH | `/community/api/servicios/{id}/` | Edición del catálogo |
| GET / POST | `/community/api/solicitudes-servicios/` | Consulta / contratación |
| PATCH | `/community/api/solicitudes-servicios/{id}/` | Cambio de estado de solicitud |

Se utilizan respuestas JSON, filtrado, paginación y validación de datos. Los códigos HTTP se verifican mediante Network (Fetch/XHR) y pruebas Django: 200, 201, 400, 401, 403, 404 y otros según la operación. SweetAlert2 presenta los resultados reales, sin generar errores artificiales.

## Despliegue independiente en Kubernetes

Requisitos: Docker Desktop, Minikube, kubectl, Python y las claves RSA locales. El entorno Kubernetes usa un PVC y credenciales propios; no comparte la base de datos de Compose.

```bash
minikube start --driver=docker
minikube update-context
kubectl get nodes
minikube addons enable metrics-server
python desplegar_kubernetes_edificare.py
```

El script de despliegue debe estar disponible en la raíz del proyecto. Construye y carga las imágenes, crea el namespace `edificare`, Secrets, ConfigMap de inicialización, PVC, Jobs de migración y Deployments y Services. Los manifiestos generados están en `kubernetes/`. No ejecutar un `apply` indiscriminado de todos los manifiestos en una instalación nueva: las dependencias y migraciones requieren orden.

```bash
kubectl get pods,deployments,services,pvc,jobs -n edificare
kubectl port-forward -n edificare svc/frontend 8089:8080
```

Abrir http://localhost:8089 con el port-forward activo. Una instalación nueva no contiene los datos de demostración de Compose; deben inicializarse por separado si se necesita iniciar sesión.

### Escalado y autorrecuperación

```bash
kubectl scale deployment finance --replicas=2 -n edificare
kubectl rollout status deployment/finance -n edificare
kubectl get pods -n edificare -l app=finance
```

Para una prueba controlada, eliminar exclusivamente un pod de Finance en el clúster académico:

```bash
POD=$(kubectl get pods -n edificare -l app=finance -o jsonpath='{.items[0].metadata.name}')
kubectl delete pod "$POD" -n edificare
kubectl get pods -n edificare -l app=finance -w
```

Salir con Ctrl+C cuando se recuperen las réplicas. En la prueba documentada se observaron dos pods iniciales y la creación automática de un reemplazo, listo con una antigüedad de 8 segundos.

### HPA y monitoreo

```bash
kubectl apply -f kubernetes/40-hpa.yaml
kubectl get hpa -n edificare
kubectl top nodes
kubectl top pods -n edificare
```

El HPA de Finance define de 1 a 3 réplicas y un objetivo de CPU de 60 %. Puede modificar el número de réplicas establecido manualmente. La configuración está disponible; el autoescalado efectivo bajo carga no ha sido acreditado. El acceso local se realiza mediante port-forward, no mediante Ingress.

## Pruebas y mantenimiento

```bash
docker compose exec auth python manage.py test cuentas
docker compose exec finance python manage.py test cuotas pagos
docker compose exec community python manage.py test comunidad
```

Las pruebas requieren que los usuarios PostgreSQL puedan crear bases temporales de prueba. En el entorno local, si aparece `permission denied to create database`, conceder temporalmente `CREATEDB` solo a los roles que lo necesitan y retirar dicho permiso al finalizar (conservar los permisos originales). No usar una base de datos de producción para las pruebas.

```bash
docker compose exec community python manage.py test comunidad.test_servicios_adicionales -v 2
cd frontend
npm ci
npm run build
```

Las suites de Auth, Finance y Community terminaron con `OK` según la ejecución reportada. Auth detectó 18 pruebas antes de resolver los permisos de la base temporal. No se dispone de un recuento final verificable para las otras suites ni de una ejecución confirmada específica de los tests nuevos de servicios.

Para detener el sistema: `docker compose down`. No utilizar `-v` si se desea conservar la información de PostgreSQL.
## Estado final de la integración

La versión Fabre de EdifiCare incorpora las contribuciones de ambos integrantes y ha sido desplegada mediante Docker Compose y Kubernetes.

### Validaciones realizadas

- 85 casos únicos de pruebas backend aprobados.
- 100 ejecuciones de pruebas backend sin fallos.
- Compilación, TypeScript y lint aprobados.
- Flujo financiero validado con 16 departamentos y S/ 3,000.00.
- Persistencia de PostgreSQL comprobada.
- Escalado de Finance hasta tres réplicas.
- 40 solicitudes autenticadas exitosas durante el escalado.

### Acceso local

- Docker Compose: http://localhost:8090/
- Kubernetes: http://localhost:8091/

### Limitaciones conocidas

Existe una condición de pérdida de sesión durante determinadas recargas concurrentes con la renovación del token JWT, cuya causa definitiva continúa pendiente de confirmación.

El despliegue está orientado a una demostración académica local. No constituye una configuración certificada para producción.

La última batería completa de Playwright no fue aprobada en su totalidad.
