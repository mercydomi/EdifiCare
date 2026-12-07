import { Link, useLocation } from 'react-router-dom'
import { ArrowRight, Clock3, ShieldCheck } from 'lucide-react'
import { useSesion } from '../context/SesionContext'
import { ResumenInmuebles } from '../components/ResumenInmuebles'
import { ResumenFinanciero } from '../components/ResumenFinanciero'
import { ResumenComunidad } from '../components/ResumenComunidad'

const nombres: Record<string,string> = {departamentos:'Departamentos',gastos:'Gastos',cuotas:'Cuotas mensuales',pagos:'Pagos',balance:'Balance financiero',areas:'Áreas comunes',comunicados:'Comunicados',usuarios:'Usuarios',recibos:'Mis recibos',reservas:'Reservas'}

export function PanelPage() {
  const { usuario } = useSesion()
  const path = useLocation().pathname.split('/').filter(Boolean)
  const modulo = path[1]
  const esAdmin = usuario?.rol === 'ADMIN_EDIFICIO'
  if (modulo) return <section><p className="text-sm font-semibold text-emerald-700">MI COMUNIDAD</p><h1 className="mt-3 text-3xl font-bold text-[#102440]">{nombres[modulo] || 'Módulo'}</h1><div className="mt-8 rounded-2xl border border-slate-200 bg-white p-8"><Clock3 className="text-slate-400"/><h2 className="mt-4 font-semibold text-[#102440]">Módulo pendiente de implementación</h2><p className="mt-2 text-sm leading-6 text-slate-500">Esta sección estará disponible en una próxima etapa.</p></div></section>
  const base = esAdmin ? '/admin' : '/residente'
  const accesos = esAdmin ? [['Departamentos','departamentos'],['Cuotas mensuales','cuotas'],['Balance financiero','balance']] : [['Mis recibos','recibos'],['Mis pagos','pagos'],['Reservas','reservas']]
  return <section><p className="text-sm font-semibold uppercase tracking-wide text-emerald-700">Bienvenido a tu espacio</p><h1 className="mt-3 text-3xl font-bold tracking-tight text-[#102440]">Hola, {usuario?.nombres}</h1><p className="mt-3 max-w-2xl text-slate-500">Aquí encontrarás las herramientas para {esAdmin?'administrar tu edificio':'mantenerte al día con tu comunidad'}.</p>
    <ResumenInmuebles admin={esAdmin} />
    <ResumenFinanciero admin={esAdmin} />
    <ResumenComunidad admin={esAdmin} />
    <div className="mt-9 rounded-2xl bg-[#102440] p-7 text-white sm:p-9"><ShieldCheck className="text-emerald-300"/><h2 className="mt-4 text-xl font-semibold">Una comunidad más informada</h2><p className="mt-2 max-w-2xl text-sm leading-6 text-slate-300">Consulta las cuotas, pagos y actividades de tu comunidad.</p></div>
    <div className="mt-10"><h2 className="text-lg font-bold text-[#102440]">Accesos rápidos</h2><div className="mt-4 grid gap-4 sm:grid-cols-3">{accesos.map(([nombre,ruta])=><Link key={ruta} to={`${base}/${ruta}`} className="rounded-2xl border border-slate-200 bg-white p-5 hover:border-emerald-300"><div className="flex items-start justify-between"><span className="font-semibold text-[#102440]">{nombre}</span><ArrowRight size={18} className="text-slate-400"/></div><p className="mt-4 text-sm text-slate-500">Consultar módulo</p></Link>)}</div></div>
  </section>
}
