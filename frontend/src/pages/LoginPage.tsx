
import { useState } from 'react'
import type { FormEvent } from 'react'
import { Navigate } from 'react-router-dom'
import { mostrarError } from '../utils/alertas'
import {
  Eye,
  EyeOff,
  ShieldCheck,
  ArrowRight,
  Mail,
  Lock,
  MapPin,
  Building2,
  Wallet,
  CalendarDays
} from 'lucide-react'
import axios from 'axios'
import { useSesion } from '../context/SesionContext'
import { mensajeError } from '../utils/errores'
import { FabreLogo } from '../components/FabreLogo'

export function LoginPage() {
  const { usuario, entrar, expirada } = useSesion()

  const [correo, setCorreo] = useState('')
  const [password, setPassword] = useState('')
  const [visible, setVisible] = useState(false)
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState('')

  if (usuario) {
    return (
      <Navigate
        to={usuario.rol === 'ADMIN_GENERAL' ? '/general' : usuario.rol === 'ADMIN_EDIFICIO'
          ? '/admin'
          : '/residente'}
        replace
      />
    )
  }

  async function enviar(e: FormEvent) {
    e.preventDefault()

    if (!correo.trim() || !password) {
      setError('Ingresa tu correo y contraseña.')
      return
    }

    setError('')
    setCargando(true)

    try {
      await entrar(correo.trim(), password)
    } catch (err) {
      void mostrarError(err)
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 401) {
          setError('Correo o contraseña incorrectos.')
        } else if (err.response?.status === 429) {
          setError('Demasiados intentos. Inténtalo más tarde.')
        } else {
          setError(mensajeError(err, 'No se pudo iniciar sesión.'))
        }
      } else {
        setError('No se pudo conectar con el servidor.')
      }
    } finally {
      setCargando(false)
    }
  }

  return (
    <main className="fabre-login">

      <section className="fabre-login-cover">
        <div className="fabre-cover-content">

          <span className="fabre-cover-tag">
            PORTAL RESIDENCIAL
          </span>

          <div className="fabre-cover-main">
            <p className="fabre-eyebrow">
              INMOBILIARIA FABRE
            </p>

            <h1>
              Una comunidad.<br />
              Un mejor lugar<br />
              para vivir.
            </h1>

            <p className="fabre-cover-description">
              Gestiona tus propiedades, consulta tus cuotas
              y disfruta de los espacios de tu comunidad
              desde una sola plataforma.
            </p>

            <div className="fabre-features">
              <span><Building2 size={19} /> Propiedades</span>
              <span><Wallet size={19} /> Finanzas</span>
              <span><CalendarDays size={19} /> Reservas</span>
            </div>
          </div>

          <div className="fabre-cover-location">
            <MapPin size={18} />
            Huancayo, Junín - Perú
          </div>

        </div>
      </section>

      <section className="fabre-login-panel">

        <div className="fabre-login-container">

          <FabreLogo />

          <div className="fabre-login-heading">
            <span>PLATAFORMA DE GESTIÓN RESIDENCIAL</span>
            <h2>Bienvenido a casa.</h2>
            <p>
              Ingresa a tu cuenta para acceder
              a los servicios de tu comunidad.
            </p>
          </div>

          {expirada && (
            <div className="fabre-login-alert" role="alert">
              Tu sesión ha expirado. Ingresa nuevamente.
            </div>
          )}

          <form onSubmit={enviar} className="fabre-login-form">

            <label htmlFor="correo">
              Correo electrónico
            </label>

            <div className="fabre-input">
              <Mail size={19} />
              <input
                id="correo"
                type="email"
                placeholder="nombre@correo.com"
                value={correo}
                onChange={e => setCorreo(e.target.value)}
                autoComplete="username"
                required
              />
            </div>

            <label htmlFor="password">
              Contraseña
            </label>

            <div className="fabre-input">
              <Lock size={19} />
              <input
                id="password"
                type={visible ? 'text' : 'password'}
                placeholder="Ingresa tu contraseña"
                value={password}
                onChange={e => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />

              <button
                type="button"
                className="fabre-password-toggle"
                onClick={() => setVisible(!visible)}
                aria-label={
                  visible ? 'Ocultar contraseña' : 'Mostrar contraseña'
                }
              >
                {visible ? <EyeOff size={19} /> : <Eye size={19} />}
              </button>
            </div>

            {error && (
              <div className="fabre-login-error" role="alert">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={cargando}
              className="fabre-login-submit"
            >
              {cargando ? 'Verificando...' : 'Iniciar sesión'}
              {!cargando && <ArrowRight size={19} />}
            </button>

          </form>

          <div className="fabre-login-security">
            <ShieldCheck size={22} />
            <div>
              <strong>Acceso protegido</strong>
              <p>Exclusivo para propietarios y residentes autorizados.</p>
            </div>
          </div>

          <div className="fabre-login-help">
            ¿Necesitas acceso a tu cuenta?
            <p>Comunícate con la administración de tu edificio.</p>
          </div>

          <footer className="fabre-login-footer">
            EdifiCare © 2026
            <br />
            Caso práctico académico - No oficial
          </footer>

        </div>

      </section>
    </main>
  )
}
