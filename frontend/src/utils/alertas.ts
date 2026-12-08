
import Swal from 'sweetalert2'
import axios from 'axios'
import 'sweetalert2/dist/sweetalert2.min.css'

export const erroresHTTP: Record<number, {
  titulo: string
  mensaje: string
}> = {
  400: {
    titulo: 'Solicitud incorrecta',
    mensaje: 'Comprueba los datos ingresados.'
  },
  401: {
    titulo: 'Acceso no autorizado',
    mensaje: 'Verifica tus credenciales o inicia sesión nuevamente.'
  },
  402: {
    titulo: 'Pago requerido',
    mensaje: 'Esta operación requiere un pago previo.'
  },
  403: {
    titulo: 'Acceso denegado',
    mensaje: 'No tienes permisos para realizar esta operación.'
  },
  404: {
    titulo: 'Recurso no encontrado',
    mensaje: 'El registro solicitado no existe o no está disponible.'
  },
  405: {
    titulo: 'Método no permitido',
    mensaje: 'Esta operación no está habilitada.'
  },
  406: {
    titulo: 'Formato no aceptado',
    mensaje: 'El servidor no puede proporcionar el formato solicitado.'
  },
  409: {
    titulo: 'Conflicto de información',
    mensaje: 'Existe un conflicto con otro registro.'
  },
  415: {
    titulo: 'Formato no compatible',
    mensaje: 'El formato de los datos enviados no es compatible.'
  },
  422: {
    titulo: 'Datos no procesables',
    mensaje: 'Los datos incumplen una regla de validación.'
  },
  429: {
    titulo: 'Demasiados intentos',
    mensaje: 'Espera un momento antes de volver a intentarlo.'
  },
  500: {
    titulo: 'Error interno del servidor',
    mensaje: 'Ocurrió un problema inesperado.'
  },
  503: {
    titulo: 'Servicio no disponible',
    mensaje: 'El servicio se encuentra temporalmente no disponible.'
  }
}

export function alertaHTTP(
  codigo: number,
  detalle?: string,
  simulacion = false
) {
  const error = erroresHTTP[codigo] || {
    titulo: 'Error inesperado',
    mensaje: 'No se pudo completar la operación.'
  }

  return Swal.fire({
    icon: codigo >= 500 ? 'error' : 'warning',
    titleText: `${codigo} - ${error.titulo}`,
    text: detalle || error.mensaje,
    footer: simulacion
      ? 'EdifiCare · Simulación de prueba'
      : 'EdifiCare · Gestión residencial Fabre',
    confirmButtonText: 'Entendido',
    confirmButtonColor: '#007B5B',
    background: '#FFFFFF',
    color: '#252525',
    heightAuto: false
  })
}

export function mostrarError(error: unknown) {
  if (axios.isAxiosError(error)) {
    if (!error.response) {
      return Swal.fire({
        icon: 'error',
        title: 'Error de conexión',
        text: 'No se pudo establecer comunicación con el servidor.',
        confirmButtonColor: '#007B5B',
        heightAuto: false
      })
    }

    const codigo = error.response.status
    const datos = error.response.data

    const detalle = typeof datos?.detalle === 'string'
      ? datos.detalle
      : typeof datos?.detail === 'string'
        ? datos.detail
        : undefined

    return alertaHTTP(codigo, detalle)
  }

  return Swal.fire({
    icon: 'error',
    title: 'Error inesperado',
    text: 'No se pudo completar la operación.',
    confirmButtonColor: '#007B5B',
    heightAuto: false
  })
}

export function alertaExito(mensaje: string) {
  return Swal.fire({
    toast: true,
    position: 'top-end',
    icon: 'success',
    titleText: mensaje,
    showConfirmButton: false,
    timer: 3000,
    timerProgressBar: true,
    heightAuto: false
  })
}

export async function confirmarAccion(
  titulo: string,
  mensaje: string
) {
  const resultado = await Swal.fire({
    icon: 'question',
    titleText: titulo,
    text: mensaje,
    showCancelButton: true,
    confirmButtonText: 'Sí, confirmar',
    cancelButtonText: 'Cancelar',
    confirmButtonColor: '#007B5B',
    cancelButtonColor: '#64748B',
    reverseButtons: true,
    heightAuto: false
  })

  return resultado.isConfirmed
}
