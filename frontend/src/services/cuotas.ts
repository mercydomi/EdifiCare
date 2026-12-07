import { solicitar } from './sesion'
const finance = import.meta.env.VITE_FINANCE_API_URL || 'http://127.0.0.1:18002'
export interface Periodo { id:string; anio:number; mes:number; vencimiento:string; estado:string }
export interface Gasto { id:string; categoria:string; descripcion:string; monto:string; fecha_gasto:string; referencia:string; aprobado:boolean; pagado:boolean }
export interface Cuota { id:string; recibo:string; numero_departamento:string; anio:number; mes:number; coeficiente_aplicado:string; monto:string; pagado:string; saldo_pendiente:string; vencida:boolean; emitido:string; vencimiento:string; estado:string }
export interface Reparto { gastos_aprobados:string; total_distribuido:string; coeficiente_total:string; departamentos:{departamento_id:string;numero:string;coeficiente:string;monto:string}[] }
export interface Resumen { registrados:string; aprobados:string; pagados:string }
export const periodos=()=>solicitar<Periodo[]>(finance,'GET','/api/periodos/')
export const crearPeriodo=(data:object)=>solicitar<Periodo>(finance,'POST','/api/periodos/',data)
export const gastos=(id:string)=>solicitar<Gasto[]>(finance,'GET',`/api/periodos/${id}/gastos/`)
export const resumen=(id:string)=>solicitar<Resumen>(finance,'GET',`/api/periodos/${id}/resumen/`)
export const guardarGasto=(id:string,data:object,gastoId?:string)=>solicitar<Gasto>(finance,gastoId?'PATCH':'POST',`/api/periodos/${id}/gastos/${gastoId ? gastoId+'/' : ''}`,data)
export const eliminarGasto=(id:string,gastoId:string)=>solicitar<void>(finance,'DELETE',`/api/periodos/${id}/gastos/${gastoId}/`)
export const previsualizar=(id:string)=>solicitar<Reparto>(finance,'GET',`/api/periodos/${id}/previsualizar/`)
export const generar=(id:string)=>solicitar<Reparto>(finance,'POST',`/api/periodos/${id}/generar/`,{})
export const cuotas=(id:string)=>solicitar<Cuota[]>(finance,'GET',`/api/periodos/${id}/cuotas/`)
export const recibos=()=>solicitar<Cuota[]>(finance,'GET','/api/recibos/')
export const soles=(monto:string|number)=>new Intl.NumberFormat('es-PE',{style:'currency',currency:'PEN'}).format(Number(monto))
