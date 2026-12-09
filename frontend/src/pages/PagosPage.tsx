import { confirmarAccion, mostrarError, pedirTexto, toastExito } from '../utils/alertas'
import { Ventana } from '../components/Ventana'
import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { useSesion } from '../context/SesionContext'
import { cuotas, periodos, recibos, soles } from '../services/cuotas'
import type { Cuota, Periodo } from '../services/cuotas'
import { balances, decidirPago, listarPagos, registrarPago } from '../services/pagos'
import type { Pago, ResumenPeriodo } from '../services/pagos'
import { Estado } from '../components/Interfaz'
import { fechaPeru } from '../utils/formato'
import { mensajeError } from '../utils/errores'
import { useEnvio } from '../hooks/useEnvio'

const limpio={cuota:'',monto:'',fecha_pago:'',medio:'TRANSFERENCIA',codigo_operacion:'',entidad:'',comprobante:''}
export function PagosPage(){
  const {ocupado,ejecutar}=useEnvio()
  const secuencia=useRef(0)
  const {usuario}=useSesion(); const admin=usuario?.rol==='ADMIN_EDIFICIO'
  const [periodo,setPeriodo]=useState('');const [listaPeriodos,setListaPeriodos]=useState<Periodo[]>([]);const [resumenes,setResumenes]=useState<ResumenPeriodo[]>([])
  const [recibosLista,setRecibosLista]=useState<Cuota[]>([]);const [lista,setLista]=useState<Pago[]>([]);const [total,setTotal]=useState(0);const [pagina,setPagina]=useState(1)
  const [estado,setEstado]=useState('');const [buscar,setBuscar]=useState('');const [form,setForm]=useState<typeof limpio|null>(null);const [error,setError]=useState('');const [mensaje,setMensaje]=useState('');const [cargando,setCargando]=useState(false)
  const cargar=useCallback(async()=>{
    const turno=++secuencia.current
    setCargando(true)
    try{
      const [ps,bs]=await Promise.all([admin?periodos():Promise.resolve([]),balances()])
      if(turno!==secuencia.current)return
      setListaPeriodos(ps);setResumenes(bs)
      const seleccionado=periodo || (admin?(ps.find(p=>p.estado==='GENERADO')?.id||ps[0]?.id||''):'')
      if(admin&&!periodo&&seleccionado)setPeriodo(seleccionado)
      const query=new URLSearchParams({page:String(pagina),page_size:'20'})
      if(seleccionado&&seleccionado!=='todos')query.set('periodo',seleccionado)
      if(estado)query.set('estado',estado)
      if(buscar.trim())query.set('search',buscar.trim())
      const [p,c]=await Promise.all([listarPagos('?'+query),admin?(seleccionado&&seleccionado!=='todos'?cuotas(seleccionado):Promise.resolve([])):recibos()])
      if(turno!==secuencia.current)return
      setLista(p.results);setTotal(p.count);setRecibosLista(c);setError('')
    }catch(error){if(turno===secuencia.current)setError(mensajeError(error,'No se pudieron cargar los pagos.'))}finally{if(turno===secuencia.current)setCargando(false)}
  },[admin,periodo,estado,pagina,buscar])
  useEffect(()=>{const invalidar=()=>{secuencia.current++};const timer=window.setTimeout(()=>void cargar(),0);return()=>{window.clearTimeout(timer);invalidar()}},[cargar])
  const actual=recibosLista.find(c=>c.id===form?.cuota);const resumenActual=resumenes.find(x=>x.id===periodo)
  async function guardar(e:FormEvent){e.preventDefault();if(!form)return;await ejecutar(async()=>{setCargando(true);try{await registrarPago(form);setForm(null);setMensaje('Pago registrado y pendiente de validación.');void toastExito('Pago registrado y pendiente de validación.');await cargar()}catch(error){void mostrarError(error);setError(mensajeError(error,'No se pudo registrar el pago.'))}finally{setCargando(false)}})}
  async function decidir(p:Pago,accion:'validar'|'rechazar'){let motivo='';if(accion==='rechazar'){motivo=(await pedirTexto('Indica el motivo de rechazo:'))||'';if(!motivo.trim())return}else if(!await confirmarAccion('¿Validar este pago?'))return
    setCargando(true);try{await decidirPago(p.id,accion,motivo);setMensaje(accion==='validar'?'Pago validado.':'Pago rechazado.');void toastExito(accion==='validar'?'Pago validado.':'Pago rechazado.');await cargar()}catch(error){void mostrarError(error);setError('No se pudo procesar el pago; verifica su estado y el saldo.')}finally{setCargando(false)}
  }
  return <section><div className="flex flex-wrap justify-between gap-4"><div><p className="text-sm font-semibold text-emerald-700">FINANZAS</p><h1 className="mt-2 text-3xl font-bold text-[#005C44]">{admin?'Pagos':'Mis pagos'}</h1><p className="mt-2 text-slate-500">Operaciones registradas externamente y su validación.</p></div><button disabled={admin&&(!periodo||periodo==='todos')} onClick={()=>setForm(limpio)} className="rounded-xl bg-[#005C44] px-4 py-3 text-sm font-semibold text-white disabled:opacity-50">Registrar pago</button></div>
    {admin&&periodo==='todos'&&<p className="mt-3 text-sm text-slate-600">Selecciona un periodo específico para registrar un pago.</p>}
    {admin&&resumenActual&&<div className="mt-6 grid gap-3 sm:grid-cols-3">{[['Recaudado',resumenActual.balance.ingresos_validados],['Pendiente de validación',resumenActual.balance.pagos_pendientes],['Cuentas pendientes',resumenActual.balance.cuentas_pendientes]].map(([n,v])=><div key={n} className="rounded-xl border bg-white p-5"><p className="text-sm text-slate-500">{n}</p><p className="mt-2 text-xl font-semibold">{soles(v)}</p></div>)}</div>}
    {error&&<p role="alert" className="mt-4 text-sm text-red-700">{error}</p>}{mensaje&&<p role="status" className="mt-4 text-sm text-emerald-700">{mensaje}</p>}
    <div className="mt-6 flex flex-wrap gap-3">{admin&&<select aria-label="Periodo" value={periodo} onChange={e=>{setLista([]);setRecibosLista([]);setPeriodo(e.target.value);setPagina(1)}} className="rounded-lg border bg-white p-2"><option value="todos">Todos los periodos</option>{listaPeriodos.map(p=><option key={p.id} value={p.id}>{p.mes}/{p.anio} · {p.estado}</option>)}</select>}<input placeholder="Buscar departamento o código" aria-label="Buscar" value={buscar} onChange={e=>{setBuscar(e.target.value);setPagina(1)}} className="rounded-lg border bg-white p-2"/><select aria-label="Estado" value={estado} onChange={e=>{setEstado(e.target.value);setPagina(1)}} className="rounded-lg border bg-white p-2"><option value="">Todos los estados</option><option value="PENDIENTE_VALIDACION">Pendiente de validación</option><option value="VALIDADO">Validado</option><option value="RECHAZADO">Rechazado</option></select></div>
    <div className="mt-4 overflow-auto rounded-xl border bg-white"><table className="w-full min-w-[800px] text-left text-sm"><thead className="bg-slate-50"><tr>{['Departamento','Fecha','Monto','Medio','Código','Estado','Trazabilidad','Acciones'].map(x=><th className="p-4" key={x}>{x}</th>)}</tr></thead><tbody>{lista.map(p=><tr key={p.id} className="border-t"><td className="p-4">{p.departamento}</td><td>{fechaPeru(p.fecha_pago)}</td><td>{soles(p.monto)}</td><td>{p.medio}</td><td>{p.codigo_operacion}{p.entidad&&<p className="text-slate-500">{p.entidad}</p>}{p.comprobante&&<p className="text-slate-500">Ref.: {p.comprobante}</p>}</td><td><Estado valor={p.estado}/>{p.motivo_rechazo&&<p className="text-red-700">{p.motivo_rechazo}</p>}</td><td>Registrado: {p.registrado_por}{p.validado_por&&<p>Revisado: {p.validado_por} · {p.validado_en?fechaPeru(p.validado_en):""}</p>}</td><td>{admin&&p.estado==='PENDIENTE_VALIDACION'&&<div className="space-x-2"><button disabled={cargando} onClick={()=>void decidir(p,'validar')} className="text-emerald-700">Validar</button><button disabled={cargando} onClick={()=>void decidir(p,'rechazar')} className="text-red-700">Rechazar</button></div>}</td></tr>)}</tbody></table>{cargando?<p className="p-5">Cargando…</p>:!lista.length&&<p className="p-5 text-slate-500">No hay pagos para mostrar.</p>}</div>
    <div className="mt-4 flex gap-4 text-sm"><button disabled={pagina<=1} onClick={()=>setPagina(pagina-1)}>Anterior</button><span>Página {pagina} · {total} pagos</span><button disabled={pagina*20>=total} onClick={()=>setPagina(pagina+1)}>Siguiente</button></div>
    {form&&<Ventana titulo="Registrar pago" cerrar={()=>setForm(null)}><form onSubmit={guardar} className="max-h-[90vh] w-full max-w-md space-y-3 overflow-auto rounded-xl bg-white p-6"><h2 className="text-xl font-bold">Registrar pago</h2>{error&&<p role="alert" className="text-red-700">{error}</p>}<label className="block text-sm">Recibo<select required value={form.cuota} onChange={e=>setForm({...form,cuota:e.target.value})} className="block w-full rounded border p-2"><option value="">Selecciona un recibo</option>{recibosLista.filter(c=>c.estado!=='PAGADA').map(c=><option key={c.id} value={c.id}>Dpto. {c.numero_departamento} · {c.mes}/{c.anio} · {soles(c.saldo_pendiente)}</option>)}</select></label>{actual&&<p className="text-sm text-slate-600">Saldo pendiente: {soles(actual.saldo_pendiente)}</p>}{(['monto','fecha_pago','codigo_operacion','entidad','comprobante'] as const).map(x=><label key={x} className="block text-sm">{({monto:'Monto (S/)',fecha_pago:'Fecha de pago',codigo_operacion:'Código de operación',entidad:'Entidad financiera (opcional)',comprobante:'Referencia de comprobante (opcional)'})[x]}<input required={!['entidad','comprobante'].includes(x)} type={x==='monto'?'number':x==='fecha_pago'?'date':'text'} min={x==='monto'?'0.01':undefined} step={x==='monto'?'0.01':undefined} value={form[x]} onChange={e=>setForm({...form,[x]:e.target.value})} className="block w-full rounded border p-2"/></label>)}<label className="block text-sm">Medio<select value={form.medio} onChange={e=>setForm({...form,medio:e.target.value})} className="block w-full rounded border p-2"><option value="TRANSFERENCIA">Transferencia bancaria</option><option value="DEPOSITO">Depósito bancario</option><option>YAPE</option><option>PLIN</option><option>EFECTIVO</option><option>OTROS</option></select></label><div className="flex justify-end gap-4"><button type="button" onClick={()=>setForm(null)}>Cancelar</button><button disabled={cargando||ocupado} className="rounded bg-[#005C44] px-4 py-2 text-white disabled:opacity-50">{ocupado?'Guardando…':'Guardar'}</button></div></form></Ventana>}
  </section>
}
