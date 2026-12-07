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

La autorización futura debe comprobar membresía por edificio y acceso al departamento en cada solicitud, no confiar únicamente en el rol enviado por el cliente. JWT debe validarse por cada servicio con claves y caducidad apropiadas. CORS limita orígenes del navegador y no reemplaza la autorización.
