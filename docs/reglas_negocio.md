# Reglas de negocio propuestas

- ADMIN_EDIFICIO administra únicamente edificios asignados; RESIDENTE consulta solo sus departamentos y la información comunitaria de su edificio. Toda operación se valida en servidor.
- Los gastos aprobados del periodo se prorratean por coeficientes vigentes. Se usa `Decimal`, nunca `float`; en centavos se asigna a cada cuota la parte entera y se distribuyen los centavos restantes por mayor residuo, con desempate determinista por identificador de departamento. La suma debe coincidir exactamente con los gastos.
- La generación corre en una transacción, bloquea el periodo y aplica unicidad de edificio, periodo y departamento. Un reintento no debe generar cuotas duplicadas.
- Los pagos pueden ser parciales; se registran pendientes y solo cuentan como recaudación cuando son validados. Una restricción única y una clave de idempotencia evitan duplicados; se bloquea la cuota al validar para impedir sobrepagos.
- Gastos registrados son obligaciones contabilizadas; gastos pagados son egresos efectivos. Ingresos recaudados son pagos validados. Cuentas pendientes son cuotas menos pagos validados. Saldo de caja es saldo inicial más ingresos recaudados menos gastos pagados; no equivale al resultado devengado.
- Las reservas confirmadas de una misma área no pueden solaparse. La creación y confirmación bloquean el área, verifican disponibilidad y las confirmaciones cuentan con una restricción de exclusión PostgreSQL.
- Solo administradores autorizados publican comunicados. Datos personales se recopilan al mínimo, se protegen mediante controles de acceso y no se incluyen en registros innecesarios.

El prorrateo, la generación de cuotas, el registro y validación de pagos, el balance por periodo, las reservas y los comunicados están implementados. Los pagos pendientes y rechazados no son ingresos; al validar se bloquea el edificio y la cuota, se impide superar su saldo y se actualiza su estado. El vencimiento es independiente del estado parcial. El saldo de caja del periodo es ingresos validados menos gastos efectivamente pagados; no es saldo acumulado. El cierre definitivo sigue pendiente.
