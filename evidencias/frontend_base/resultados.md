# Evidencias del frontend base

Fecha: 7 de diciembre de 2026.

- `npm.cmd install --save-exact axios react-router-dom lucide-react tailwindcss @tailwindcss/vite`: completado; 83 paquetes auditados, 0 vulnerabilidades notificadas.
- La compilación inicial detectó una instalación interrumpida de React Router. Se reinstalaron `react-router-dom@7.18.6` y `react-router@7.18.6`.
- `npm.cmd run build`: correcto, TypeScript y Vite completaron la compilación; 2282 módulos transformados.
- `npm.cmd exec tsc -- --noEmit -p tsconfig.app.json`: código 0.
- `npm.cmd run lint`: código 0, sin advertencias.
- Versiones: React y React DOM 19.3.1; Vite 8.4.1; TypeScript 7.0.2; Tailwind y plugin Vite 4.3.5; Axios 1.22.0; React Router y React Router DOM 7.18.6; Lucide React 1.88.0; oxlint 1.96.0.
- Frontend en `http://localhost:5173/`: HTTP 200.
- Solicitudes a `/health/` con Origin `http://localhost:5173`: Auth 18001, Finance 18002 y Community 18003 devolvieron HTTP 200, JSON de conexión y `Access-Control-Allow-Origin: http://localhost:5173`.
- Cliente Axios real cargado mediante Vite SSR: con los tres servicios activos, Auth, Finance y Community devolvieron `true`. Con Auth detenido, devolvió `ECONNREFUSED` mientras Finance y Community devolvieron `true`; Auth se reinició después. El hook convierte el error a estado de desconexión.
- Navegador integrado: no disponible (`The browser access host is unavailable`); pendiente comprobar visualmente los estados y diseño adaptable en navegador.
- Aprobación posterior del usuario: interfaz provisional revisada y aprobada manualmente en escritorio; los tres microservicios aparecieron conectados. La revisión móvil sigue pendiente.
- `git check-ignore`: ignora `.env`, `.venv/pyvenv.cfg`, `frontend/.env.local` y archivos en `node_modules`. Búsqueda de claves privadas y claves Django inseguras: sin coincidencias en archivos revisados.
- Git: repositorio sin commit inicial; archivos del proyecto sin seguimiento al momento de la comprobación.
