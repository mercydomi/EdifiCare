import { FabreLogo } from '../components/FabreLogo'
import { useEffect, useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { Home, DoorOpen, Receipt, Wallet, CircleDollarSign, Scale, Trees, Megaphone, Users, Menu, X, LogOut, CalendarDays } from 'lucide-react'
import { useSesion } from '../context/SesionContext'

const admin = [
  ['Inicio', '', Home], ['Departamentos', 'departamentos', DoorOpen], ['Gastos', 'gastos', Receipt],
  ['Cuotas mensuales', 'cuotas', CircleDollarSign], ['Pagos', 'pagos', Wallet], ['Balance financiero', 'balance', Scale],
  ['Áreas comunes', 'areas', Trees], ['Servicios adicionales', 'servicios', Wallet], ['Comunicados', 'comunicados', Megaphone], ['Usuarios', 'usuarios', Users],
] as const
const general = [['Inicio', '', Home], ['Gestión de usuarios', 'usuarios', Users], ['Balance consolidado', 'balance', Scale]] as const
const residente = [
  ['Inicio', '', Home], ['Mis recibos', 'recibos', Receipt], ['Mis pagos', 'pagos', Wallet],
  ['Balance del edificio', 'balance', Scale], ['Reservas', 'reservas', CalendarDays], ['Servicios adicionales', 'servicios', Wallet], ['Comunicados', 'comunicados', Megaphone],
] as const

export function PanelLayout() {
  const { usuario, salir } = useSesion()
  const [abierto, setAbierto] = useState(false)
  const [escritorio, setEscritorio] = useState(() => window.matchMedia('(min-width: 1024px)').matches)
  const [error, setError] = useState('')
  const navegar = useNavigate()
  const esAdmin = usuario?.rol === 'ADMIN_EDIFICIO'
  const esGeneral = usuario?.rol === 'ADMIN_GENERAL'
  const base = esGeneral ? '/general' : esAdmin ? '/admin' : '/residente'
  useEffect(() => {
    const consulta=window.matchMedia('(min-width: 1024px)')
    const actualizar=()=>setEscritorio(consulta.matches)
    consulta.addEventListener('change',actualizar)
    return ()=>consulta.removeEventListener('change',actualizar)
  }, [])
  async function cerrar() { try { await salir(); navegar('/login', { replace: true }) } catch { setError('No se pudo cerrar la sesión. Vuelve a intentarlo.') } }
  return <div className="min-h-screen bg-[#F5F7F6] lg:flex">
    {abierto && <button className="fixed inset-0 z-20 bg-slate-900/50 lg:hidden" onClick={()=>setAbierto(false)} aria-label="Cerrar menú"/>}
    <aside id="navegacion-principal" inert={!abierto&&!escritorio} className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col overflow-y-auto bg-white border-r border-[#E2E8E5] px-4 py-6 text-[#252525] transition-transform lg:static lg:min-h-screen lg:translate-x-0 ${abierto?'translate-x-0':'-translate-x-full'}`}>
      <div className="mb-9 flex items-center justify-between px-2"><div className="fabre-panel-brand"><FabreLogo/><p>PORTAL RESIDENCIAL</p></div><button className="lg:hidden" aria-label="Cerrar menú" onClick={()=>setAbierto(false)}><X size={22}/></button></div>
      <p className="mb-3 px-3 text-xs font-bold uppercase tracking-widest text-[#007B5B]">Navegación</p>
      <nav className="flex-1 space-y-1" aria-label="Navegación principal">{(esGeneral?general:esAdmin?admin:residente).map(([nombre,ruta,Icono])=><NavLink key={nombre} end={!ruta} to={ruta ? `${base}/${ruta}` : base} onClick={()=>setAbierto(false)} className={({isActive})=>`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium ${isActive?'bg-[#E6F4EF] text-[#007B5B] font-semibold':'text-slate-600 hover:bg-[#F0F7F3]'}`}><Icono size={18}/>{nombre}</NavLink>)}</nav>
      <p className="px-3 pt-6 text-xs text-slate-500">EdifiCare · Caso académico Fabre</p>
    </aside>
    <div className="min-w-0 flex-1"><header className="flex min-h-20 items-center justify-between border-b border-slate-200 bg-white px-5 sm:px-8"><div className="flex items-center gap-4"><button aria-label="Abrir menú" aria-controls="navegacion-principal" aria-expanded={abierto} className="rounded-lg p-2 text-slate-700 lg:hidden" onClick={()=>setAbierto(true)}><Menu/></button><div><p className="text-sm font-semibold text-[#005C44]">Portal residencial Fabre</p><p className="text-xs text-slate-500">{esGeneral?'Administración general':esAdmin?'Gestión administrativa':'Portal del residente'}</p></div></div>
      <details className="relative"><summary className="cursor-pointer list-none rounded-lg px-3 py-2 text-right hover:bg-slate-50"><span className="block text-sm font-semibold text-[#005C44]">{usuario?.nombres} {usuario?.apellidos}</span><span className="text-xs text-slate-500">{esGeneral?'Administrador general':esAdmin?'Administrador':'Residente'}</span></summary><div className="absolute right-0 z-10 mt-2 w-56 rounded-xl border border-slate-200 bg-white p-2 shadow-lg"><p className="truncate px-3 py-2 text-xs text-slate-500">{usuario?.correo}</p><button onClick={cerrar} className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm text-slate-700 hover:bg-slate-100"><LogOut size={16}/>Cerrar sesión</button>{error && <p role="alert" className="px-3 text-xs text-red-600">{error}</p>}</div></details>
    </header><main className="mx-auto max-w-[1500px] px-5 py-9 sm:px-8"><Outlet/></main></div>
  </div>
}
