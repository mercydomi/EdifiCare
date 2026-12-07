# Evidencias de pagos y balance

Fecha: 7 de diciembre de 2026. Todas las pruebas de base de datos usaron PostgreSQL.

- Antes de esta etapa: Auth 18, Finance 37 y Community 15 pruebas aprobadas; commit local `9fbd409`.
- Migraciones aplicadas: `cuotas.0002_periodomensual_tecnico`, `pagos.0001_initial` y `pagos.0002_eventopagogasto`.
- Pruebas finales: Auth 18, Finance 47 y Community 15; sin fallos. Finance incluye validación concurrente, sobrepago, duplicados, pagos parciales, rechazo, aislamiento, recibos, balance y reversión.
- Flujo HTTP aislado en 01/2038: gastos S/ 3,000.00; diez cuotas S/ 300.00; pago S/ 300.00 pendiente; ingresos antes de validar S/ 0.00; tras validar: recibo PAGADA, ingresos S/ 300.00, cuentas pendientes S/ 2,700.00. Al marcar pagado un gasto de S/ 480.00: egresos S/ 480.00 y saldo de caja del periodo S/ -180.00.
- Los periodos técnicos 01/2040 y 01/2038 se conservaron marcados `tecnico=true` y se excluyen de las consultas normales; no se borraron datos.
- Periodo principal 12/2026 comprobado: BORRADOR, tres gastos aprobados por S/ 3,000.00 y cero cuotas.
- Compilación de producción, validación TypeScript y lint: correctos.
- Las rutas solicitadas se comprobaron por HTTP. HTTP 200 verifica la entrega SPA, no la presentación ni la interacción visual.
- El navegador integrado no estaba disponible. Queda pendiente la revisión manual de las pantallas, incluida su adaptación móvil.
- No se registraron contraseñas ni tokens en estas evidencias.
