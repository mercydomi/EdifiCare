import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { areasActivas, comunicados, fechaHora, reservas } from '../services/comunidad'
import type { Comunicado, Reserva } from '../services/comunidad'
import { Aviso } from './Interfaz'

export function ResumenComunidad({admin}:{admin:boolean}){
  const [activos,setActivos]=useState<number|null>(null);const [pendientes,setPendientes]=useState<number|null>(null);const [proxima,setProxima]=useState<Reserva|null>(null);const [avisos,setAvisos]=useState<Comunicado[]>([]);const [error,setError]=useState(false);const [cargando,setCargando]=useState(true)
  useEffect(()=>{let activo=true;Promise.all([areasActivas(),reservas(admin?'&estado=PENDIENTE':'&proximas=true'),comunicados('&estado=PUBLICADO')]).then(([a,r,c])=>{if(!activo)return;setActivos(a.count);if(admin)setPendientes(r.count);else setProxima(r.results[0]||null);setAvisos(c.results.slice(0,3))}).catch(()=>{if(activo)setError(true)}).finally(()=>{if(activo)setCargando(false)});return()=>{activo=false}},[admin])
  if(error)return <div className="mt-6"><Aviso>No se pudo consultar la información de comunidad. Comprueba la conexión.</Aviso></div>
  if(cargando)return <p role="status" className="mt-6 text-sm text-slate-600">Cargando información de comunidad…</p>
  const base=admin?'/admin':'/residente'
  return <section className="mt-8"><h2 className="text-lg font-bold text-[#102440]">Comunidad</h2><div className="mt-4 grid gap-3 sm:grid-cols-2"><Link to={admin?'/admin/areas':'/residente/reservas'} className="rounded-xl border bg-white p-5"><p className="text-sm text-slate-500">{admin?'Áreas activas':'Próxima reserva'}</p><p className="mt-2 font-semibold">{admin?(activos??'Cargando…'):proxima?`${proxima.area_nombre} · ${fechaHora(proxima.inicio)}`:'Sin reservas próximas'}</p>{admin&&<p className="mt-2 text-sm text-slate-500">Solicitudes pendientes: {pendientes??'…'}</p>}</Link><Link to={base+'/comunicados'} className="rounded-xl border bg-white p-5"><p className="text-sm text-slate-500">Comunicados recientes</p>{avisos.length?avisos.map(a=><p key={a.id} className="mt-2 text-sm font-semibold">{a.titulo}</p>):<p className="mt-2 text-sm text-slate-500">Sin comunicados recientes.</p>}</Link></div></section>
}
