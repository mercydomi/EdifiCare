# Modelo de datos preliminar

| Servicio | Entidad | Relaciones y propósito |
|---|---|---|
| Auth | Usuario, membresía | Usuario vinculado a edificio y, para residente, a uno o más departamentos mediante identificadores externos. |
| Finance | Edificio, departamento | Un edificio tiene departamentos con coeficiente de participación y vigencia. |
| Finance | Periodo, gasto | Un periodo mensual pertenece a un edificio y agrupa gastos registrados, aprobados y pagados. |
| Finance | Cuota, pago | Una cuota por departamento y periodo; puede recibir pagos parciales y cada pago tiene estado de validación y referencia. |
| Community | Área, reserva | Un edificio tiene áreas; cada reserva corresponde a un área, departamento y rango horario. |
| Community | Comunicado | Pertenece a edificio, tiene autor, contenido y fecha de publicación. |

Edificio, Departamento, PeriodoMensual, Gasto, Cuota y Pago están implementados en Finance. El periodo es único por edificio y mes; la cuota es única por periodo y departamento y conserva el coeficiente aplicado. Pago conserva registrador, validador, estado y motivo de rechazo; el código de operación es único por edificio sin distinción de mayúsculas. Gasto distingue aprobación y pago; EventoPagoGasto registra cada cambio de pago con administrador y fecha. Community implementa AreaComun, Reserva y Comunicado con referencias externas a edificio, departamento y usuario. Las relaciones entre servicios usan identificadores, sin claves foráneas entre bases. Los importes usan Decimal en PEN; las fechas de negocio usan America/Lima.
