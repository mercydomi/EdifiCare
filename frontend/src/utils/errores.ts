import axios from 'axios'
export function mensajeError(error:unknown, defecto='No se pudo completar la operación. Inténtalo nuevamente.'):string {
  if(!axios.isAxiosError(error))return defecto
  if(!error.response)return 'No hay conexión con el servicio. Verifica que esté iniciado e inténtalo nuevamente.'
  const estado=error.response.status
  if(estado===400) {
    const datos:unknown=error.response.data
    if(Array.isArray(datos)&&typeof datos[0]==='string')return datos[0]
    if(typeof datos==='object'&&datos!==null){
      const entradas=Object.values(datos)
      const primer=entradas.find(x=>typeof x==='string'||(Array.isArray(x)&&typeof x[0]==='string'))
      if(typeof primer==='string')return primer
      if(Array.isArray(primer)&&typeof primer[0]==='string')return primer[0]
    }
    return 'Revisa los datos ingresados y vuelve a intentarlo.'
  }
  if(estado===401)return 'Tu sesión ha vencido. Inicia sesión nuevamente.'
  if(estado===403)return 'Tu cuenta no tiene permiso para realizar esta operación.'
  if(estado===404)return 'No se encontró el registro solicitado; puede haber cambiado.'
  if(estado===409)return 'La información cambió o ya existe. Actualiza la página e inténtalo nuevamente.'
  if(estado===503)return 'El servicio no está disponible temporalmente. Inténtalo más tarde.'
  return defecto
}
