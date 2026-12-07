import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'
import { alCerrarSesionEnOtraPestana, cerrarSesion, iniciarSesion, perfil, renovarSesion } from '../services/sesion'
import type { Usuario } from '../services/sesion'

type Sesion = { usuario: Usuario | null; cargando: boolean; expirada: boolean; entrar: (correo: string, password: string) => Promise<void>; salir: () => Promise<void> }
const Contexto = createContext<Sesion | null>(null)

export function SesionProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null)
  const [cargando, setCargando] = useState(true)
  const [expirada, setExpirada] = useState(false)
  useEffect(() => alCerrarSesionEnOtraPestana(() => { setUsuario(null); setExpirada(true) }), [])
  useEffect(() => {
    let activo = true
    perfil().then((u) => { if (activo) setUsuario(u) }).catch(() => { if (activo) setUsuario(null) }).finally(() => { if (activo) setCargando(false) })
    return () => { activo = false }
  }, [])
  const entrar = useCallback(async (correo: string, password: string) => { setUsuario(await iniciarSesion(correo, password)); setExpirada(false) }, [])
  useEffect(() => {
    if (!usuario) return
    const timer = window.setInterval(() => { renovarSesion().catch(() => { setUsuario(null); setExpirada(true) }) }, 4 * 60 * 1000)
    return () => window.clearInterval(timer)
  }, [usuario])
  const salir = useCallback(async () => { await cerrarSesion(); setUsuario(null) }, [])
  return <Contexto.Provider value={{ usuario, cargando, expirada, entrar, salir }}>{children}</Contexto.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useSesion() {
  const sesion = useContext(Contexto)
  if (!sesion) throw new Error('Falta el proveedor de sesión')
  return sesion
}
