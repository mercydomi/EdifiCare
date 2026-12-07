import { solicitar } from './sesion'
const finance = import.meta.env.VITE_FINANCE_API_URL || 'http://127.0.0.1:18002'
export interface Pago { id:string; cuota:string; departamento:string; monto:string; fecha_pago:string; medio:string; codigo_operacion:string; entidad:string; comprobante:string; estado:string; motivo_rechazo:string; registrado_por:number; validado_por:number|null; validado_en:string|null; creado:string }
export interface Pagina<T> { count:number; next:string|null; previous:string|null; results:T[] }
export interface Balance { gastos_registrados:string; gastos_aprobados:string; cuotas_emitidas:string; ingresos_validados:string; pagos_pendientes:string; cuentas_pendientes:string; egresos_pagados:string; saldo_caja_periodo:string; porcentaje_recaudacion:string; departamentos_pagados:number; departamentos_parciales:number; departamentos_pendientes:number; categorias:{categoria:string;total:string}[] }
export interface ResumenPeriodo { id:string; anio:number; mes:number; estado:string; balance:Balance }
export interface Recaudacion { cuota:string; departamento:string; monto:string; pagado:string; saldo:string; estado:string }
export const listarPagos=(query='')=>solicitar<Pagina<Pago>>(finance,'GET','/api/pagos/'+query)
export const registrarPago=(datos:object)=>solicitar<Pago>(finance,'POST','/api/pagos/',datos)
export const decidirPago=(id:string,accion:'validar'|'rechazar',motivo='')=>solicitar<Pago>(finance,'POST',`/api/pagos/${id}/${accion}/`,{motivo})
export const balances=()=>solicitar<ResumenPeriodo[]>(finance,'GET','/api/balance/')
export const recaudacion=(id:string)=>solicitar<Recaudacion[]>(finance,'GET',`/api/periodos/${id}/recaudacion/`)
export const pagarGasto=(periodo:string,gasto:string,pagado:boolean)=>solicitar<{pagado:boolean}>(finance,'POST',`/api/periodos/${periodo}/gastos/${gasto}/pago/`,{pagado})
