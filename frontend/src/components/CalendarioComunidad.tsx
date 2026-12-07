import { useEffect, useState } from 'react'
import { calendario, disponibilidad, fechaHora } from '../services/comunidad'
import type { Area, Disponibilidad, Intervalo } from '../services/comunidad'

const diaLima=(valor:string)=>new Intl.DateTimeFormat('en-CA',{timeZone:'America/Lima',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(valor))
const hora=(minutos:number)=>`${String(Math.floor(minutos/60)).padStart(2,'0')}:${String(minutos%60).padStart(2,'0')}`

export function CalendarioComunidad({lista,areaId,onElegir}:{lista:Area[];areaId:string;onElegir?:(inicio:string,fin:string)=>void}){
  const [mes,setMes]=useState(()=>{const d=new Date();return {anio:d.getFullYear(),mes:d.getMonth()+1}})
  const [fecha,setFecha]=useState('');const [intervalos,setIntervalos]=useState<Intervalo[]>([]);const [dia,setDia]=useState<Disponibilidad|null>(null);const [error,setError]=useState('');const [cargando,setCargando]=useState(false)
  const [ahora,setAhora]=useState(()=>Date.now())
  useEffect(()=>{let activo=true;calendario(mes.anio,mes.mes,areaId||undefined).then(x=>{if(activo){setIntervalos(x);setError('')}}).catch(()=>{if(activo)setError('No se pudo cargar el calendario.')});return()=>{activo=false}},[mes,areaId])
  useEffect(()=>{if(!fecha||!areaId)return;let activo=true;disponibilidad(areaId,fecha).then(x=>{if(activo){setDia(x);setAhora(Date.now());setCargando(false)}}).catch(()=>{if(activo){setError('No se pudo consultar la disponibilidad.');setCargando(false)}});return()=>{activo=false}},[fecha,areaId])
  function mover(delta:number){const d=new Date(mes.anio,mes.mes-1+delta,1);setMes({anio:d.getFullYear(),mes:d.getMonth()+1});setFecha('');setDia(null)}
  function seleccionar(diaNumero:number){const nueva=`${mes.anio}-${String(mes.mes).padStart(2,'0')}-${String(diaNumero).padStart(2,'0')}`;if(nueva===fecha)return;setDia(null);setCargando(true);setFecha(nueva)}
  const primero=(new Date(mes.anio,mes.mes-1,1).getDay()+6)%7;const dias=new Date(mes.anio,mes.mes,0).getDate()
  const area=lista.find(x=>x.id===areaId);const slots:{inicio:string;fin:string;estado:string}[]=[]
  if(area&&fecha&&dia&&dia.fecha===fecha&&dia.area.id===areaId){const [ah,am]=area.apertura.split(':').map(Number);const [ch,cm]=area.cierre.split(':').map(Number);const duracion=Math.min(60,area.duracion_maxima_minutos)
    for(let m=ah*60+am;m+duracion<=ch*60+cm;m+=Math.max(30,duracion)){const inicio=`${fecha}T${hora(m)}:00-05:00`;const fin=`${fecha}T${hora(m+duracion)}:00-05:00`;const desde=new Date(inicio).getTime();const hasta=new Date(fin).getTime()
      const ocupado=dia.reservados.some(r=>new Date(r.inicio).getTime()<hasta&&new Date(r.fin).getTime()>desde)
      slots.push({inicio,fin,estado:!area.activo||desde<=ahora?'No habilitado':ocupado?'Reservado':'Disponible'})
    }
  }
  return <div className="rounded-xl border bg-white p-5"><div className="flex items-center justify-between gap-4"><button aria-label="Mes anterior" onClick={()=>mover(-1)} className="rounded border px-3 py-1">‹</button><h2 className="font-semibold capitalize">{new Intl.DateTimeFormat('es-PE',{month:'long',year:'numeric'}).format(new Date(mes.anio,mes.mes-1,1))}</h2><button aria-label="Mes siguiente" onClick={()=>mover(1)} className="rounded border px-3 py-1">›</button></div>
    {error&&<p role="alert" className="mt-3 text-sm text-red-700">{error}</p>}<div className="mt-4 grid grid-cols-7 gap-1 text-center text-sm text-slate-600">{['L','M','X','J','V','S','D'].map((x,i)=><span key={i}>{x}</span>)}{Array.from({length:primero},(_,i)=><span key={'v'+i}/>)}{Array.from({length:dias},(_,i)=>{const f=`${mes.anio}-${String(mes.mes).padStart(2,'0')}-${String(i+1).padStart(2,'0')}`;const count=intervalos.filter(x=>diaLima(x.inicio)===f).length;return <button key={f} aria-label={`${f}, ${count} reservas confirmadas`} aria-pressed={fecha===f} onClick={()=>seleccionar(i+1)} className={`min-h-11 rounded-lg border p-1 ${fecha===f?'border-emerald-600 bg-emerald-50':'border-transparent hover:bg-slate-100'}`}><span className="block text-slate-800">{i+1}</span>{count>0&&<span aria-hidden="true" className="mx-auto mt-1 block h-1.5 w-1.5 rounded-full bg-emerald-600"/>}</button>})}</div>
    <p className="mt-4 text-sm leading-6 text-slate-600">El punto verde indica reservas confirmadas. Selecciona un día para consultar horarios.</p>
    {fecha&&<div className="mt-5 border-t pt-4"><h3 className="font-semibold">Horarios del {fecha}</h3>{!areaId?<p className="mt-2 text-sm text-slate-500">Selecciona un área para consultar horarios.</p>:cargando?<p className="mt-2 text-sm">Consultando disponibilidad…</p>:<div className="mt-3 flex flex-wrap gap-2">{slots.map(s=><button key={s.inicio} disabled={s.estado!=='Disponible'||!onElegir} onClick={()=>onElegir?.(s.inicio,s.fin)} className={`rounded-lg border min-h-11 px-3 py-2 text-sm ${s.estado==='Disponible'?'border-emerald-200 bg-emerald-50 text-emerald-800':'bg-slate-100 text-slate-500'}`}>{s.inicio.slice(11,16)}–{s.fin.slice(11,16)} · {s.estado}</button>)}</div>}
      {dia&&dia.reservados.length>0&&<p className="mt-3 text-xs text-slate-500">Reservas confirmadas: {dia.reservados.map(x=>`${fechaHora(x.inicio)} – ${fechaHora(x.fin)}`).join('; ')}</p>}
    </div>}
  </div>
}
