# Integración Kubernetes

La configuración principal se renderiza con `kubectl kustomize infrastructure/kubernetes`.
El overlay usa el namespace `edificare-integracion`, imágenes `edificare-integracion-*`
y un HPA de Finance. Requiere metrics-server para obtener métricas de CPU.

Los secretos de Kubernetes se cargan desde `.env.kubernetes`, `.env.kubernetes.demo`
y `keys-integracion/`, separados de Compose. El cargador sólo aplica al contexto
`edificare-integracion`. No se han validado aún las migraciones ni el despliegue
completo con este overlay; no aplicar los manifiestos heredados de `kubernetes/`
al perfil de integración.

Limitación conocida: una recarga completa concurrente con la rotación de refresh
puede perder la sesión. No se ha desactivado la rotación ni la blacklist.
