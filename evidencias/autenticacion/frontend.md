# Evidencias de autenticación frontend

Fecha: 7 de diciembre de 2026.

- Compilación `npm.cmd run build`: correcta, incluidos TypeScript y Vite.
- `npm.cmd exec tsc -- --noEmit -p tsconfig.app.json`: correcto. `npm.cmd run lint`: correcto sin advertencias.
- Regresión: Auth 17 pruebas aprobadas (las 16 anteriores y una de sesión), Finance 15 aprobadas y Community 15 aprobadas; 0 fallidas. Auth utilizó PostgreSQL temporal.
- HTTP real: login de administrador y residente 200 con roles esperados; contraseña incorrecta 401. Login sin CSRF 403.
- Cookie de refresh: HttpOnly verificada; sin campo refresh en JSON de login; rotación verificada; logout 204; reutilización posterior 401 en ambos roles. La cookie se usa para obtener un access nuevo, mecanismo de recuperación tras recarga.
- Solicitud CSRF desde `http://localhost:5173`: HTTP 200, CORS con origen explícito y credenciales permitidas.
- `/login`, `/admin` y `/residente` servidas por Vite con HTTP 200; esto verifica entrega SPA, no la navegación ni permisos renderizados.
- Los tres `/health/` y el frontend responden HTTP 200.
- El navegador integrado devolvió `The browser access host is unavailable`. Pendiente revisión manual visual y funcional en navegador de redirecciones, recuperación tras recarga, expiración y manejo de errores. La coordinación de renovaciones está implementada en memoria por pestaña; no se probó concurrencia real entre pestañas.
- Los archivos `.env`, `.env.demo` y la clave privada están ignorados por Git. No se registraron contraseñas ni tokens.
