import axios from 'axios'

export type Rol = 'ADMIN_EDIFICIO' | 'RESIDENTE'
export interface Usuario { id: number; correo: string; nombres: string; apellidos: string; rol: Rol }

// localhost mantiene las cookies same-site entre el frontend y Auth en desarrollo.
const auth = axios.create({ baseURL: import.meta.env.VITE_AUTH_API_URL || 'http://localhost:18001', withCredentials: true, timeout: 8000 })
let access: string | null = null
let csrf: string | null = null
let renovacion: Promise<string> | null = null

export async function solicitar<T>(baseURL: string, method: 'GET' | 'POST' | 'PATCH' | 'DELETE', url: string, data?: unknown): Promise<T> {
  if (!access) await renovarSesion()
  try {
    return (await axios.request<T>({ baseURL, method, url, data, timeout: 8000, headers: { Authorization: `Bearer ${access}` } })).data
  } catch (error) {
    if (!axios.isAxiosError(error) || error.response?.status !== 401) throw error
    await renovarSesion()
    return (await axios.request<T>({ baseURL, method, url, data, timeout: 8000, headers: { Authorization: `Bearer ${access}` } })).data
  }
}

async function csrfToken() {
  if (!csrf) csrf = (await auth.get<{ csrfToken: string }>('/api/session/csrf/')).data.csrfToken
  return csrf
}

export async function iniciarSesion(correo: string, password: string): Promise<Usuario> {
  const token = await csrfToken()
  const respuesta = await auth.post<{ access: string; usuario: Usuario }>('/api/session/login/', { correo, password }, { headers: { 'X-CSRFToken': token } })
  access = respuesta.data.access
  return respuesta.data.usuario
}

export function renovarSesion(): Promise<string> {
  if (!renovacion) renovacion = (async () => {
    const token = await csrfToken()
    const respuesta = await auth.post<{ access: string }>('/api/session/refresh/', {}, { headers: { 'X-CSRFToken': token } })
    access = respuesta.data.access
    return access
  })().finally(() => { renovacion = null })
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
    const token = await csrfToken()
    await auth.post('/api/session/logout/', {}, { headers: { 'X-CSRFToken': token } })
  } finally { access = null }
}
