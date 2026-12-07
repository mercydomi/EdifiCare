import { useEffect, useState } from 'react'
import { balances, listarPagos } from '../services/pagos'
import { recibos, soles } from '../services/cuotas'

export function ResumenFinanciero({admin}:{admin:boolean}){
  const [tarjetas,setTarjetas]=useState<[string,string][]>([]);const [error,setError]=useState(false)
  useEffect(()=>{let activo=true
    const tarea=admin?balances().then(p=>{const actual=p.find(x=>x.estado==='GENERADO')||p[0];return actual?[['Periodo',`${actual.mes}/${actual.anio}`],['Ingresos validados',soles(actual.balance.ingresos_validados)],['Cuentas pendientes',soles(actual.balance.cuentas_pendientes)]] as [string,string][]:[]}):Promise.all([recibos(),listarPagos('?page_size=1')]).then(([r,p])=>{const actual=r[0];const ultimo=p.results[0];return [['Cuota reciente',actual?soles(actual.monto):'Sin recibos'],['Saldo pendiente',actual?soles(actual.saldo_pendiente):'Sin recibos'],['Último pago',ultimo?`${soles(ultimo.monto)} · ${ultimo.estado}`:'Sin pagos'],['Estado del recibo',actual?actual.estado:'Sin recibos']] as [string,string][]})
    tarea.then(x=>{if(activo)setTarjetas(x)}).catch(()=>{if(activo)setError(true)})
    return()=>{activo=false}
  },[admin])
  if(error)return <p className="mt-4 text-sm text-red-700">No se pudo consultar la información financiera.</p>
  return <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{tarjetas.map(([n,v])=><div key={n} className="rounded-xl border bg-white p-5"><p className="text-sm text-slate-500">{n}</p><p className="mt-2 font-semibold text-[#102440]">{v}</p></div>)}</div>
}
