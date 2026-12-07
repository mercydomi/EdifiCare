# Autenticación de Auth

Auth conserva `auth.User` de Django y su hash de contraseña; `Perfil` añade rol y UUID externos. El índice PostgreSQL sobre `lower(email)` impide correos duplicados no vacíos. Login acepta correo y contraseña y rechaza usuarios inactivos. Solo un ADMIN_EDIFICIO puede listar y crear residentes de su edificio y modificar nombre, apellido o estado de residentes de su edificio. Los roles y el edificio no se aceptan en solicitudes de creación ni modificación; las asignaciones no se modifican mediante PATCH.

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
- `GET /api/auth/users/` y `POST /api/auth/users/`: solo administrador; crea exclusivamente residentes en su edificio.
- `PATCH /api/auth/users/{id}/`: solo administrador del mismo edificio y solo nombres, apellidos o activo de residentes.

RS256 firma con clave privada solo en Auth; los verificadores deben usar exclusivamente la clave pública, comprobar firma, algoritmo, issuer `edificare-auth`, audiencia `edificare`, expiración y tipo de token, y comprobar vigencia de usuario y pertenencia mediante Auth. El access dura 5 minutos y el refresh 8 horas. Revocar el refresh no invalida un access ya emitido: este sigue válido hasta su expiración. La desactivación se comprueba al autenticar en Auth; otros servicios necesitarán una comprobación de estado apropiada antes de operar.

El límite de login es 5 intentos por minuto por IP mediante el caché local de Django; es una protección de desarrollo por proceso, no un límite distribuido ni resistente a ataques distribuidos. Para producción se requiere almacenamiento compartido y una política de límites reforzada.

## Sesión React planificada

La API actual devuelve el refresh en el cuerpo JSON y no instala cookies. Antes de integrar React en un despliegue real, implementar un backend de sesión que entregue refresh mediante cookie `HttpOnly`, `Secure`, `SameSite` apropiado y protección CSRF; conservar access solo en memoria y rotar el refresh. No guardar refresh en localStorage. Se requiere HTTPS, política de orígenes estricta y controles XSS. Este mecanismo aún no está implementado.

## Limitación de asignaciones

Finance todavía no ofrece un catálogo o contrato de autorización de departamentos. El administrador solo puede crear dentro de su edificio, pero el UUID de departamento suministrado no puede contrastarse todavía con Finance. La asignación de departamento debe validarse contra un origen confiable antes de habilitar acceso a datos reales. El aislamiento probado aquí se refiere a los registros y operaciones de Auth; Finance y Community aún deben implementar su propia validación.
