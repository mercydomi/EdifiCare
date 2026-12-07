# API de comunidad

Community valida JWT y consulta a Auth para obtener la identidad vigente. Todas las consultas se restringen al edificio del usuario; los residentes solo acceden al historial de sus propias reservas. El calendario devuelve exclusivamente área, inicio y fin de intervalos confirmados, sin datos personales.

- `GET/POST /api/areas/` y `GET/PATCH /api/areas/{id}/`: catálogo y gestión de áreas. Solo administración crea o edita; residentes ven áreas activas.
- `GET /api/areas/{id}/disponibilidad/?fecha=AAAA-MM-DD`: horario del área e intervalos confirmados.
- `GET /api/calendario/?anio=AAAA&mes=M&area=UUID`: intervalos confirmados del mes; área opcional.
- `GET/POST /api/reservas/`: administración consulta el edificio; residentes consultan y crean solo sus solicitudes. Filtros `estado`, `area_id` y `proximas=true`; paginación `page` y `page_size`.
- `GET /api/reservas/{id}/`, `GET /api/reservas/{id}/historial/` y `POST /api/reservas/{id}/{confirmar|rechazar|cancelar|finalizar}/`: administración confirma y rechaza; puede finalizar una confirmada ya terminada. El residente cancela solo sus propias reservas pendientes o confirmadas antes del inicio. Rechazar requiere `motivo`.
- `GET/POST /api/comunicados/`, `GET/PATCH /api/comunicados/{id}/` y `POST /api/comunicados/{id}/{publicar|archivar}/`: administración crea y edita borradores, publica y archiva. Residentes solo ven publicaciones vigentes de su edificio. Filtros `search`, `categoria`, `prioridad`, `estado`, `desde` y `hasta`.

La zona horaria de negocio es America/Lima. Las reservas deben ser futuras, comenzar y terminar el mismo día dentro del horario del área, no exceder la duración o capacidad, y usar un área activa. Las solicitudes pendientes pueden coincidir entre sí, pero el servidor verifica las confirmadas tanto al solicitar como al confirmar. La transacción bloquea primero el área; PostgreSQL aplica además una restricción de exclusión GiST sobre área y rango temporal `[inicio, fin)` para confirmadas. Los eventos de solicitud y cambios de estado se registran con actor y fecha; no existe borrado público. Las reservas creadas antes de la migración de eventos conservan su estado, pero no tienen eventos históricos reconstruidos.

React muestra el contenido de comunicados como texto, sin interpretar HTML. Los horarios verdes del calendario usan intervalos de hasta una hora, sin superar la duración máxima del área, que no se cruzan con confirmadas en el momento de la consulta; no representan una reserva ni garantizan la aprobación posterior.

Para datos ficticios, ejecute `crear_comunidad_demo`. Los UUID de los edificios y departamentos coinciden con los datos de demostración de Finance; los IDs predeterminados de Auth son administrador 1, residente 1: 2 y residente 2: 3. Si en otra instalación difieren, pase `--admin-id`, `--residente1-id` y `--residente2-id`. El comando es idempotente y no actualiza fechas ni registros existentes, incluso si una reserva de ejemplo ya pasó.
