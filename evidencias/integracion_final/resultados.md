# Integración funcional y seguridad

Fecha: 7 de diciembre de 2026.

## Resultados

| Validación | Resultado |
| --- | --- |
| Auth, pruebas en PostgreSQL | 18 aprobadas, 0 fallidas |
| Finance, pruebas en PostgreSQL | 47 aprobadas, 0 fallidas |
| Community, pruebas en PostgreSQL | 29 aprobadas, 0 fallidas |
| Chrome con Playwright, batería final | 6 aprobadas, 0 fallidas |
| Compilación de producción y TypeScript | Aprobados |
| Lint | Aprobado |
| Restauración sin confirmación | Rechazada, código 1 |
| Restauración confirmada en desarrollo | Dos ejecuciones exitosas consecutivas, código 0 |

La ejecución final de Playwright usó `npx.cmd playwright test --workers=1`. En intentos anteriores hubo dos expectativas incorrectas, un límite de inicio de sesión y un defecto de la tabla de balance al seleccionar nuevamente el mismo periodo. Se ajustaron las expectativas y la espera ante HTTP 429, y se corrigió la tabla. Tras estos cambios el recorrido integral y la batería completa pasaron.

## Flujo financiero

Desde Chrome se creó un periodo ficticio de noviembre separado del periodo principal, se registraron tres gastos aprobados de S/ 1,000.00, se previsualizaron y generaron diez cuotas de S/ 300.00, y se registró y validó un pago de S/ 300.00. La interfaz mostró el recibo del departamento 101 como pagado y sin saldo, ingresos de S/ 300.00, cuentas pendientes de S/ 2,700.00 y saldo de caja de S/ 300.00.

Las pruebas usaron periodos separados dentro del mismo edificio de demostración; no son un edificio ni una base de datos aislados. Tras la ejecución, cuatro periodos identificados por sus tres gastos ficticios específicos se marcaron como técnicos y quedaron conservados en PostgreSQL, excluidos de los listados ordinarios. No se eliminaron datos. La primera consulta de clasificación falló porque PostgreSQL no permite `FOR UPDATE` con `DISTINCT`; se corrigió la consulta y se completó la clasificación.

## Reservas y sesiones

El residente solicitó una reserva, el administrador la confirmó y el residente comprobó el indicador del día y el horario deshabilitado como reservado. La protección del backend frente a solapamientos también forma parte de las pruebas de Community; la prueba de navegador no constituye una prueba de carga concurrente. Tres reservas ficticias de estas ejecuciones se cancelaron mediante la lógica de negocio para liberar los horarios, conservando sus eventos.

Se comprobó la renovación simultánea en dos pestañas de Chrome y la propagación del cierre de sesión. La coordinación usa Web Locks y BroadcastChannel sin intercambiar tokens; no garantiza serialización en navegadores que no soporten Web Locks. Se rotaron las contraseñas del administrador y primer residente de demostración y se actualizaron sus valores locales; además se invalidaron 11 tokens de renovación existentes. Los tokens de acceso ya emitidos conservan su vigencia corta.

## Escenario principal y seguridad

La restauración exige confirmación explícita y comprueba DEBUG, base local, edificio, periodo en borrador y ausencia de cuotas; rechaza gastos ajenos, duplicados o con historial. No borra información general. La consulta final confirmó diciembre de 2026 en BORRADOR, tres gastos aprobados por S/ 3,000.00 y cero cuotas. PostgreSQL estaba `healthy`, y Auth, Finance, Community y el frontend respondieron HTTP 200.

Las claves privadas y archivos de entorno están excluidos de Git. Se compararon 176 archivos versionados, no ignorados o presentes en evidencias con los valores sensibles locales sin encontrar coincidencias; no quedaron diagnósticos `error-context.md`. Esta búsqueda no detecta necesariamente secretos desconocidos o transformados. La revisión de autorización confirmó filtros por edificio y departamento y la consulta de Auth a Finance para verificar que el departamento y edificio están activos al asignar un residente. La comprobación no es una transacción distribuida y no garantiza que la asignación siga activa después. Las transacciones, restricciones y bloqueos en PostgreSQL protegen operaciones críticas, pero no se ha ejecutado una prueba de carga distribuida.

Para producción siguen pendientes, entre otros, HTTPS, configuración estricta de hosts, orígenes y cookies, gestión y rotación de secretos, protección y cifrado del tráfico entre servicios, límites de intentos compartidos entre réplicas y revisión de cabeceras y CSP. No se ha validado todavía Docker/Kubernetes de producción.
