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

Implementados: infraestructura PostgreSQL, configuración Django y salud conectada a base de datos, frontend provisional con estados reales. Planificados: identidad, autorización, cuotas, pagos, balance, reservas y comunicados.
