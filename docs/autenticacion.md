# Autenticación de Auth

Auth conserva `auth.User` de Django y su hash de contraseña; `Perfil` añade rol y UUID externos. El índice PostgreSQL sobre `lower(email)` impide correos duplicados no vacíos. Login acepta correo y contraseña y rechaza usuarios inactivos. Solo un ADMIN_EDIFICIO puede listar usuarios, crear residentes con departamento validado y modificar nombre, apellido o estado de residentes de su edificio. Las asignaciones no se modifican mediante PATCH.

## Preparación local

```powershell
.\.venv\Scripts\python.exe scripts/generar_claves_auth.py
.\.venv\Scripts\python.exe backend/auth_service/manage.py migrate
.\.venv\Scripts\python.exe scripts/generar_credenciales_demo.py
.\.venv\Scripts\python.exe backend/auth_service/manage.py crear_usuarios_demo
.\.venv\Scripts\python.exe backend/auth_service/manage.py runserver 127.0.0.1:18001
```

Los generadores fallan si su archivo ya existe y no deben repetirse sobre credenciales existentes. La clave privada y pública quedan en `backend/auth_service/keys/`; `.pem` está ignorado. Proteja el acceso al archivo privado mediante permisos del sistema adecuados y nunca lo distribuya. La pública puede copiarse de forma confiable a los verificadores sin proporcionar la privada. Las credenciales simuladas están exclusivamente en `.env.demo`, ignorado por Git; consúltelas localmente y no las comparta. Los correos son admin@example.com, residente1@example.com, residente2@example.com y otro@example.com. El comando de datos es idempotente y no actualiza cuentas existentes ni sus contraseñas.

## API y límites

- `POST /api/auth/login/`: `correo` y `password`; devuelve access, refresh y perfil.
- `POST /api/auth/refresh/`: recibe refresh; devuelve nuevo access y nuevo refresh, y revoca el anterior.
- `POST /api/auth/logout/`: requiere access Bearer y refresh del mismo usuario; lo revoca.
- `GET /api/auth/me/`: devuelve el perfil propio.
- `GET /api/auth/users/` y `POST /api/auth/users/`: solo administrador del edificio. La creación valida el departamento en Finance y falla cerrada ante indisponibilidad.
- `PATCH /api/auth/users/{id}/`: solo administrador del mismo edificio y solo nombres, apellidos o activo de residentes.

RS256 firma con clave privada solo en Auth. Finance y Community usan únicamente la clave pública y comprueban firma, algoritmo, issuer `edificare-auth`, audiencia `edificare`, expiración y tipo access; rechazan refresh. Después consultan `/api/auth/me/` en cada solicitud para obtener identidad, estado, rol y ámbito vigentes, sin copiar usuarios. Fallan cerrados si Auth no responde. Configure `AUTH_PUBLIC_KEY_PATH` y `AUTH_USERINFO_URL` para cada despliegue; en desarrollo apuntan respectivamente a la clave pública local y a Auth en localhost. Nunca distribuya la clave privada. En producción use transporte autenticado y cifrado entre servicios, con URL y certificados controlados.

El access dura 5 minutos y el refresh 8 horas. Revocar el refresh no invalida un access ya emitido: este sigue válido hasta su expiración. La comprobación de Auth en cada solicitud reduce la ventana de roles o asignaciones desactualizados y es necesaria también para operaciones sensibles; debe fallar cerrada. La disponibilidad de Finance y Community para solicitudes protegidas depende por tanto de Auth.

El límite de login es 5 intentos por minuto por IP mediante el caché local de Django; es una protección de desarrollo por proceso, no un límite distribuido ni resistente a ataques distribuidos. Para producción se requiere almacenamiento compartido y una política de límites reforzada.

## Sesión React

La API JWT anterior continúa disponible para clientes existentes. Para el navegador se usan `/api/session/csrf/`, `login/`, `refresh/` y `logout/`: el refresh se guarda en cookie HttpOnly con ruta restringida y SameSite=Lax; las operaciones POST exigen CSRF y los orígenes permitidos son explícitos. El access se conserva solo en memoria. Al recargar, React obtiene un CSRF nuevo y renueva la sesión; las renovaciones concurrentes en una misma pestaña comparten una promesa. Cerrar sesión revoca el refresh. No se utilizan localStorage ni sessionStorage.

En desarrollo la URL del frontend debe ser `http://localhost:5173` y la de Auth `http://localhost:18001`, para compartir sitio de cookies. En el `.env` local se usa `AUTH_COOKIE_SECURE=false` para HTTP; el valor predeterminado es true. El frontend serializa login, renovación y cierre entre pestañas mediante Web Locks y difunde el cierre con BroadcastChannel, sin compartir tokens. En navegadores sin Web Locks no se garantiza la serialización y una renovación simultánea puede exigir un nuevo inicio de sesión. En producción se requiere HTTPS, `AUTH_COOKIE_SECURE=true`, configuración explícita de orígenes y controles XSS.

La asignación nueva de residentes consulta Finance y falla cerrada si no puede confirmar que el departamento y su edificio están activos. Esto comprueba el momento de la asignación: no hay una transacción distribuida con la desactivación posterior del departamento. No debe interpretarse como garantía de consistencia continua.

Antes de desplegar: usar `DEBUG=false`, HTTPS, `AUTH_COOKIE_SECURE=true`, orígenes y hosts explícitos, secretos inyectados por un gestor apropiado, claves privadas exclusivas de Auth, comunicación interna autenticada y cifrada, y revisar CSP, cabeceras, copias de seguridad, rotación de claves y límites distribuidos. Los límites en memoria de un único proceso no protegen varias réplicas. Los JWT tienen vida corta; los servicios consultan la identidad vigente en Auth para operaciones protegidas, pero la disponibilidad y latencia de esa consulta deben contemplarse operacionalmente. No se ha validado todavía el despliegue de producción.

## Limitación de asignaciones

Finance ofrece un catálogo de departamentos. Auth consulta Finance antes de crear un residente y conserva las cuentas de demostración existentes.

Contrato interno: Auth consulta `GET /api/interno/edificios/{edificio_uuid}/departamentos/{departamento_uuid}/` con `X-Internal-Token`, definido por `FINANCE_INTERNAL_TOKEN` en el entorno de ambos servicios. Finance responde 200 solo si el departamento y edificio están activos y corresponden; 404 si no, y 403 sin credencial. Auth fija el edificio desde el perfil autenticado, responde 400 para asignaciones inexistentes y 503 ante errores o timeout. La comunicación local usa HTTP en localhost: para producción se requiere TLS autenticado, almacenamiento seguro y rotación del secreto. La comprobación y la creación viven en bases distintas y no son una transacción distribuida: debe resolverse la carrera con una desactivación concurrente antes de un despliegue real.

## Permisos en servicios

`seguridad.permisos` contiene usuario autenticado, administrador, residente y permisos de objeto por edificio y departamento. Los endpoints de verificación comprueban identidades y objetos de prueba, no entidades reales. Para futuras listas, filtrar el queryset por el edificio autenticado y, para residentes, por su departamento; para detalle aplicar `check_object_permissions`; en escritura derivar el edificio de la identidad y validar el departamento en Finance dentro de la transacción. No basta con permisos de objeto para filtrar listados. Los IDs de ruta o cuerpo nunca confieren autoridad.
