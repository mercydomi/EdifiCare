import { useEffect,useState } from 'react'
import type { FormEvent } from 'react'
import { useSesion } from '../context/SesionContext'
import { catalogo,solicitudes,guardarServicio,contratar,resolver } from '../services/servicios'
import type { Servicio,Solicitud } from '../services/servicios'
import { confirmarAccion,mostrarError,alertaExito,pedirTexto } from '../utils/alertas'
import { Ventana } from '../components/Ventana'
const vacio={nombre:'',descripcion:'',tarifa:'',unidad:'SERVICIO',activo:true}
const btn='rounded-lg bg-[#005C44] px-4 py-2 text-white disabled:opacity-50'
const campo='block w-full rounded border p-2'
const soles=(v:string)=>new Intl.NumberFormat('es-PE',{style:'currency',currency:'PEN'}).format(Number(v))
// FABRE_IMAGENES_SERVICIOS
const imagenesServicio: Record<string,string> = {"paseo": "/images/servicios/mascotas.jpg", "limpieza": "/images/servicios/limpieza.jpg", "paquete": "/images/servicios/limpieza.jpg", "estacionamiento": "/images/servicios/estacionamiento.jpg"}
function fotoServicio(nombre:string) {
  const n=nombre.toLowerCase();
  const clave=n.includes("paseo")||n.includes("mascota")?"paseo":n.includes("paquete")?"paquete":n.includes("limpieza")?"limpieza":n.includes("estacionamiento")?"estacionamiento":"";
  return imagenesServicio[clave];
}
// FIN_FABRE_IMAGENES_SERVICIOS
export function ServiciosPage(){
 const {usuario}=useSesion();const admin=usuario?.rol==='ADMIN_EDIFICIO'
 const [lista,setLista]=useState<Servicio[]>([]),[hist,setHist]=useState<Solicitud[]>([]),[form,setForm]=useState<(typeof vacio & {id?:string})|null>(null),[seleccion,setSeleccion]=useState<Servicio|null>(null),[fecha,setFecha]=useState(''),[detalle,setDetalle]=useState(''),[ocupado,setOcupado]=useState(false),[error,setError]=useState('')
 async function cargar(){try{const [a,b]=await Promise.all([catalogo(),solicitudes()]);setLista(a);setHist(b);setError('')}catch{setError('No se pudo cargar el catálogo o las solicitudes.')}}
 useEffect(()=>{const timer=window.setTimeout(()=>void cargar(),0);return ()=>window.clearTimeout(timer)},[])
 async function ejecutar(fn:()=>Promise<unknown>,mensaje:string){if(ocupado)return;setOcupado(true);try{await fn();void alertaExito(mensaje);await cargar()}catch(e){void mostrarError(e)}finally{setOcupado(false)}}
 async function guardar(e:FormEvent){e.preventDefault();if(!form)return;const {id,...data}=form;await ejecutar(async()=>{await guardarServicio(data,id);setForm(null)},'Servicio guardado')}
 async function pedir(e:FormEvent){e.preventDefault();if(!seleccion)return;if(!await confirmarAccion('¿Solicitar este servicio?',`${seleccion.nombre}: ${soles(seleccion.tarifa)}. No se realizará un cobro automático.`))return;await ejecutar(async()=>{await contratar({servicio:seleccion.id,fecha,detalle});setSeleccion(null)},'Solicitud registrada')}
 async function accion(s:Solicitud,estado:string){let motivo='';if(estado==='RECHAZADA'){const m=await pedirTexto('Motivo de rechazo');if(!m)return;motivo=m}else if(!await confirmarAccion('¿Confirmar operación?',estado))return;await ejecutar(()=>resolver(s.id,estado,motivo),'Solicitud actualizada')}
 return <section><div className="flex flex-wrap items-center justify-between gap-4"><div><p className="text-sm font-semibold text-emerald-700">COMUNIDAD</p><h1 className="text-3xl font-bold text-[#005C44]">Servicios adicionales</h1><p className="mt-2 text-slate-500">Catálogo y solicitudes de atención residencial.</p></div>{admin&&<button className={btn} onClick={()=>setForm(vacio)}>Nuevo servicio</button>}</div>
 {error&&<p role="alert" className="mt-4 text-red-700">{error}</p>}
 <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-3">{lista.map(s=><article key={s.id} className="rounded-2xl border bg-white p-6">{fotoServicio(s.nombre)&&<div className="relative mb-4 overflow-hidden rounded-xl"><img src={fotoServicio(s.nombre)} alt={s.nombre+" (imagen referencial)"} className="h-48 w-full object-cover" onError={e=>{e.currentTarget.parentElement!.style.display="none"}}/><span className="absolute bottom-2 right-2 rounded bg-white/90 px-2 py-1 text-xs">Imagen referencial</span></div>}<h2 className="text-lg font-bold text-[#005C44]">{s.nombre}</h2><p className="mt-2 text-slate-600">{s.descripcion}</p><p className="mt-4 text-2xl font-bold">{soles(s.tarifa)} <span className="text-sm font-normal">/ {s.unidad==='MES'?'mes':'servicio'}</span></p><p className="mt-2 text-sm">{s.activo?'Disponible':'Inactivo'}</p><div className="mt-4 flex gap-3">{admin?<><button className={btn} onClick={()=>setForm(s)}>Editar</button><button disabled={ocupado} onClick={async()=>{if(await confirmarAccion(s.activo?'¿Desactivar servicio?':'¿Activar servicio?'))await ejecutar(()=>guardarServicio({activo:!s.activo},s.id),'Estado actualizado')}}>{s.activo?'Desactivar':'Activar'}</button></>:<button className={btn} onClick={()=>{setSeleccion(s);setFecha('');setDetalle('')}}>Solicitar servicio</button>}</div></article>)}</div>
 {!lista.length&&<p className="mt-4 text-slate-500">No hay servicios disponibles.</p>}
 <h2 className="mt-8 text-xl font-bold text-[#005C44]">{admin?'Solicitudes del edificio':'Mis solicitudes'}</h2><div className="mt-4 space-y-3">{hist.map(s=><article key={s.id} className="rounded-xl border bg-white p-5"><div className="flex justify-between"><strong>{s.servicio_nombre}</strong><span>{s.estado}</span></div><p className="mt-2 text-sm">{s.fecha} · {soles(s.tarifa_aplicada)} / {s.unidad_aplicada==='MES'?'mes':'servicio'}</p>{admin&&<p className="text-xs text-slate-500">Usuario #{s.usuario_id} · Unidad {s.departamento_id}</p>}<p>{s.detalle}</p>{s.motivo&&<p>Motivo: {s.motivo}</p>}<div className="mt-3 flex flex-wrap gap-4 text-emerald-700">{admin&&s.estado==='PENDIENTE'&&<><button disabled={ocupado} onClick={()=>void accion(s,'APROBADA')}>Aprobar</button><button disabled={ocupado} onClick={()=>void accion(s,'RECHAZADA')}>Rechazar</button></>}{admin&&s.estado==='APROBADA'&&<button disabled={ocupado} onClick={()=>void accion(s,'FINALIZADA')}>Finalizar</button>}{(s.estado==='PENDIENTE'||(admin&&s.estado==='APROBADA'))&&<button disabled={ocupado} onClick={()=>void accion(s,'CANCELADA')}>Cancelar</button>}</div></article>)}</div>{!hist.length&&<p className="mt-4 text-slate-500">No hay solicitudes registradas.</p>}
 {form&&<Ventana titulo="Servicio adicional" cerrar={()=>setForm(null)}><form className="w-full max-w-md space-y-4 rounded-xl bg-white p-6" onSubmit={guardar}><h2 className="text-xl font-bold">{form.id?'Editar':'Nuevo'} servicio</h2><label>Nombre<input className={campo} required maxLength={150} value={form.nombre} onChange={e=>setForm({...form,nombre:e.target.value})}/></label><label>Descripción<textarea className={campo} value={form.descripcion} onChange={e=>setForm({...form,descripcion:e.target.value})}/></label><label>Tarifa (S/)<input className={campo} required type="number" min="0.01" step="0.01" value={form.tarifa} onChange={e=>setForm({...form,tarifa:e.target.value})}/></label><label>Unidad<select className={campo} value={form.unidad} onChange={e=>setForm({...form,unidad:e.target.value})}><option value="SERVICIO">Por servicio</option><option value="MES">Por mes</option></select></label><button disabled={ocupado} className={btn}>Guardar</button></form></Ventana>}
 {seleccion&&<Ventana titulo="Solicitar servicio" ocupado={ocupado} cerrar={()=>setSeleccion(null)}><form className="w-full max-w-md space-y-4 rounded-xl bg-white p-6" onSubmit={pedir}><h2 className="text-xl font-bold">{seleccion.nombre}</h2><p>{soles(seleccion.tarifa)} · No implica pago automático.</p><label>Fecha solicitada<input className={campo} type="date" required value={fecha} onChange={e=>setFecha(e.target.value)}/></label><label>Detalle<textarea className={campo} maxLength={500} value={detalle} onChange={e=>setDetalle(e.target.value)}/></label>
<div className="flex justify-end gap-3 pt-3">
  <button type="button"
    disabled={ocupado}
    onClick={()=>setSeleccion(null)}
    className="rounded-lg border px-4 py-2 hover:bg-slate-100">
    Cancelar
  </button>
  <button type="submit"
    disabled={ocupado}
    className={btn}>
    Enviar solicitud
  </button>
</div>
</form></Ventana>}
 </section>
}
