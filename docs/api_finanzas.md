# API de gastos y cuotas

Todas las rutas requieren access JWT y un perfil vigente. Administración opera solo sobre su edificio. Los campos de edificio, responsable, estado del periodo e importes calculados se derivan en el servidor.

- `GET/POST /api/periodos/`: lista y crea periodos.
- `GET/PATCH /api/periodos/{id}/`: consulta o edita un borrador.
- `GET/POST /api/periodos/{id}/gastos/` y `GET/PATCH/DELETE /api/periodos/{id}/gastos/{gasto_id}/`: gastos del periodo; solo se escriben en borrador.
- `GET /api/periodos/{id}/resumen/`: total registrado, aprobado, pagado y suma por categoría. Pagado indica egreso efectivo, no ingreso por cuotas.
- `GET /api/periodos/{id}/previsualizar/`: calcula sin persistir.
- `POST /api/periodos/{id}/generar/`: recalcula y genera atómicamente; un segundo intento se rechaza.
- `GET /api/periodos/{id}/cuotas/`: cuotas generadas para administración.
- `GET /api/recibos/`: cuotas del departamento del residente autenticado.

El cálculo usa únicamente gastos aprobados y departamentos activos. Sus coeficientes deben sumar exactamente 100; no se normalizan. Cada participación exacta en centavos se redondea hacia abajo y los centavos restantes se asignan por mayor residuo, con desempate por número y UUID. El coeficiente se guarda en la cuota. No se ha implementado el cierre definitivo ni el pago de cuotas.

En desarrollo, `crear_gastos_demo` prepara el periodo 12/2026 con agua S/ 480.00, luz S/ 720.00 y vigilancia S/ 1,800.00; no genera cuotas. El comando no modifica periodos ya generados.

## Pagos y balance

- `GET/POST /api/pagos/`: listado paginado y registro; filtros `periodo`, `departamento`, `estado` y `search` por número o código. Administradores ven su edificio; residentes ven únicamente su departamento.
- `GET /api/pagos/{id}/` y `GET /api/cuotas/{id}/pagos/`: detalle, historial y saldo autorizado.
- `POST /api/pagos/{id}/validar/` y `POST /api/pagos/{id}/rechazar/`: administración; rechazo requiere `motivo`. El código de operación es único por edificio.
- `GET /api/periodos/{id}/balance/` y `GET /api/balance/`: resumen agregado autorizado, sin datos personales de otros departamentos. El saldo de caja corresponde al periodo, no a un acumulado histórico.
- `GET /api/periodos/{id}/recaudacion/`: obligaciones por departamento, solo administración.
- `POST /api/periodos/{id}/gastos/{gasto_id}/pago/`: actualiza únicamente el estado efectivo del gasto con `pagado` booleano, sin alterar importe ni cuotas generadas.

La cuota expone monto, importe validado, saldo, estado y vencimiento por separado. Los pagos pendientes y rechazados no reducen deuda ni aumentan ingresos. La validación es atómica y rechaza doble validación y sobrepagos.

Los periodos de prueba 01/2040 y 01/2038 se conservan marcados como técnicos; no aparecen en la API ordinaria ni en indicadores o recibos. El periodo 12/2026 permanece independiente para la demostración.
