# Evidencias de autenticación distribuida

Fecha: 7 de diciembre de 2026.

- Auth antes de consolidar: 16 pruebas aprobadas, 0 fallidas, en PostgreSQL temporal. Commit local `08b3487`.
- Auth después de suspender asignaciones públicas: 16 pruebas aprobadas, 0 fallidas, en PostgreSQL temporal.
- Finance: `manage.py test seguridad -v 2`: 15 pruebas aprobadas, 0 fallidas.
- Community: el mismo conjunto: 15 pruebas aprobadas, 0 fallidas.
- Las pruebas incluyen firma, manipulación, expiración, emisor, audiencia, refresh, identidad, roles, ámbito, cuerpo de solicitud, inactividad e indisponibilidad de Auth. Las pruebas unitarias usan claves efímeras y simulan la consulta de identidad; la integración HTTP siguiente usa tokens reales de Auth.
- `manage.py check` en los tres servicios: sin problemas.
- PostgreSQL `edificare-postgres`: healthy. Los tres endpoints `/health/` respondieron HTTP 200 y confirmaron conexión a sus bases.
- Pruebas HTTP con tokens reales emitidos por Auth, tanto en Finance 18002 como Community 18003: identidad administrador 200; operación administrativa 200; residente en operación administrativa 403; refresh usado como access 401; ámbito propio 200; otro edificio 403.
- POST público de creación de usuario por administrador: HTTP 503 mientras falta el catálogo de departamentos.
- `.env`, `.env.demo` y clave privada permanecen ignorados; no se registraron tokens ni contraseñas.

Las pruebas de ámbito usan objetos de verificación, no modelos de negocio. La pertenencia real de departamentos sigue pendiente del catálogo Finance; la creación pública de residentes está suspendida.
