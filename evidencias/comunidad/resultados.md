# Evidencias de comunidad

Fecha: 7 de diciembre de 2026. Las pruebas de base de datos usaron PostgreSQL.

- Regresión previa: Auth 18, Finance 47 y Community 15 pruebas aprobadas; pagos y balance consolidados en el commit local `e487add`.
- Community final: 29 pruebas aprobadas, 0 fallidas. Incluyen permisos, horarios, capacidad, aislamiento, visibilidad de comunicados, idempotencia, confirmaciones concurrentes y rechazo directo de solapamiento por la restricción PostgreSQL.
- Migraciones Community: extensión `btree_gist`, modelos y `EventoReserva` aplicadas; `makemigrations --check --dry-run` sin cambios.
- Datos ficticios iniciales: cuatro áreas en el edificio principal, una en otro edificio, dos reservas iniciales y cuatro comunicados publicados. El comando se ejecutó repetidamente sin duplicar esos registros.
- HTTP real: residente listó cuatro áreas activas, creó una solicitud (201), administración la confirmó (200), disponibilidad mostró el intervalo y el residente la canceló (200). Una nueva solicitud verificó el historial SOLICITAR/CANCELAR.
- HTTP real adicional: área técnica ficticia creada (201), editada y desactivada (200), no visible para residente (404); solicitud solapada rechazada (400). El área técnica inactiva permanece en el historial administrativo.
- HTTP real de comunicados: borrador creado (201), publicado (200), visible para residente (200), archivado (200) y posteriormente no visible para residente (404). El comunicado técnico archivado permanece como historial. El residente recibió 403 al intentar crear un comunicado.
- Las reservas técnicas canceladas permanecen en el historial; no se eliminó información de otros proyectos. Una prueba HTTP posterior confirmó la consulta de eventos SOLICITAR y CANCELAR.
- Periodo financiero principal 12/2026 verificado: BORRADOR, gastos aprobados S/ 3,000.00 y cero cuotas.
- Build, TypeScript y lint: correctos. PostgreSQL `healthy`; los tres servicios y las rutas solicitadas respondieron HTTP 200.
- El navegador integrado devolvió `The browser access host is unavailable`: pendiente revisión visual e interacción manual en escritorio y móvil. HTTP 200 solo confirma entrega de la SPA.
- Las reservas creadas antes de la migración de eventos conservan sus datos, pero no tienen eventos retrospectivos reconstruidos.
