import { useState } from 'react'
import type { FormEvent } from 'react'
import { Navigate } from 'react-router-dom'
import { Building2, Eye, EyeOff, ShieldCheck, ArrowRight } from 'lucide-react'
import axios from 'axios'
import { useSesion } from '../context/SesionContext'
import { mensajeError } from '../utils/errores'

export function LoginPage() {
  const { usuario, entrar, expirada } = useSesion()
  const [correo, setCorreo] = useState('')
  const [password, setPassword] = useState('')
  const [visible, setVisible] = useState(false)
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState('')
  if (usuario) return <Navigate to={usuario.rol === 'ADMIN_EDIFICIO' ? '/admin' : '/residente'} replace />
  async function enviar(e: FormEvent) {
    e.preventDefault()
    if (!correo.trim() || !password) { setError('Ingresa tu correo y contraseña.'); return }
    setError(''); setCargando(true)
    try { await entrar(correo.trim(), password) }
    catch (err) { setError(axios.isAxiosError(err) && err.response?.status === 401 ? 'Correo o contraseña incorrectos.' : axios.isAxiosError(err)&&err.response?.status===429 ? 'Demasiados intentos. Espera un momento antes de volver a intentarlo.' : mensajeError(err, 'No pudimos iniciar sesión. Inténtalo nuevamente.')) }
    finally { setCargando(false) }
  }
  return <main className="min-h-screen bg-[#f4f7fa] lg:grid lg:grid-cols-2">
    <section className="flex flex-col justify-between bg-[#102440] px-8 py-10 text-white sm:px-14 lg:min-h-screen lg:px-20">
      <div className="flex items-center gap-3 text-xl font-bold"><span className="rounded-xl bg-white/10 p-2"><Building2 size={24}/></span>EdifiCare</div>
      <div className="max-w-lg py-14 lg:py-0"><p className="mb-5 text-sm font-semibold uppercase tracking-widest text-emerald-300">Tu comunidad, conectada</p><h1 className="text-4xl font-bold leading-tight sm:text-5xl">Una mejor forma de vivir en comunidad.</h1><p className="mt-6 text-lg leading-8 text-slate-300">Un espacio para administrar tu edificio con claridad y mantenerte cerca de lo importante.</p></div>
      <div className="flex items-center gap-2 text-sm text-slate-300"><ShieldCheck size={18} className="text-emerald-300"/> Acceso seguro a tu comunidad</div>
    </section>
    <section className="flex items-center justify-center px-6 py-16"><div className="w-full max-w-md">
      <p className="text-sm font-semibold text-emerald-700">BIENVENIDO A EDIFICARE</p><h2 className="mt-3 text-3xl font-bold text-[#102440]">Iniciar sesión</h2><p className="mt-3 text-slate-500">Ingresa tus datos para continuar.</p>
      {expirada && <p role="status" className="mt-6 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">No se pudo mantener la sesión. Inicia sesión nuevamente.</p>}
      <form onSubmit={enviar} className="mt-9 space-y-5">
        <div><label htmlFor="correo" className="mb-2 block text-sm font-semibold text-slate-700">Correo electrónico</label><input id="correo" type="email" autoComplete="username" required value={correo} onChange={e=>setCorreo(e.target.value)} placeholder="nombre@ejemplo.com" className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100"/></div>
        <div><label htmlFor="password" className="mb-2 block text-sm font-semibold text-slate-700">Contraseña</label><div className="relative"><input id="password" type={visible?'text':'password'} autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)} className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 pr-12 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100"/><button type="button" aria-label={visible?'Ocultar contraseña':'Mostrar contraseña'} onClick={()=>setVisible(!visible)} className="absolute right-4 top-3.5 text-slate-500">{visible?<EyeOff size={20}/>:<Eye size={20}/>}</button></div></div>
        {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <button disabled={cargando} className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#102440] px-4 py-3 font-semibold text-white hover:bg-[#1b395f] disabled:opacity-60">{cargando?'Ingresando…':'Ingresar'} <ArrowRight size={18}/></button>
      </form><p className="mt-8 text-sm leading-6 text-slate-500">Si necesitas acceso, comunícate con la administración de tu edificio.</p>
    </div></section>
  </main>
}
