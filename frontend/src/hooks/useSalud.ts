import { useCallback, useEffect, useState } from 'react'
import { consultarSalud, servicios } from '../services/api'
import type { EstadoServicio } from '../types/salud'

export function useSalud() {
  const [estados, setEstados] = useState<Record<string, EstadoServicio>>({})
  const [intento, setIntento] = useState(0)
  const actualizar = useCallback(() => {
    setEstados({})
    setIntento((valor) => valor + 1)
  }, [])

  useEffect(() => {
    const controlador = new AbortController()
    servicios.forEach(async (servicio) => {
      let estado: EstadoServicio = 'desconectado'
      try {
        if (await consultarSalud(servicio.url, controlador.signal)) estado = 'conectado'
      } catch {
        // Un error de red, CORS o HTTP se presenta como desconexión.
      }
      if (!controlador.signal.aborted) setEstados((actual) => ({ ...actual, [servicio.id]: estado }))
    })
    return () => controlador.abort()
  }, [intento])

  return { estados, actualizar }
}
