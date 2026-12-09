import { useEffect, useState } from 'react'
import { balances, listarPagos } from '../services/pagos'
import { recibos, soles } from '../services/cuotas'
import { Aviso, Indicador, Vacio } from './Interfaz'

type Tarjeta = { titulo:string; valor:string; detalle?:string }

export function ResumenFinanciero({admin}:{admin:boolean}){
  const [tarjetas,setTarjetas]=useState<Tarjeta[]>([])
  const [cargando,setCargando]=useState(true)
  const [error,setError]=useState(false)
  useEffect(()=>{
    let activo=true
    const tarea:Promise<Tarjeta[]> = admin
      ? balances().then(periodos=>{
          const actual=periodos[0]
          if(!actual)return []
          const b=actual.balance
          const borrador=actual.estado==='BORRADOR'
          const sinCuotas='Aún no generadas'
          return [
            {titulo:'Periodo',valor:`${String(actual.mes).padStart(2,'0')}/${actual.anio}`,detalle:borrador?'En borrador; cuotas aún no generadas':actual.estado==='GENERADO'?'Cuotas generadas':'Periodo cerrado'},
            {titulo:'Cuotas emitidas',valor:borrador?sinCuotas:soles(b.cuotas_emitidas)},
            {titulo:'Ingresos recaudados',valor:borrador?'Sin cuotas emitidas':soles(b.ingresos_validados)},
            {titulo:'Cuentas pendientes',valor:borrador?'Sin cuotas emitidas':soles(b.cuentas_pendientes)},
            {titulo:'Gastos aprobados',valor:soles(b.gastos_aprobados)},
            {titulo:'Egresos pagados',valor:soles(b.egresos_pagados)},
            {titulo:'Caja del periodo',valor:soles(b.saldo_caja_periodo),detalle:'Ingresos validados menos egresos pagados'},
            {titulo:'Recaudación',valor:borrador?'No disponible':`${b.porcentaje_recaudacion}%`},
          ]
        })
      : Promise.all([recibos(),listarPagos('?page_size=1')]).then(([lista,pagos])=>{
          const recibo=lista[0], ultimo=pagos.results[0]
          return [
            {titulo:'Último recibo',valor:recibo?soles(recibo.monto):'Sin recibos',detalle:recibo?`Periodo ${recibo.mes}/${recibo.anio}`:undefined},
            {titulo:'Saldo pendiente',valor:recibo?soles(recibo.saldo_pendiente):'Sin recibos'},
            {titulo:'Último pago',valor:ultimo?soles(ultimo.monto):'Sin pagos',detalle:ultimo?ultimo.estado.replaceAll('_',' ').toLowerCase():undefined},
            {titulo:'Estado del recibo',valor:recibo?recibo.estado.toLowerCase():'Sin recibos',detalle:recibo?.vencida?'Vencido':undefined},
          ]
        })
    tarea.then(valor=>{if(activo)setTarjetas(valor)}).catch(()=>{if(activo)setError(true)}).finally(()=>{if(activo)setCargando(false)})
    return()=>{activo=false}
  },[admin])
  if(error)return <div className="mt-6"><Aviso>No se pudo consultar la información financiera. Comprueba la conexión.</Aviso></div>
  if(cargando)return <p role="status" className="mt-6 text-sm text-slate-600">Cargando información financiera…</p>
  if(!tarjetas.length)return <div className="mt-6"><Vacio>Aún no hay periodos financieros para mostrar.</Vacio></div>
  return <section className="mt-8" aria-labelledby="resumen-financiero"><h2 id="resumen-financiero" className="text-lg font-bold text-[#005C44]">Resumen financiero</h2><div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{tarjetas.map(t=><Indicador key={t.titulo} {...t}/>)}</div></section>
}
