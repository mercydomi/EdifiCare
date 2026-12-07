# Evidencia del despliegue Docker local

Fecha: 7 de diciembre de 2026. El despliegue usa HTTP únicamente en el host local.

## Construcción y arranque

`docker compose config --quiet`, la construcción de las cuatro imágenes y `docker compose up -d --no-build` finalizaron correctamente. Las tareas `auth-migrate`, `finance-migrate` y `community-migrate` terminaron con código 0 y registraron que no había migraciones pendientes. La ejecución de migraciones usa un bloqueo de sesión PostgreSQL.

| Imagen | Tamaño observado |
| --- | ---: |
| edificare-auth:local | 318 MB |
| edificare-finance:local | 318 MB |
| edificare-community:local | 318 MB |
| edificare-frontend:local | 74.2 MB |

La primera configuración del gateway, conectado únicamente a la red interna, no publicó el puerto en este Docker Desktop. Se añadió una red propia para Nginx y el puerto `127.0.0.1:8088` quedó accesible. No se alteraron recursos de otros proyectos.

## Estado y seguridad

PostgreSQL, Auth, Finance, Community y frontend alcanzaron `healthy`. Los servicios Django y Nginx ejecutan con usuarios no root. Se comprobó que Auth lee la clave privada y la pública, mientras Finance y Community reciben solo la pública. Las claves y los archivos `.env` no se incluyen en los contextos de construcción. El gateway devuelve HTTP 404 para `/finance/api/interno/`.

Muestra puntual de memoria: PostgreSQL 26.44 MiB, Auth 114.6 MiB, Finance 113.2 MiB, Community 113.1 MiB y Nginx 10.04 MiB; CPU entre 0 y 0.03 %. Son mediciones instantáneas, no una prueba de carga. Los logs recientes mostraron solicitudes exitosas y las tres tareas de migración terminaron sin errores.

## Pruebas

| Comprobación | Resultado |
| --- | --- |
| Raíz y ruta SPA `/admin/balance` en Nginx | HTTP 200 |
| Salud de Auth, Finance y Community por Nginx | HTTP 200 cada uno |
| Playwright, `integracion-final.spec.ts` contra Nginx | 3 aprobadas, 0 fallidas |
| Playwright, `calidad.spec.ts` contra Nginx | 3 aprobadas, 0 fallidas |
| Sesión entre pestañas tras reconstruir Nginx y reiniciar PostgreSQL | 1 aprobada, 0 fallidas |

El flujo financiero en Chrome registró S/ 3,000.00 en gastos en un periodo ficticio de noviembre, generó diez cuotas de S/ 300.00, registró y validó un pago y comprobó el recibo y el balance. El periodo de prueba pertenecía al mismo edificio y luego se marcó técnico para excluirlo de listados ordinarios; sus datos se conservaron. En reservas, el residente solicitó, el administrador confirmó y el calendario mostró el horario como ocupado; después se canceló la reserva ficticia conservando su historial. Las pruebas también cubrieron navegación y sesión por roles y seis anchos.

## Persistencia

Se reinició exclusivamente el contenedor PostgreSQL de EdifiCare. Antes y después se observaron: cuatro usuarios, diez áreas, ocho reservas y el periodo principal en `BORRADOR` con tres gastos por S/ 3,000.00 y cero cuotas. Se reiniciaron también los cuatro contenedores de aplicación; las rutas de salud y la raíz de Nginx respondieron nuevamente HTTP 200 y el periodo conservó su estado. Después de estas mediciones se canceló la reserva ficticia de la prueba sin eliminarla.

## Límites

El volumen existente y el puerto PostgreSQL `127.0.0.1:55432` permanecen para compatibilidad con el entorno local anterior. Los servicios Django no publican puertos en el host. La red de PostgreSQL existente se conserva; la red de aplicación es interna y Nginx tiene además una red propia de acceso local. El límite de intentos de login basado en memoria no está coordinado entre procesos Gunicorn. Para producción siguen pendientes HTTPS, cookies seguras, un gestor de secretos, protección del tráfico interno, límites compartidos y configuración de seguridad apropiada; no se ha probado Kubernetes ni un despliegue de producción.
