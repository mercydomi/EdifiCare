# Evidencias de gastos y cuotas

- Fecha de ejecución: 7 de diciembre de 2026. PostgreSQL, sin SQLite.
- Consolidación previa: Auth 18 pruebas, Finance 24 y Community 15; todas aprobadas. Commit local `aa8958d`.
- Migración `cuotas.0001_initial`: aplicada. `crear_gastos_demo` se ejecutó dos veces.
- Periodo principal 12/2026: BORRADOR. Gastos aprobados S/ 480.00, S/ 720.00 y S/ 1,800.00; total S/ 3,000.00. Previsualización HTTP: diez departamentos, S/ 300.00 cada uno, total S/ 3,000.00; cero cuotas persistidas en el periodo principal al comprobar.
- Prueba HTTP separada 01/2040: gasto S/ 0.01; previsualización S/ 0.01; generación HTTP 201 con diez cuotas y total S/ 0.01; segundo intento HTTP 400. Este periodo técnico permanece en la base, separado del periodo principal.
- El primer intento de registro HTTP del gasto técnico falló por codificación de PowerShell; se corrigió la carga y se repitió con éxito.
- Finance: 37 pruebas aprobadas, incluidas 13 de cuotas, con dos peticiones concurrentes y una sola generación; las pruebas se ejecutaron en una base PostgreSQL temporal.
- Regresión final adicional: Auth 18 y Community 15 pruebas aprobadas; ninguna fallida.
- Build, TypeScript y lint del frontend: correctos. Las rutas solicitadas respondieron HTTP 200 desde Vite; esto no verifica interacción ni presentación.
- La previsualización principal se probó sin generar las cuotas para conservar la demostración.
- La revisión visual queda pendiente: el navegador integrado no estaba disponible en el entorno. No se registraron contraseñas ni tokens.
