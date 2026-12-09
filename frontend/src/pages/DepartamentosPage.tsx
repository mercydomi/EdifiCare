import { confirmarPeligro, mostrarError, toastExito } from '../utils/alertas'
import { Ventana } from '../components/Ventana'
import { useCallback, useEffect, useState } from 'react'
import { Plus, Pencil } from 'lucide-react'
import { edificio, indicadores, departamentos, guardarDepartamento, usuarios } from '../services/inmuebles'
import type { Departamento, Edificio, Usuario } from '../services/inmuebles'
import { useEnvio } from '../hooks/useEnvio'
import { mensajeError } from '../utils/errores'

const vacio = { numero:'', piso:1, area:'', coeficiente:'', activo:true }
export function DepartamentosPage() {
  const {ocupado,ejecutar}=useEnvio()
  const [datos,setDatos] = useState<Departamento[]>([]); const [ed,setEd] = useState<Edificio|null>(null)
  const [totales,setTotales] = useState<{total:number;activos:number;inactivos:number}|null>(null)
  const [personas,setPersonas] = useState<Usuario[]>([]); const [pagina,setPagina] = useState(1)
  const [total,setTotal] = useState(0); const [buscar,setBuscar] = useState(''); const [piso,setPiso] = useState(''); const [estado,setEstado] = useState('')
  const [form,setForm] = useState<Partial<Departamento>|null>(null); const [error,setError] = useState(''); const [mensaje,setMensaje] = useState(''); const [cargando,setCargando] = useState(true)
  const cargar = useCallback(async () => {
    setCargando(true); setError('')
    try { const q = new URLSearchParams({page:String(pagina),search:buscar}); if(piso) q.set('piso',piso); if(estado) q.set('activo',estado)
      const [e,t,d,u] = await Promise.all([edificio(),indicadores(),departamentos('?' + q),usuarios()])
      setEd(e);setTotales(t);setDatos(d.results);setTotal(d.count);setPersonas(u)
    } catch { setError('No se pudieron cargar los datos. Comprueba la conexión e inténtalo nuevamente.') } finally { setCargando(false) }
  },[pagina,buscar,piso,estado])
  useEffect(()=>{const timer=window.setTimeout(()=>void cargar(),0);return()=>window.clearTimeout(timer)},[cargar])
  async function guardar(e:React.FormEvent) { e.preventDefault(); if(!form)return
    await ejecutar(async()=>{try { await guardarDepartamento({numero:form.numero,piso:Number(form.piso),area:form.area,coeficiente:form.coeficiente,activo:form.activo},form.id);setForm(null);setMensaje('Departamento guardado.');void toastExito('Departamento guardado.');await cargar() }
    catch(error){void mostrarError(error);setError(mensajeError(error,'No se pudo guardar el departamento.'))}})
  }
  async function cambiar(d:Departamento) { if(d.activo && !await confirmarPeligro(`¿Desactivar el departamento ${d.numero}?`))return
    try {await guardarDepartamento({activo:!d.activo},d.id);setMensaje('Estado actualizado.');void toastExito('Estado actualizado.');await cargar()} catch(error){void mostrarError(error);setError('No se pudo cambiar el estado.')}
  }
  return <section><div className="flex flex-wrap justify-between gap-4"><div><p className="text-sm font-semibold text-emerald-700">MI COMUNIDAD</p><h1 className="mt-2 text-3xl font-bold text-[#005C44]">Departamentos</h1><p className="mt-2 text-slate-500">{ed ? `${ed.nombre} · ${ed.direccion}` : 'Información del edificio'}</p></div><button onClick={()=>setForm(vacio)} className="flex items-center gap-2 rounded-xl bg-[#005C44] px-4 py-3 text-sm font-semibold text-white"><Plus size={18}/>Nuevo departamento</button></div>
    <div className="mt-7 grid gap-3 sm:grid-cols-3">{[['Total',totales?.total],['Activos',totales?.activos],['Inactivos',totales?.inactivos]].map(([nombre,valor])=><div key={nombre} className="rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">{nombre}</p><p className="mt-2 text-2xl font-bold">{valor ?? '—'}</p></div>)}</div>
    {error && <p role="alert" className="mt-4 text-sm text-red-700">{error}</p>}{mensaje && <p role="status" className="mt-4 text-sm text-emerald-700">{mensaje}</p>}
    <div className="mt-6 flex flex-wrap gap-3"><input aria-label="Buscar departamento" placeholder="Buscar número" value={buscar} onChange={e=>{setBuscar(e.target.value);setPagina(1)}} className="rounded-lg border border-slate-300 bg-white p-2"/><input aria-label="Filtrar piso" type="number" min="1" placeholder="Piso" value={piso} onChange={e=>{setPiso(e.target.value);setPagina(1)}} className="w-24 rounded-lg border border-slate-300 bg-white p-2"/><select aria-label="Filtrar estado" value={estado} onChange={e=>{setEstado(e.target.value);setPagina(1)}} className="rounded-lg border border-slate-300 bg-white p-2"><option value="">Todos</option><option value="true">Activos</option><option value="false">Inactivos</option></select></div>
    <div className="mt-4 overflow-x-auto rounded-xl border border-slate-200 bg-white"><table className="w-full min-w-[700px] text-left text-sm"><thead className="bg-slate-50 text-slate-500"><tr>{['Número','Piso','Área m²','Coeficiente','Residente','Estado','Acciones'].map(x=><th key={x} className="p-4">{x}</th>)}</tr></thead><tbody>{datos.map(d=><tr key={d.id} className="border-t border-slate-100"><td className="p-4 font-semibold">{d.numero}</td><td>{d.piso}</td><td>{d.area}</td><td>{d.coeficiente}%</td><td>{personas.filter(u=>u.departamento_id===d.id).map(u=>`${u.nombres} ${u.apellidos}`).join(', ') || 'Sin asignar'}</td><td>{d.activo?'Activo':'Inactivo'}</td><td className="space-x-3"><button aria-label={`Editar ${d.numero}`} onClick={()=>setForm(d)}><Pencil size={16}/></button><button onClick={()=>void cambiar(d)} className="text-emerald-700">{d.activo?'Desactivar':'Activar'}</button></td></tr>)}</tbody></table>{cargando?<p className="p-5">Cargando…</p>:datos.length===0&&<p className="p-5 text-slate-500">No hay departamentos para mostrar.</p>}</div>
    <div className="mt-4 flex items-center gap-4 text-sm"><button disabled={pagina<=1} onClick={()=>setPagina(pagina-1)}>Anterior</button><span>Página {pagina} · {total} resultados</span><button disabled={pagina*10>=total} onClick={()=>setPagina(pagina+1)}>Siguiente</button></div>
    {form && <Ventana titulo="Departamento" cerrar={()=>setForm(null)}><form onSubmit={guardar} className="w-full max-w-md space-y-4 rounded-2xl bg-white p-6">{error && <p role="alert" className="text-sm text-red-700">{error}</p>}<h2 className="text-xl font-bold">{form.id?'Editar':'Nuevo'} departamento</h2>{(['numero','piso','area','coeficiente'] as const).map(campo=><label key={campo} className="block text-sm font-medium capitalize">{campo}<input required type={campo==='numero'?'text':'number'} min={campo==='numero'?undefined:'0.0001'} step={campo==='piso'?'1':'any'} value={form[campo] ?? ''} onChange={e=>setForm({...form,[campo]:e.target.value})} className="mt-1 w-full rounded-lg border border-slate-300 p-2"/></label>)}<div className="flex justify-end gap-4"><button type="button" onClick={()=>setForm(null)}>Cancelar</button><button disabled={ocupado} className="rounded-lg bg-[#005C44] px-4 py-2 text-white disabled:opacity-50">{ocupado?'Guardando…':'Guardar'}</button></div></form></Ventana>}
  </section>
}
