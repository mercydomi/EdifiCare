import { useEffect, useState } from 'react'
import { recibos, soles } from '../services/cuotas'
import type { Cuota } from '../services/cuotas'
import { Estado } from '../components/Interfaz'
import { fechaPeru } from '../utils/formato'

export function RecibosPage(){
  const [lista,setLista]=useState<Cuota[]>([]); const [error,setError]=useState(''); const [cargando,setCargando]=useState(true)
  useEffect(()=>{let activo=true;recibos().then(x=>{if(activo)setLista(x)}).catch(()=>{if(activo)setError('No se pudieron cargar tus recibos.')}).finally(()=>{if(activo)setCargando(false)});return()=>{activo=false}},[])
  return <section><p className="text-sm font-semibold text-emerald-700">MI COMUNIDAD</p><h1 className="mt-2 text-3xl font-bold text-[#102440]">Mis recibos</h1><p className="mt-2 text-slate-500">Consulta tus cuotas y el saldo pendiente.</p>{error&&<p role="alert" className="mt-4 text-red-700">{error}</p>}
    <div className="mt-6 grid gap-4">{lista.map(c=><article key={c.id} className="rounded-xl border bg-white p-5"><div className="flex flex-wrap justify-between gap-3"><div><p className="text-sm text-slate-500">Periodo {c.mes}/{c.anio} · Dpto. {c.numero_departamento}</p><h2 className="mt-1 font-semibold">Recibo {c.recibo}</h2></div><strong className="text-xl">{soles(c.monto)}</strong></div><p className="mt-4 text-sm text-slate-600">Pagado: {soles(c.pagado)} · Saldo pendiente: {soles(c.saldo_pendiente)} · <Estado valor={c.estado}/>{c.vencida?' · Vencida':''}</p><p className="mt-2 text-sm text-slate-600">Emitido: {fechaPeru(c.emitido)} · Vence: {fechaPeru(c.vencimiento)} · Coeficiente: {c.coeficiente_aplicado}%</p></article>)}{cargando?<p>Cargando…</p>:!lista.length&&<p className="rounded-xl border bg-white p-6 text-slate-500">Aún no tienes recibos.</p>}</div>
  </section>
}
