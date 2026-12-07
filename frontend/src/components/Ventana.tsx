import { useEffect, useRef } from 'react'
import type { ReactNode } from 'react'

/** Diálogo nativo: captura el foco y permite salir con Escape. */
export function Ventana({titulo,cerrar,children}:{titulo:string;cerrar:()=>void;children:ReactNode}) {
  const ref=useRef<HTMLDialogElement>(null)
  useEffect(()=>{
    const dialogo=ref.current
    if(dialogo&&!dialogo.open)dialogo.showModal()
    return ()=>{if(dialogo?.open)dialogo.close()}
  },[])
  return <dialog ref={ref} aria-label={titulo} onCancel={evento=>{evento.preventDefault();cerrar()}}
    className="m-auto max-h-[calc(100dvh-2rem)] w-[calc(100%-2rem)] max-w-lg overflow-auto rounded-2xl border-0 bg-transparent p-0 shadow-xl backdrop:bg-slate-900/60">
    {children}
  </dialog>
}
