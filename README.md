# EdifiCare - Gestión residencial Fabre

EdifiCare es una plataforma web de administración residencial desarrollada como caso práctico académico de Inmobiliaria Fabre, Huancayo, Perú. Centraliza la gestión de departamentos, residentes, gastos de mantenimiento, pagos y espacios comunes. No gestiona la venta de inmuebles ni créditos hipotecarios.

## Funcionalidades

- **Administrador general:** gestión de administradores y residentes, creación y edición de cuentas, restablecimiento de contraseñas, activación y desactivación de usuarios y balance financiero consolidado por residencial y periodo.
- **Administrador de edificio:** gestión de departamentos, residentes de su edificio, gastos, cuotas, validación de pagos, balance, áreas comunes, reservas y comunicados. No puede restablecer contraseñas de cuentas existentes.
- **Residente:** consulta de recibos, saldos, pagos, balance de su edificio, comunicados y reservas de áreas comunes.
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
- Infraestructura: Docker Compose, Gunicorn y Nginx.

```text
EdifiCare/
├── backend/
│   ├── auth_service/        # Autenticación y usuarios
│   ├── finance_service/     # Inmuebles, cuotas, gastos y pagos
│   └── community_service/   # Áreas, reservas y comunicados
├── frontend/                # Aplicación web
└── infrastructure/          # Configuración de infraestructura
```

## Instalación y ejecución

Requisitos: Git, Docker Desktop con Docker Compose y, para desarrollo local del frontend, Node.js y npm.

```bash
git clone -b Brittany_Gonzales https://github.com/mercydomi/EdifiCare.git
cd EdifiCare
cp .env.example .env
```

Configurar las variables de `.env` según el archivo de ejemplo, incluyendo credenciales de PostgreSQL, claves de autenticación y token interno compartido. No publicar estos valores.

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
docker compose exec community python manage.py configurar_tarifas_fabre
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

## Pruebas y mantenimiento

```bash
docker compose exec auth python manage.py test cuentas
docker compose exec finance python manage.py test cuotas pagos
docker compose exec community python manage.py test comunidad
```

Para detener el sistema: `docker compose down`. No utilizar `-v` si se desea conservar la información de PostgreSQL.

## Alcance y estado

Las tarifas de reservas se registran de forma independiente; su integración con los recibos mensuales, las suscripciones de servicios particulares, la programación automática de gastos y Google OAuth quedan como mejoras futuras. La actualización del administrador general requiere verificar las migraciones, compilación y pruebas de permisos en la instalación local.

Proyecto académico colaborativo. Rama de desarrollo: `Brittany_Gonzales`. No es una plataforma oficial de Inmobiliaria Fabre ni procesa transacciones bancarias reales.
