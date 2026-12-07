# Autenticación de Auth

Auth conserva `auth.User` de Django y su hash de contraseña; `Perfil` añade rol y UUID externos. El índice PostgreSQL sobre `lower(email)` impide correos duplicados no vacíos. Login acepta correo y contraseña y rechaza usuarios inactivos. Solo un ADMIN_EDIFICIO puede listar usuarios y modificar nombre, apellido o estado de residentes de su edificio. La creación pública está suspendida hasta verificar la pertenencia del departamento; las asignaciones no se modifican mediante PATCH.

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
- `GET /api/auth/users/`: solo administrador del edificio. `POST /api/auth/users/`: devuelve 503 para administradores mientras no exista validación de departamento y 403 para residentes.
- `PATCH /api/auth/users/{id}/`: solo administrador del mismo edificio y solo nombres, apellidos o activo de residentes.

RS256 firma con clave privada solo en Auth. Finance y Community usan únicamente la clave pública y comprueban firma, algoritmo, issuer `edificare-auth`, audiencia `edificare`, expiración y tipo access; rechazan refresh. Después consultan `/api/auth/me/` en cada solicitud para obtener identidad, estado, rol y ámbito vigentes, sin copiar usuarios. Fallan cerrados si Auth no responde. Configure `AUTH_PUBLIC_KEY_PATH` y `AUTH_USERINFO_URL` para cada despliegue; en desarrollo apuntan respectivamente a la clave pública local y a Auth en localhost. Nunca distribuya la clave privada. En producción use transporte autenticado y cifrado entre servicios, con URL y certificados controlados.

El access dura 5 minutos y el refresh 8 horas. Revocar el refresh no invalida un access ya emitido: este sigue válido hasta su expiración. La comprobación de Auth en cada solicitud reduce la ventana de roles o asignaciones desactualizados y es necesaria también para operaciones sensibles; debe fallar cerrada. La disponibilidad de Finance y Community para solicitudes protegidas depende por tanto de Auth.

El límite de login es 5 intentos por minuto por IP mediante el caché local de Django; es una protección de desarrollo por proceso, no un límite distribuido ni resistente a ataques distribuidos. Para producción se requiere almacenamiento compartido y una política de límites reforzada.

## Sesión React

La API JWT anterior continúa disponible para clientes existentes. Para el navegador se usan `/api/session/csrf/`, `login/`, `refresh/` y `logout/`: el refresh se guarda en cookie HttpOnly con ruta restringida y SameSite=Lax; las operaciones POST exigen CSRF y los orígenes permitidos son explícitos. El access se conserva solo en memoria. Al recargar, React obtiene un CSRF nuevo y renueva la sesión; las renovaciones concurrentes en una misma pestaña comparten una promesa. Cerrar sesión revoca el refresh. No se utilizan localStorage ni sessionStorage.

En desarrollo la URL del frontend debe ser `http://localhost:5173` y la de Auth `http://localhost:18001`, para compartir sitio de cookies. En el `.env` local se usa `AUTH_COOKIE_SECURE=false` para HTTP; el valor predeterminado es true. En producción se requiere HTTPS, `AUTH_COOKIE_SECURE=true`, configuración explícita de orígenes y controles XSS. La coordinación entre pestañas distintas no está implementada; la rotación simultánea en varias pestañas puede forzar un nuevo inicio de sesión.

## Limitación de asignaciones

Finance todavía no ofrece el catálogo de departamentos: Auth rechaza cualquier creación pública que requiera una asignación hasta contar con validación real. Las cuentas de demostración preexistentes se conservan.

Contrato propuesto, aún no implementado: Auth consultará a Finance mediante autenticación entre servicios `GET /api/interno/edificios/{edificio_uuid}/departamentos/{departamento_uuid}/`. Finance responderá 200 solo si el departamento existe, pertenece al edificio y está activo; 404 si no cumple y 503 ante indisponibilidad. Auth verificará además que el administrador pertenezca al edificio, y rechazará la asignación ante 404, 503, timeout o respuesta no verificable. El canal deberá usar autenticación de servicio y TLS, no confiar en parámetros de un cliente.

## Permisos en servicios

`seguridad.permisos` contiene usuario autenticado, administrador, residente y permisos de objeto por edificio y departamento. Los endpoints de verificación comprueban identidades y objetos de prueba, no entidades reales. Para futuras listas, filtrar el queryset por el edificio autenticado y, para residentes, por su departamento; para detalle aplicar `check_object_permissions`; en escritura derivar el edificio de la identidad y validar el departamento en Finance dentro de la transacción. No basta con permisos de objeto para filtrar listados. Los IDs de ruta o cuerpo nunca confieren autoridad.
