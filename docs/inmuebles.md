# Edificios y departamentos

Finance proporciona `GET/PATCH /api/edificio/`, `GET/POST /api/departamentos/`, `GET/PATCH /api/departamentos/{uuid}/` y `GET /api/departamentos/indicadores/`. Los listados aceptan `search`, `piso`, `activo`, `page` y `page_size`. El edificio se obtiene de la identidad verificada, no de los datos del cliente; el residente solo ve su departamento. El cambio de estado se efectúa por PATCH.

Los números de departamento son únicos por edificio ignorando mayúsculas. Las áreas y coeficientes son decimales positivos, con coeficiente máximo 100; el piso debe existir dentro del edificio. El total de coeficientes de los datos ficticios iniciales es 100 %, pero todavía no se impone un total global en las operaciones de edición: antes de generar cuotas deberá verificarse que la suma de coeficientes aplicables sea exactamente 100 %.

`crear_inmuebles_demo` crea datos ausentes sin sobreescribir registros existentes: dos edificios y los diez departamentos del principal. Los UUID preexistentes de residentes se conservan. El contrato interno y sus limitaciones están en `docs/autenticacion.md`.

Las interfaces de departamentos y usuarios consumen los endpoints reales. Los usuarios solo se crean con departamentos activos validados por Finance; los cambios de asignación y rol no están permitidos desde PATCH. Las cifras financieras y reservas siguen pendientes.
