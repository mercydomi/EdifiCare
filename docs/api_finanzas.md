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
