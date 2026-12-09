import { solicitar } from './sesion'
import type { Pagina } from './comunidad'
const base=import.meta.env.VITE_COMMUNITY_API_URL||'http://127.0.0.1:18003'
export interface Servicio {id:string;nombre:string;descripcion:string;tarifa:string;unidad:string;activo:boolean}
export interface Solicitud {id:string;servicio_nombre:string;usuario_id:number;departamento_id:string;fecha:string;detalle:string;tarifa_aplicada:string;unidad_aplicada:string;estado:string;motivo:string}
async function todos<T>(ruta:string):Promise<T[]> {
  const lista:T[]=[]; let pagina=1
  for (;;) {const r=await solicitar<Pagina<T>>(base,'GET',`${ruta}?page_size=100&page=${pagina}`);lista.push(...r.results);if(!r.next)return lista;pagina++}
}
export const catalogo=()=>todos<Servicio>('/api/servicios/')
export const solicitudes=()=>todos<Solicitud>('/api/solicitudes-servicios/')
export const guardarServicio=(data:object,id?:string)=>solicitar<Servicio>(base,id?'PATCH':'POST',id?`/api/servicios/${id}/`:'/api/servicios/',data)
export const contratar=(data:object)=>solicitar<Solicitud>(base,'POST','/api/solicitudes-servicios/',data)
export const resolver=(id:string,estado:string,motivo='')=>solicitar<Solicitud>(base,'PATCH',`/api/solicitudes-servicios/${id}/`,{estado,motivo})
