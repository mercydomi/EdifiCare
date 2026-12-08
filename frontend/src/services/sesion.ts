import axios from 'axios'
import { mostrarError } from '../utils/alertas'
export type Rol = 'ADMIN_GENERAL' | 'ADMIN_EDIFICIO' | 'RESIDENTE'
export interface Usuario { id: number; correo: string; nombres: string; apellidos: string; rol: Rol }

// localhost mantiene las cookies same-site entre el frontend y Auth en desarrollo.
const auth = axios.create({ baseURL: import.meta.env.VITE_AUTH_API_URL || 'http://localhost:18001', withCredentials: true, timeout: 8000 })
let access: string | null = null
let csrf: string | null = null
let renovacion: Promise<string> | null = null
const canal = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('edificare-sesion') : null

// La cookie de renovación se comparte entre pestañas; su rotación debe serializarse.
function conBloqueo<T>(operacion: () => Promise<T>): Promise<T> {
  return navigator.locks ? navigator.locks.request('edificare-sesion', operacion) : operacion()
}

export function alCerrarSesionEnOtraPestana(callback: () => void): () => void {
  const recibir = (evento: MessageEvent) => {
    if (evento.data === 'salir' || evento.data === 'cambio') { access = null; callback() }
  }
  canal?.addEventListener('message', recibir)
  return () => canal?.removeEventListener('message', recibir)
}


export async function solicitar<T>(
  baseURL: string,
  method: 'GET' | 'POST' | 'PATCH' | 'DELETE',
  url: string,
  data?: unknown
): Promise<T> {

  try {

    if (!access) await renovarSesion()

    try {

      return (await axios.request<T>({
        baseURL,
        method,
        url,
        data,
        timeout: 8000,
        headers: {
          Authorization: `Bearer ${access}`
        }
      })).data

    } catch (error) {

      if (
        !axios.isAxiosError(error) ||
        error.response?.status !== 401
      ) {
        throw error
      }

      await renovarSesion()

      return (await axios.request<T>({
        baseURL,
        method,
        url,
        data,
        timeout: 8000,
        headers: {
          Authorization: `Bearer ${access}`
        }
      })).data

    }

  } catch (error) {

    void mostrarError(error)
    throw error

  }
}


async function csrfToken() {
  if (!csrf) csrf = (await auth.get<{ csrfToken: string }>('/api/session/csrf/')).data.csrfToken
  return csrf
}

export async function iniciarSesion(correo: string, password: string): Promise<Usuario> {
  return conBloqueo(async () => {
    const token = await csrfToken()
    const respuesta = await auth.post<{ access: string; usuario: Usuario }>('/api/session/login/', { correo, password }, { headers: { 'X-CSRFToken': token } })
    access = respuesta.data.access
    canal?.postMessage('cambio')
    return respuesta.data.usuario
  })
}

export function renovarSesion(): Promise<string> {
  if (!renovacion) renovacion = conBloqueo(async () => {
    const token = await csrfToken()
    const respuesta = await auth.post<{ access: string }>('/api/session/refresh/', {}, { headers: { 'X-CSRFToken': token } })
    access = respuesta.data.access
    return access
  }).finally(() => { renovacion = null })
  return renovacion
}

export async function perfil(): Promise<Usuario> {
  if (!access) await renovarSesion()
  try {
    return (await auth.get<Usuario>('/api/auth/me/', { headers: { Authorization: `Bearer ${access}` } })).data
  } catch (error) {
    if (!axios.isAxiosError(error) || error.response?.status !== 401) throw error
    await renovarSesion()
    return (await auth.get<Usuario>('/api/auth/me/', { headers: { Authorization: `Bearer ${access}` } })).data
  }
}

export async function cerrarSesion() {
  try {
    await conBloqueo(async () => {
      const token = await csrfToken()
      await auth.post('/api/session/logout/', {}, { headers: { 'X-CSRFToken': token } })
    })
  } finally { access = null; canal?.postMessage('salir') }
}
