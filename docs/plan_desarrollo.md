# Plan de desarrollo

1. Base técnica: PostgreSQL, tres servicios y frontend provisional. Aceptación: checks, migraciones, salud real y compilación correctos.
2. Auth y roles: inicio de sesión JWT y membresías. Aceptación: accesos permitidos y denegados por edificio y departamento.
3. Finance: edificios, departamentos, gastos y cuotas. Aceptación: suma exacta y generación idempotente probadas con centavos y concurrencia.
4. Pagos y balances: parciales, validación, caja y cuentas pendientes. Aceptación: pago validado actualiza saldo sin duplicaciones.
5. Community: reservas y comunicados. Aceptación: se rechazan reservas solapadas y los comunicados se filtran por edificio.
6. Integración y demostración: pruebas completas y datos peruanos simulados.

## Evaluación de diez minutos

Iniciar como administrador, seleccionar edificio y periodo, registrar gastos de agua, luz y vigilancia en PEN, generar cuotas, demostrar que suman los gastos, validar el pago de un departamento y mostrar el recibo y saldo de caja actualizados. Las funciones de esta demostración siguen pendientes.
