# Modelo de datos preliminar

| Servicio | Entidad | Relaciones y propósito |
|---|---|---|
| Auth | Usuario, membresía | Usuario vinculado a edificio y, para residente, a uno o más departamentos mediante identificadores externos. |
| Finance | Edificio, departamento | Un edificio tiene departamentos con coeficiente de participación y vigencia. |
| Finance | Periodo, gasto | Un periodo mensual pertenece a un edificio y agrupa gastos registrados, aprobados y pagados. |
| Finance | Cuota, pago | Una cuota por departamento y periodo; puede recibir pagos parciales y cada pago tiene estado de validación y referencia. |
| Community | Área, reserva | Un edificio tiene áreas; cada reserva corresponde a un área, departamento y rango horario. |
| Community | Comunicado | Pertenece a edificio, tiene autor, contenido y fecha de publicación. |

Edificio y Departamento están implementados en Finance con UUID, relaciones locales, restricciones de unicidad y validación de área, piso y coeficiente. El resto de entidades financieras y comunitarias sigue propuesto. Las relaciones entre servicios usan identificadores y validaciones explícitas, sin claves foráneas entre bases. Los importes usarán decimal exacto y moneda PEN; las fechas de negocio usan America/Lima.
