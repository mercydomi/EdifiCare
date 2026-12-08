# Matriz de trazabilidad — Caso 14

| Requerimiento | Implementación | Evidencia o prueba |
| --- | --- | --- |
| Acceso y roles por edificio | Auth: inicio de sesión, sesión JWT y permisos; Finance y Community verifican identidad y ámbito | Pruebas `cuentas` y `seguridad`; recorridos de roles Playwright |
| Edificio y departamentos | Finance: catálogo y validación de departamento activo al asignar residentes | Pruebas `inmuebles` y `cuentas`; validación interna de Finance |
| Registro de gastos y prorrateo exacto | Finance: periodos, gastos, previsualización y cuotas con decimales | Pruebas `cuotas`; flujo aislado `integracion-final.spec.ts` |
| Recibos por departamento | Finance: cuotas y recibos del residente | Pruebas `cuotas` y `pagos`; interfaz de recibos |
| Registro y validación de pagos | Finance: pago pendiente, validación y rechazo | Pruebas `pagos`; flujo aislado `integracion-final.spec.ts` |
| Balance transparente | Finance: ingresos validados, gastos aprobados, egresos pagados y caja | Pruebas `pagos`; balance del flujo aislado |
| Reservas de salón y parrillas | Community: áreas, solicitudes, calendario y confirmación con restricción de solapamiento | Pruebas `comunidad`; flujo de reserva en `integracion-final.spec.ts` |
| Comunicados oficiales | Community: borrador, publicación, archivo y consulta por edificio | Pruebas `comunidad`; recorrido `calidad.spec.ts` |
| Interfaz adaptable y en español | React, estilos compartidos y navegación por rol | `calidad.spec.ts`, seis anchos; revisión visual de paneles |
| Persistencia y separación de servicios | PostgreSQL y tres servicios Django | Pruebas Django sobre bases temporales PostgreSQL; comprobaciones `/health/` |

En este equipo, los resultados de las ejecuciones, incluidas limitaciones y fallos, se conservan fuera del repositorio en `Downloads/EdifiCare_Evidencias/integracion_final/`. La existencia de una prueba en esta matriz no implica que todos los escenarios de producción estén validados.

## Restauración académica local

El comando `restaurar_demo_academica` solo opera con `DEBUG=true`, la base local `edificare_finance`, el edificio académico y el periodo de diciembre de 2026 en borrador, sin cuotas. Exige `--confirmar-restauracion`, no borra datos y rechaza gastos ajenos, duplicados o gastos con historial de pagos. No restaura otros datos, usuarios ni periodos y no debe usarse en producción.

En PowerShell, habilitar `DJANGO_DEBUG=true` únicamente en una sesión de desarrollo y ejecutar `.venv\Scripts\python.exe backend/finance_service/manage.py restaurar_demo_academica --confirmar-restauracion`. La confirmación es obligatoria en cada ejecución. Revise el escenario antes de utilizarlo.
