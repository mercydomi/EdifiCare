import { useCallback, useRef, useState } from 'react'

export function useEnvio() {
  const activo = useRef(false)
  const [ocupado,setOcupado] = useState(false)
  const ejecutar = useCallback(async (accion:()=>Promise<void>) => {
    if (activo.current) return
    activo.current = true
    setOcupado(true)
    try { await accion() }
    finally { activo.current = false; setOcupado(false) }
  }, [])
  return {ocupado,ejecutar}
}
