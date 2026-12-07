# Arquitectura

```mermaid
flowchart LR
  UI[React y TypeScript] --> A[Auth :18001]
  UI --> F[Finance :18002]
  UI --> C[Community :18003]
  A --> DA[(edificare_auth)]
  F --> DF[(edificare_finance)]
  C --> DC[(edificare_community)]
```

Cada servicio es un proyecto Django REST independiente. Auth gestionará usuarios, JWT y roles; Finance será dueño de edificios, departamentos, gastos, cuotas, pagos y balances; Community gestionará áreas, reservas y comunicados. Las referencias entre servicios serán identificadores, sin claves foráneas entre bases.

El PostgreSQL de desarrollo contiene tres bases y usuarios separados; se publica solo en localhost:55432. Compose usa red, contenedor y volumen propios. La pantalla inicial consulta directamente `/health/`; cada servicio comprueba su base con SQL. Nginx y Kubernetes son planes posteriores.

Finance y Community verifican JWT RS256 con la clave pública de Auth y consultan el perfil vigente en Auth por cada solicitud protegida. Si Auth no está disponible, rechazan la solicitud; no replican usuarios. Finance filtra edificios y departamentos por el ámbito autenticado. Para crear un residente, Auth consulta el contrato interno de Finance mediante secreto de servicio; si Finance falla, la creación falla cerrada. CORS limita orígenes del navegador y no reemplaza la autorización.

Finance incorpora periodos, gastos, cuotas y pagos. Para generación y escrituras concurrentes del catálogo financiero se bloquea primero el edificio y después el periodo; la generación bloquea además los departamentos. La validación de pagos bloquea edificio, cuota y pago en ese orden. Los cálculos monetarios y cambios de estado se confirman en transacciones PostgreSQL. El cierre definitivo sigue pendiente. Los periodos técnicos identificados se conservan con `tecnico=true` y se excluyen de consultas ordinarias, recibos y balances.

Community almacena áreas, reservas y comunicados usando UUID externos del edificio y departamento y el identificador externo del usuario, sin claves foráneas entre bases. La comprobación de identidad consulta Auth. La confirmación bloquea el área y la reserva en ese orden, comprueba horarios y usa una restricción de exclusión GiST como garantía adicional contra solapamientos confirmados.
