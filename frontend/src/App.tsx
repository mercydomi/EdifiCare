import { BrowserRouter, Link, Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { SesionProvider, useSesion } from './context/SesionContext'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'
import { PanelLayout } from './layouts/PanelLayout'
import { GeneralPage } from './pages/GeneralPage'
import { PanelPage } from './pages/PanelPage'
import { DepartamentosPage } from './pages/DepartamentosPage'
import { UsuariosPage } from './pages/UsuariosPage'
import { GastosPage } from './pages/GastosPage'
import { CuotasPage } from './pages/CuotasPage'
import { RecibosPage } from './pages/RecibosPage'
import { PagosPage } from './pages/PagosPage'
import { BalancePage } from './pages/BalancePage'
import { AreasPage } from './pages/AreasPage'
import { ServiciosPage } from './pages/ServiciosPage'
import { ComunicadosPage } from './pages/ComunicadosPage'
import type { Rol } from './services/sesion'

function Protegida({ rol }: { rol: Rol }) {
  const { usuario, cargando } = useSesion()
  if (cargando) return <p className="p-8 text-slate-600">Comprobando sesión…</p>
  if (!usuario) return <Navigate to="/login" replace />
  if (usuario.rol !== rol) return <Navigate to="/acceso-denegado" replace />
  return <Outlet />
}

function AccesoDenegado() {
  const { usuario } = useSesion()
  return <main className="mx-auto max-w-lg p-10"><h1 className="text-2xl font-bold text-[#005C44]">Acceso denegado</h1><p className="mt-4 text-slate-600">Tu cuenta no tiene acceso a esta sección.</p><Link className="mt-6 inline-block text-emerald-700 underline" to={usuario?.rol === 'ADMIN_GENERAL' ? '/general' : usuario?.rol === 'ADMIN_EDIFICIO' ? '/admin' : usuario ? '/residente' : '/login'}>Volver a mi espacio</Link></main>
}

export default function App() {
  return <BrowserRouter><SesionProvider><Routes>
    <Route path="/" element={<HomePage />} /><Route path="/login" element={<LoginPage />} />
    <Route path="/acceso-denegado" element={<AccesoDenegado />} />
    <Route element={<Protegida rol="ADMIN_EDIFICIO" />}><Route path="/admin" element={<PanelLayout />}><Route index element={<PanelPage />} /><Route path="departamentos" element={<DepartamentosPage />} /><Route path="usuarios" element={<UsuariosPage />} /><Route path="gastos" element={<GastosPage />} /><Route path="cuotas" element={<CuotasPage />} /><Route path="pagos" element={<PagosPage />} /><Route path="balance" element={<BalancePage />} /><Route path="areas" element={<AreasPage />} /><Route path="servicios" element={<ServiciosPage />} /><Route path="comunicados" element={<ComunicadosPage />} /></Route></Route>
    <Route element={<Protegida rol="RESIDENTE" />}><Route path="/residente" element={<PanelLayout />}><Route index element={<PanelPage />} /><Route path="recibos" element={<RecibosPage />} /><Route path="pagos" element={<PagosPage />} /><Route path="balance" element={<BalancePage />} /><Route path="reservas" element={<AreasPage />} /><Route path="servicios" element={<ServiciosPage />} /><Route path="comunicados" element={<ComunicadosPage />} /></Route></Route>
    <Route element={<Protegida rol="ADMIN_GENERAL" />}><Route path="/general" element={<PanelLayout />}><Route index element={<GeneralPage />} /><Route path="usuarios" element={<GeneralPage />} /><Route path="balance" element={<GeneralPage />} /></Route></Route>
    <Route path="*" element={<Navigate to="/" replace />} />
    
  </Routes></SesionProvider></BrowserRouter>
}
