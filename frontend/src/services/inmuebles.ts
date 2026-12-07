import { solicitar } from './sesion'

const finance = import.meta.env.VITE_FINANCE_API_URL || 'http://127.0.0.1:18002'
const auth = import.meta.env.VITE_AUTH_API_URL || 'http://localhost:18001'
export interface Edificio { id:string; nombre:string; direccion:string; pisos:number; distrito:string; provincia:string; departamento_geografico:string }
export interface Departamento { id:string; numero:string; piso:number; area:string; coeficiente:string; activo:boolean }
export interface Usuario { id:number; nombres:string; apellidos:string; correo:string; rol:string; activo:boolean; departamento_id:string|null }
export interface Pagina<T> { count:number; next:string|null; previous:string|null; results:T[] }
export const edificio = () => solicitar<Edificio>(finance, 'GET', '/api/edificio/')
export const indicadores = () => solicitar<{total:number;activos:number;inactivos:number}>(finance, 'GET', '/api/departamentos/indicadores/')
export const departamentos = (query = '') => solicitar<Pagina<Departamento>>(finance, 'GET', '/api/departamentos/' + query)
export async function departamentosActivos(): Promise<Departamento[]> {
  const resultado: Departamento[] = []
  let page = 1
  for (;;) {
    const respuesta = await departamentos(`?page_size=50&activo=true&page=${page}`)
    resultado.push(...respuesta.results)
    if (!respuesta.next) return resultado
    page += 1
  }
}
export const guardarDepartamento = (data:Partial<Departamento>, id?:string) => solicitar<Departamento>(finance, id?'PATCH':'POST', id?`/api/departamentos/${id}/`:'/api/departamentos/', data)
export const usuarios = () => solicitar<Usuario[]>(auth, 'GET', '/api/auth/users/')
export const guardarUsuario = (data:object, id?:number) => solicitar<Usuario>(auth, id?'PATCH':'POST', id?`/api/auth/users/${id}/`:'/api/auth/users/', data)
