
import { alertaHTTP, alertaExito, erroresHTTP }
  from '../utils/alertas'

import {
  ShieldCheck,
  AlertTriangle,
  CheckCircle
} from 'lucide-react'

export function PruebasPage() {

  return (

    <section>

      <p className="text-sm font-bold text-emerald-700">
        CONTROL DE CALIDAD
      </p>

      <h1 className="mt-2 text-3xl font-bold text-[#005C44]">
        Pruebas de respuestas HTTP
      </h1>

      <p className="mt-3 text-slate-500">
        Laboratorio visual de alertas y manejo de errores.
      </p>

      <div className="mt-6 flex gap-3 rounded-xl border
        border-emerald-200 bg-emerald-50 p-5">

        <ShieldCheck className="text-emerald-700"/>

        <p className="text-sm text-emerald-800">
          Estas pruebas son simulaciones de interfaz.
          No modifican la base de datos ni ejecutan pagos.
        </p>

      </div>

      <div className="mt-6 grid gap-4
        sm:grid-cols-2 xl:grid-cols-3">

        {Object.entries(erroresHTTP).map(([codigo, error]) => (

          <article
            key={codigo}
            className="rounded-xl border bg-white p-6"
          >

            <AlertTriangle
              size={25}
              className="text-amber-500"
            />

            <p className="mt-4 text-3xl font-bold
              text-[#005C44]">
              {codigo}
            </p>

            <h2 className="mt-2 font-semibold">
              {error.titulo}
            </h2>

            <p className="mt-2 min-h-12 text-sm
              text-slate-500">
              {error.mensaje}
            </p>

            <button
              onClick={() => void alertaHTTP(
                Number(codigo),
                undefined,
                true
              )}
              className="mt-5 w-full rounded-lg
                bg-[#007B5B] px-4 py-2 text-white"
            >
              Simular error {codigo}
            </button>

          </article>

        ))}

        <article className="rounded-xl border bg-white p-6">

          <CheckCircle className="text-emerald-600"/>

          <p className="mt-4 text-3xl font-bold
            text-[#005C44]">
            200
          </p>

          <h2 className="mt-2 font-semibold">
            Operación exitosa
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Demostración de notificación positiva.
          </p>

          <button
            onClick={() => void alertaExito(
              'Prueba exitosa'
            )}
            className="mt-5 w-full rounded-lg
              bg-[#007B5B] px-4 py-2 text-white"
          >
            Probar alerta de éxito
          </button>

        </article>

      </div>

    </section>

  )
}
