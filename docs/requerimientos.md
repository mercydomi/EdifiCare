# Requerimientos

## Funcionales

- Panel por departamento con recibos mensuales, validación de pagos y balance de ingresos y egresos.
- Administración de edificios, departamentos, periodos y gastos; generación de cuotas prorrateadas.
- Calendario para reservar salón y parrillas, evitando superposiciones.
- Muro de comunicados oficiales.
- Inicio de sesión y autorización por roles ADMIN_EDIFICIO y RESIDENTE, con aislamiento de datos por edificio y departamento.

## No funcionales

- Importes en soles (PEN), precisión decimal y operaciones financieras atómicas.
- Comunicación segura en despliegue, secretos fuera del repositorio, mínimo privilegio y protección de datos personales.
- Interfaz accesible, adaptable a computadoras y celulares, y en español.
- Servicios independientes, configuración por entorno, PostgreSQL persistente y comprobaciones de salud.
- Pruebas automatizadas para reglas críticas y procedimientos de respaldo y recuperación antes de producción.

## Estado

Implementados: infraestructura PostgreSQL, autenticación, autorización, edificios, departamentos, gastos, cuotas, pagos, balance, áreas, reservas y comunicados. Pendientes: cierre definitivo, preparación de producción y revisión visual completa.
