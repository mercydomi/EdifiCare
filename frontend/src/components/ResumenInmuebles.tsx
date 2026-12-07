import { useEffect, useState } from 'react'
import { edificio, departamentos, indicadores } from '../services/inmuebles'
import type { Departamento, Edificio } from '../services/inmuebles'

export function ResumenInmuebles({ admin }: { admin:boolean }) {
  const [ed,setEd]=useState<Edificio|null>(null)
  const [d,setD]=useState<Departamento|null>(null)
  const [total,setTotal]=useState<number|null>(null)
  const [error,setError]=useState(false)
  useEffect(()=>{let activo=true
    Promise.all([edificio(),admin?indicadores():departamentos()]).then(([e,r])=>{if(!activo)return;setEd(e);if('total' in r)setTotal(r.total);else setD(r.results[0]||null)}).catch(()=>{if(activo)setError(true)})
    return()=>{activo=false}
  },[admin])
  if(error)return <p className="mt-6 text-sm text-red-700">No se pudo cargar la información del edificio.</p>
  return <div className="mt-7 grid gap-4 sm:grid-cols-2"><div className="rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">Edificio</p><p className="mt-2 font-semibold text-[#102440]">{ed?.nombre || 'Cargando…'}</p></div><div className="rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">{admin?'Departamentos':'Mi departamento'}</p><p className="mt-2 font-semibold text-[#102440]">{admin?(total ?? 'Cargando…'):(d?.numero || 'No disponible')}</p></div></div>
}
