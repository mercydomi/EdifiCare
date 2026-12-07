import axios from 'axios'

export const api = (baseURL: string) => axios.create({ baseURL, timeout: 5000 })

export const servicios = [
  { id: 'auth', nombre: 'Identidad', descripcion: 'Acceso y usuarios', url: import.meta.env.VITE_AUTH_API_URL || 'http://127.0.0.1:18001' },
  { id: 'finance', nombre: 'Finanzas', descripcion: 'Cuotas y movimientos', url: import.meta.env.VITE_FINANCE_API_URL || 'http://127.0.0.1:18002' },
  { id: 'community', nombre: 'Comunidad', descripcion: 'Espacios y comunicados', url: import.meta.env.VITE_COMMUNITY_API_URL || 'http://127.0.0.1:18003' },
] as const

export async function consultarSalud(url: string, signal?: AbortSignal): Promise<boolean> {
  const respuesta = await api(url).get('/health/', { signal })
  return respuesta.data?.estado === 'ok' && respuesta.data?.base_datos === 'conectada'
}
