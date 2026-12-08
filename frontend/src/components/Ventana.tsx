import { useEffect, useRef } from 'react'
import type { ReactNode } from 'react'
import { createPortal } from 'react-dom'

interface Props {
  titulo: string
  cerrar: () => void
  children: ReactNode
  ocupado?: boolean
}

export function Ventana({
  titulo,
  cerrar,
  children,
  ocupado = false
}: Props) {
  const cerrarRef = useRef(cerrar)
  cerrarRef.current = cerrar

  useEffect(() => {
    const anterior = document.body.style.overflow
    document.body.style.overflow = 'hidden'

    function teclado(e: KeyboardEvent) {
      if (
        e.key === 'Escape' &&
        !ocupado &&
        !document.querySelector('.swal2-container')
      ) {
        cerrarRef.current()
      }
    }

    document.addEventListener('keydown', teclado)

    return () => {
      document.body.style.overflow = anterior
      document.removeEventListener('keydown', teclado)
    }
  }, [ocupado])

  return createPortal(
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4"
      onClick={e => {
        if (e.target === e.currentTarget && !ocupado) cerrar()
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={titulo}
        className="relative w-full max-w-md rounded-xl bg-white shadow-xl"
      >
        <button
          type="button"
          aria-label="Cerrar ventana"
          title="Cerrar"
          disabled={ocupado}
          onClick={cerrar}
          className="absolute right-3 top-3 z-10 flex h-8 w-8 items-center justify-center rounded-full text-2xl text-slate-500 hover:bg-slate-100 hover:text-[#005C44]"
        >
          ×
        </button>

        <div className="max-h-[85vh] overflow-y-auto rounded-xl">
          {children}
        </div>
      </div>
    </div>,
    document.body
  )
}
