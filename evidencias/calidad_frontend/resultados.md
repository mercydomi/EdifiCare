# Evidencias de calidad del frontend

Fecha de registro: 7 de diciembre de 2026.

## Validaciones ejecutadas

| Comprobación | Resultado |
| --- | --- |
| Auth, pruebas Django/PostgreSQL | 18 aprobadas, 0 fallidas |
| Finance, pruebas Django/PostgreSQL | 47 aprobadas, 0 fallidas |
| Community, pruebas Django/PostgreSQL | 29 aprobadas, 0 fallidas |
| `manage.py check`, tres servicios | Sin problemas en los tres |
| `npm.cmd run build` | Aprobado; incluye `tsc -b` y compilación Vite |
| `npm.cmd run lint` | Aprobado sin advertencias en la ejecución final |
| `npx.cmd playwright test --workers=1` | 3 aprobadas, 0 fallidas; Chrome sin interfaz gráfica |
| PostgreSQL | Contenedor exclusivo de EdifiCare en estado `healthy` |

Las pruebas de Django utilizaron bases temporales PostgreSQL. La prueba de navegador se ejecutó antes de un ajuste posterior equivalente en la invalidación de solicitudes de dos páginas; tras ese ajuste se repitieron la compilación y lint.

## Navegación y adaptación

Playwright comprobó el inicio de sesión de administrador y residente, recarga de sesión, navegación de las rutas de ambos roles, rechazo del acceso administrativo al residente, cierre de sesión y error de credenciales incorrectas. Se comprobó el ancho del documento en 360, 390, 768, 1024, 1366 y 1920 píxeles para las rutas de ambos perfiles, sin desbordamiento horizontal del documento. Las tablas pueden tener desplazamiento interno.

También se comprobó el filtro de departamentos, apertura y cierre con Escape de formularios, previsualización de cuotas sin generarlas, calendario y selección de área, creación y edición de un área ficticia seguida de su desactivación, y creación, publicación y archivo de un comunicado ficticio. Estas pruebas dejaron en Community un área de prueba inactiva y un comunicado de prueba archivado. Los errores JavaScript de página se verificaron durante los recorridos.

Se generaron capturas de los paneles de ambos roles a 360 y 1366 píxeles en `frontend/test-results/`, directorio excluido de Git. Se inspeccionaron visualmente los paneles; la comprobación automática de desbordamiento no sustituye una revisión manual exhaustiva de cada formulario, contraste y dispositivo físico. No se realizó una operación financiera completa ni se creó una reserva durante este recorrido; quedan pendientes de revisión manual con datos separados.

## Escenario financiero preservado

La consulta directa a PostgreSQL confirmó un periodo de diciembre de 2026 en **BORRADOR**, con **3 gastos aprobados por S/ 3,000.00** y **0 cuotas**.

## Secretos y estado de Git

La revisión comparó valores sensibles de los archivos de entorno locales con 164 archivos versionados, preparados o presentes en evidencias: no se encontraron coincidencias. Los archivos `.env`, `.env.demo` y los resultados de Playwright están excluidos por Git. No había archivos preparados al realizar la comprobación. La inspección no garantiza detectar secretos desconocidos o valores transformados.

En una ejecución inicial fallida, un archivo de diagnóstico temporal de Playwright incluyó una contraseña de demostración; se eliminaron los archivos de diagnóstico afectados y los resultados temporales se excluyeron de Git. El valor pudo quedar en la salida de herramientas de esa sesión, por lo que se recomienda cambiar la contraseña de demostración afectada. Esta evidencia no contiene contraseñas ni tokens.

El commit local de la etapa anterior es `4e6e79a` (`feat: manage community areas and announcements`). Los cambios de calidad del frontend permanecen sin commit; no se realizó push.
