import { solicitar } from './sesion'
const base=import.meta.env.VITE_COMMUNITY_API_URL||'http://127.0.0.1:18003'
export interface Pagina<T>{count:number;next:string|null;previous:string|null;results:T[]}
export interface Area{id:string;nombre:string;tipo:string;descripcion:string;capacidad:number;apertura:string;cierre:string;duracion_maxima_minutos:number;reglamento:string;activo:boolean;tarifa:string}
export interface Reserva{id:string;area:string;area_nombre:string;inicio:string;fin:string;motivo:string;asistentes:number;estado:string;motivo_resolucion:string;tarifa_aplicada:string|null}
export interface EventoReserva{accion:string;actor_id:number;rol:string;motivo:string;creado:string}
export interface Intervalo{area_id:string;inicio:string;fin:string}
export interface Comunicado{id:string;titulo:string;contenido:string;categoria:string;prioridad:string;estado:string;publicado:string|null;vigente_hasta:string|null;creado:string}
export interface Disponibilidad{area:Area;fecha:string;reservados:Intervalo[]}
export async function areas(): Promise<Pagina<Area>> {
  let pagina=1
  const lista:Area[]=[]
  let total=0
  for (;;) {
    const respuesta=await solicitar<Pagina<Area>>(base,'GET',`/api/areas/?page_size=100&page=${pagina}`)
    total=respuesta.count
    lista.push(...respuesta.results)
    if (!respuesta.next) return {count:total,next:null,previous:null,results:lista}
    pagina+=1
  }
}
export const areasActivas=()=>solicitar<Pagina<Area>>(base,'GET','/api/areas/?page_size=1&activo=true')
export const guardarArea=(data:object,id?:string)=>solicitar<Area>(base,id?'PATCH':'POST',id?`/api/areas/${id}/`:'/api/areas/',data)
export const disponibilidad=(id:string,fecha:string)=>solicitar<Disponibilidad>(base,'GET',`/api/areas/${id}/disponibilidad/?fecha=${fecha}`)
export const calendario=(anio:number,mes:number,area?:string)=>solicitar<Intervalo[]>(base,'GET',`/api/calendario/?anio=${anio}&mes=${mes}${area?'&area='+area:''}`)
export const reservas=(query='')=>solicitar<Pagina<Reserva>>(base,'GET','/api/reservas/?page_size=100'+query)
export const crearReserva=(data:object)=>solicitar<Reserva>(base,'POST','/api/reservas/',data)
export const resolverReserva=(id:string,accion:'confirmar'|'rechazar'|'cancelar'|'finalizar',motivo='')=>solicitar<Reserva>(base,'POST',`/api/reservas/${id}/${accion}/`,{motivo})
export const historialReserva=(id:string)=>solicitar<EventoReserva[]>(base,'GET',`/api/reservas/${id}/historial/`)
export const comunicados=(query='')=>solicitar<Pagina<Comunicado>>(base,'GET','/api/comunicados/?page_size=100'+query)
export const guardarComunicado=(data:object,id?:string)=>solicitar<Comunicado>(base,id?'PATCH':'POST',id?`/api/comunicados/${id}/`:'/api/comunicados/',data)
export const resolverComunicado=(id:string,accion:'publicar'|'archivar')=>solicitar<Comunicado>(base,'POST',`/api/comunicados/${id}/${accion}/`,{})
export const fechaHora=(v:string)=>new Intl.DateTimeFormat('es-PE',{dateStyle:'medium',timeStyle:'short',timeZone:'America/Lima'}).format(new Date(v))
