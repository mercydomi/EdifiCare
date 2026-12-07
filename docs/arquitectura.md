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

Finance y Community verifican JWT RS256 con la clave pública de Auth y consultan el perfil vigente en Auth por cada solicitud protegida. Si Auth no está disponible, rechazan la solicitud; no replican usuarios. Los permisos comunes comprueban rol y ámbito, pero los futuros modelos y consultas de negocio todavía deben integrar filtrado y autorización. La creación pública de residentes está suspendida hasta que Finance pueda verificar departamentos. CORS limita orígenes del navegador y no reemplaza la autorización.
