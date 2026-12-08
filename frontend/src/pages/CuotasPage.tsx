import { mostrarError } from '../utils/alertas'
import { useCallback, useEffect, useState } from 'react'
import { mensajeError } from '../utils/errores'
import { cuotas, generar, periodos, previsualizar, resumen, soles } from '../services/cuotas'
import type { Cuota, Periodo, Reparto, Resumen } from '../services/cuotas'
import { useEnvio } from '../hooks/useEnvio'

import {
  confirmarAccion,
  alertaExito
} from '../utils/alertas'

export function CuotasPage() {
  const { ocupado, ejecutar } = useEnvio()

  const [lista, setLista] = useState<Periodo[]>([])
  const [id, setId] = useState('')
  const [datos, setDatos] = useState<Reparto | null>(null)
  const [generadas, setGeneradas] = useState<Cuota[]>([])
  const [total, setTotal] = useState<Resumen | null>(null)
  const [error, setError] = useState('')

  const cargar = useCallback(async () => {
    try {
      const p = await periodos()
      setLista(p)
      setId(prev => prev || p.find(x => x.estado === 'BORRADOR')?.id || p[0]?.id || '')
    } catch {
      setError('No se pudieron cargar los periodos.')
    }
  }, [])

  useEffect(() => {
    const t = window.setTimeout(() => void cargar(), 0)
    return () => window.clearTimeout(t)
  }, [cargar])

  useEffect(() => {
    if (!id) return
    let activo = true
    Promise.all([resumen(id), cuotas(id)])
      .then(([r, c]) => {
        if (activo) {
          setTotal(r)
          setGeneradas(c)
          setDatos(null)
        }
      })
      .catch(() => {
        if (activo) setError('No se pudo consultar el periodo.')
      })
    return () => {
      activo = false
    }
  }, [id])

  const actual = lista.find(p => p.id === id)

  function mensaje(e: unknown) {
    return mensajeError(e)
  }

  async function vista() {
    await ejecutar(async () => {
      setError('')
      setDatos(null)
      try {
        setDatos(await previsualizar(id))
      } catch (e) {
        void mostrarError(e)
        setError(mensaje(e))
      }
    })
  }

  async function confirmar() {
    if (ocupado) return

    const aceptado = await confirmarAccion(
      '¿Generar cuotas mensuales?',
      'Se emitirán las cuotas de mantenimiento del periodo seleccionado.'
    )

    if (!aceptado) return

    await ejecutar(async () => {
      setError('')
      try {
        await generar(id)
        setDatos(null)
        setGeneradas(await cuotas(id))
        await cargar()

        void alertaExito('Cuotas generadas correctamente')
      } catch (e) {
        void mostrarError(e)
        setError(mensaje(e))
      }
    })
  }

  return (
    <section>
      <p className="text-sm font-semibold text-emerald-700">FINANZAS</p>
      <h1 className="mt-2 text-3xl font-bold text-[#005C44]">Cuotas mensuales</h1>
      <p className="mt-2 text-slate-500">
        Previsualiza y genera el prorrateo del periodo.
      </p>

      {error && (
        <p role="alert" className="mt-4 text-sm text-red-700">
          {error}
        </p>
      )}

      <div className="mt-6 flex flex-wrap gap-3">
        <select
          aria-label="Periodo"
          value={id}
          disabled={ocupado}
          onChange={e => {
            setDatos(null)
            setGeneradas([])
            setTotal(null)
            setId(e.target.value)
            setError('')
          }}
          className="min-h-11 rounded-lg border bg-white px-3"
        >
          <option value="">Selecciona un periodo</option>
          {lista.map(p => (
            <option value={p.id} key={p.id}>
              {p.mes}/{p.anio} · {p.estado}
            </option>
          ))}
        </select>

        <button
          disabled={!id || ocupado || actual?.estado !== 'BORRADOR'}
          onClick={() => void vista()}
          className="rounded-lg bg-[#005C44] px-4 py-2 text-white disabled:opacity-50"
        >
          Previsualizar cuotas
        </button>

        <button
          disabled={!datos || ocupado || actual?.estado !== 'BORRADOR'}
          onClick={() => void confirmar()}
          className="rounded-lg bg-emerald-700 px-4 py-2 text-white disabled:opacity-50"
        >
          {ocupado ? 'Procesando…' : 'Generar cuotas mensuales'}
        </button>
      </div>

      <div className="mt-6 grid gap-3 sm:grid-cols-3">
        {[
          ['Gastos aprobados', total ? soles(total.aprobados) : '—'],
          ['Estado', actual?.estado || '—'],
          [
            'Departamentos aplicables',
            datos
              ? String(datos.departamentos.length)
              : actual?.estado === 'GENERADO'
                ? String(generadas.length)
                : 'Previsualiza para calcular'
          ]
        ].map(([n, v]) => (
          <div key={n} className="rounded-xl border bg-white p-5">
            <p className="text-sm text-slate-500">{n}</p>
            <p className="mt-2 font-semibold">{v}</p>
          </div>
        ))}
      </div>

      {datos && (
        <p className="mt-6 text-sm">
          Coeficientes: {datos.coeficiente_total}% · Total distribuido:{' '}
          {soles(datos.total_distribuido)}
        </p>
      )}

      <div className="mt-4 overflow-auto rounded-xl border bg-white">
        <table className="w-full min-w-[450px] text-left text-sm">
          <thead className="bg-slate-50">
            <tr>
              <th className="p-4">Departamento</th>
              <th>Coeficiente</th>
              <th>Cuota</th>
            </tr>
          </thead>
          <tbody>
            {datos
              ? datos.departamentos.map(d => (
                  <tr key={d.departamento_id} className="border-t">
                    <td className="p-4">{d.numero}</td>
                    <td>{d.coeficiente}%</td>
                    <td>{soles(d.monto)}</td>
                  </tr>
                ))
              : generadas.map(d => (
                  <tr key={d.id} className="border-t">
                    <td className="p-4">{d.numero_departamento}</td>
                    <td>{d.coeficiente_aplicado}%</td>
                    <td>{soles(d.monto)}</td>
                  </tr>
                ))}
          </tbody>
        </table>
        {!datos && !generadas.length && (
          <p className="p-5 text-slate-500">
            Previsualiza el periodo para ver las cuotas.
          </p>
        )}
      </div>
    </section>
  )
}
