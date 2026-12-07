# Evidencia de Auth

Fecha: 7 de diciembre de 2026. Pruebas ejecutadas en PostgreSQL, sin SQLite.

- Migraciones de `cuentas` y `token_blacklist`: aplicadas; `manage.py check`: sin problemas.
- `manage.py test cuentas --noinput -v 1` con base temporal PostgreSQL exclusiva: 16 pruebas, 16 aprobadas, 0 fallidas (61,813 segundos). La base temporal fue creada y eliminada por el ejecutor de pruebas.
- Pruebas: login y correo sin distinción de mayúsculas, contraseña errónea, usuario inactivo, ausencia de token, token inválido y expirado, perfil, rotación y reutilización, cierre de sesión y revocación, roles, aislamiento por edificio, escalada de privilegios, creación y unicidad de correo, límite de intentos e idempotencia del comando de usuarios.
- Ejecución repetida de `crear_usuarios_demo`: cuatro usuarios creados en la primera ejecución y conservados sin cambios en la segunda.
- HTTP en Auth 18001: login 200; me 200 con rol administrador; listado 200 con tres cuentas del edificio principal; refresh 200; logout 204; refresh revocado 401.
- HTTP adicional: residente intentando listar usuarios 403; PATCH autorizado 200; POST con correo duplicado 400. `/health/`: 200.
- `git check-ignore` confirma exclusión de `.env.demo` y de ambas claves PEM. No se registraron contraseñas ni tokens.

Pendiente: validación del UUID de departamento contra Finance, controles distribuidos para producción y mecanismo de cookies protegido para el futuro frontend. Véase `docs/autenticacion.md`.
