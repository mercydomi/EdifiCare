# Evidencias de edificios y departamentos

- PostgreSQL y los tres servicios de EdifiCare se iniciaron; migración `inmuebles.0001_initial`: OK.
- `crear_inmuebles_demo` se ejecutó dos veces. Consulta real: dos edificios, diez departamentos principales, suma de coeficientes 100.0000.
- Finance: 24 pruebas aprobadas, 0 fallidas, incluidas 15 pruebas de seguridad y 9 del catálogo en PostgreSQL temporal.
- Community: 15 pruebas aprobadas, 0 fallidas. Auth: regresión de 17 pruebas aprobadas; prueba adicional de asignación y rechazo con respuesta simulada de Finance: aprobada.
- HTTP real: edificio principal 200; lista 200 con diez departamentos; indicadores 200 con diez activos. Residente consultó solo su departamento 101 y recibió 403 al consultar indicadores administrativos.
- Contrato interno por HTTP: asignación válida 200, sin credencial 403, departamento de otro edificio 404. Solicitud pública Auth para asignar un departamento de otro edificio: 400.
- Build de frontend, validación TypeScript y lint: correctos.
- Las cuatro URLs solicitadas respondieron HTTP 200 mediante Vite. Esto verifica entrega de la aplicación, no la interacción visual ni sus permisos renderizados.
- El navegador integrado devolvió `The browser access host is unavailable`; queda pendiente revisión visual y funcional manual.
- Una prueba HTTP completa creó un residente ficticio con departamento válido (201) y después eliminó únicamente ese usuario temporal. La prueba automatizada de Auth simuló la respuesta de Finance. La carrera entre validación y desactivación sigue pendiente para producción.
