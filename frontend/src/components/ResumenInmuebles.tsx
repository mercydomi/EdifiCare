import { useEffect, useState } from 'react'
import { edificio, departamentos, indicadores } from '../services/inmuebles'
import type { Departamento, Edificio } from '../services/inmuebles'
import { Aviso, Indicador } from './Interfaz'

export function ResumenInmuebles({ admin }: { admin:boolean }) {
  const [ed,setEd]=useState<Edificio|null>(null)
  const [d,setD]=useState<Departamento|null>(null)
  const [total,setTotal]=useState<number|null>(null)
  const [error,setError]=useState(false)
  const [cargando,setCargando]=useState(true)
  useEffect(()=>{let activo=true
    Promise.all([edificio(),admin?indicadores():departamentos()]).then(([e,r])=>{if(!activo)return;setEd(e);if('total' in r)setTotal(r.total);else setD(r.results[0]||null)}).catch(()=>{if(activo)setError(true)}).finally(()=>{if(activo)setCargando(false)})
    return()=>{activo=false}
  },[admin])
  if(error)return <div className="mt-6"><Aviso>No se pudo cargar la información del edificio. Comprueba la conexión.</Aviso></div>
  return <div className="mt-7 grid gap-4 sm:grid-cols-2"><Indicador titulo="Edificio" valor={cargando?'Cargando…':ed?.nombre||'No disponible'}/><Indicador titulo={admin?'Departamentos':'Mi departamento'} valor={cargando?'Cargando…':admin?(total??'No disponible'):(d?.numero||'No disponible')}/></div>
}
