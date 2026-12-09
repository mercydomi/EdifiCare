
import Swal from 'sweetalert2'
import axios from 'axios'
import 'sweetalert2/dist/sweetalert2.min.css'

const base = Swal.mixin({
  confirmButtonColor: '#005C44',
  cancelButtonColor: '#64748b',
  allowOutsideClick: false,
  reverseButtons: true,
  heightAuto: false,
})

export function alertaExito(titulo: string, texto?: string) {
  return base.fire({
    icon: 'success',
    titleText: titulo,
    text: texto,
    confirmButtonText: 'Aceptar',
  })
}

export function alertaError(titulo: string, texto?: string) {
  return base.fire({
    icon: 'error',
    titleText: titulo,
    text: texto,
    confirmButtonText: 'Entendido',
  })
}

export function alertaAdvertencia(titulo: string, texto?: string) {
  return base.fire({
    icon: 'warning',
    titleText: titulo,
    text: texto,
    confirmButtonText: 'Aceptar',
  })
}

export function alertaInfo(titulo: string, texto?: string) {
  return base.fire({
    icon: 'info',
    titleText: titulo,
    text: texto,
    confirmButtonText: 'Aceptar',
  })
}

export async function confirmarAccion(
  titulo: string,
  texto?: string,
  textoBoton = 'Sí, continuar'
): Promise<boolean> {
  const r = await base.fire({
    icon: 'question',
    titleText: titulo,
    text: texto,
    showCancelButton: true,
    confirmButtonText: textoBoton,
    cancelButtonText: 'Cancelar',
    focusCancel: true,
  })

  return r.isConfirmed
}

export async function confirmarPeligro(
  titulo: string,
  texto?: string,
  textoBoton = 'Sí, continuar'
): Promise<boolean> {
  const r = await base.fire({
    icon: 'warning',
    titleText: titulo,
    text: texto,
    showCancelButton: true,
    confirmButtonColor: '#dc2626',
    confirmButtonText: textoBoton,
    cancelButtonText: 'Cancelar',
    focusCancel: true,
  })

  return r.isConfirmed
}

const toast = Swal.mixin({
  toast: true,
  position: 'top-end',
  showConfirmButton: false,
  timer: 3000,
  timerProgressBar: true,
  heightAuto: false,
})

export function toastExito(titulo: string) {
  return toast.fire({
    icon: 'success',
    titleText: titulo
  })
}

export function toastError(titulo: string) {
  return toast.fire({
    icon: 'error',
    titleText: titulo
  })
}

export function toastInfo(titulo: string) {
  return toast.fire({
    icon: 'info',
    titleText: titulo
  })
}

export async function pedirTexto(
  titulo: string,
  placeholder = ''
): Promise<string | null> {
  const r = await base.fire({
    titleText: titulo,
    input: 'text',
    inputPlaceholder: placeholder,
    showCancelButton: true,
    confirmButtonText: 'Guardar',
    cancelButtonText: 'Cancelar',
    inputValidator: v =>
      !v.trim() ? 'Escribe algo para continuar' : null,
  })

  return r.isConfirmed
    ? String(r.value).trim()
    : null
}

// Manejo de respuestas reales del servidor

const titulosHTTP: Record<number, string> = {
  400: 'Solicitud incorrecta',
  401: 'Acceso no autorizado',
  402: 'Pago requerido',
  403: 'Acceso denegado',
  404: 'Recurso no encontrado',
  405: 'Método no permitido',
  406: 'Formato no aceptado',
  409: 'Conflicto de información',
  415: 'Formato no compatible',
  422: 'Datos no procesables',
  429: 'Demasiadas solicitudes',
  500: 'Error interno del servidor',
  502: 'Error de comunicación',
  503: 'Servicio no disponible',
  504: 'Tiempo de respuesta agotado',
}

function extraerMensaje(
  datos: unknown
): string {
  if (typeof datos === 'string') {
    return datos.startsWith('<')
      ? ''
      : datos.slice(0, 500)
  }

  if (Array.isArray(datos)) {
    return datos
      .map(extraerMensaje)
      .filter(Boolean)
      .join('\n')
  }

  if (datos && typeof datos === 'object') {
    return Object.entries(datos)
      .map(([campo, valor]) => {
        const mensaje = extraerMensaje(valor)

        if (!mensaje) return ''

        return ['detail', 'detalle', 'non_field_errors'].includes(campo)
          ? mensaje
          : `${campo}: ${mensaje}`
      })
      .filter(Boolean)
      .join('\n')
  }

  return ''
}

export function mostrarError(error: unknown) {
  if (axios.isAxiosError(error)) {

    if (!error.response) {
      return alertaError(
        'Error de conexión',
        'No se pudo establecer comunicación con el servidor.'
      )
    }

    const codigo = error.response.status

    const titulo =
      titulosHTTP[codigo] || 'Error de solicitud'

    const detalle = codigo >= 500
      ? 'El servicio no pudo completar la operación.'
      : extraerMensaje(error.response.data) ||
        'No se pudo completar la operación.'

    return alertaError(
      `${codigo} - ${titulo}`,
      detalle
    )
  }

  return alertaError(
    'Error inesperado',
    'No se pudo completar la operación.'
  )
}
