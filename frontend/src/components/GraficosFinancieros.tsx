
import { useEffect, useState } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line
} from 'recharts'

import { balances } from '../services/pagos'
import type { ResumenPeriodo } from '../services/pagos'
import { soles } from '../services/cuotas'

const MESES = [
  'Ene', 'Feb', 'Mar', 'Abr',
  'May', 'Jun', 'Jul', 'Ago',
  'Sep', 'Oct', 'Nov', 'Dic'
]

const COLORES = [
  '#007B5B',
  '#E9A23B',
  '#DC6363'
]

export function GraficosFinancieros() {

  const [periodos, setPeriodos] =
    useState<ResumenPeriodo[]>([])

  const [seleccion, setSeleccion] = useState('')
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(false)

  useEffect(() => {

    let activo = true

    balances()
      .then(datos => {
        if (!activo) return

        const ordenados = [...datos].sort(
          (a, b) =>
            b.anio - a.anio || b.mes - a.mes
        )

        setPeriodos(ordenados)
        setSeleccion(ordenados[0]?.id || '')
      })
      .catch(() => {
        if (activo) setError(true)
      })
      .finally(() => {
        if (activo) setCargando(false)
      })

    return () => { activo = false }

  }, [])

  const actual = periodos.find(
    p => p.id === seleccion
  )

  const b = actual?.balance

  const historico = [...periodos]
    .filter(p => p.estado !== 'BORRADOR')
    .reverse()
    .slice(-6)
    .map(p => ({
      mes: `${MESES[p.mes - 1]} ${p.anio}`,
      ingresos: Number(p.balance.ingresos_validados),
      egresos: Number(p.balance.egresos_pagados),
      emitido: Number(p.balance.cuotas_emitidas),
      recaudacion: Number(
        p.balance.porcentaje_recaudacion
      )
    }))

  const distribucion = b ? [
    {
      name: 'Pagados',
      value: b.departamentos_pagados
    },
    {
      name: 'Parciales',
      value: b.departamentos_parciales
    },
    {
      name: 'Pendientes',
      value: b.departamentos_pendientes
    }
  ] : []

  const total = distribucion.reduce(
    (suma, item) => suma + item.value,
    0
  )

  if (cargando) {
    return <p className="mt-6 text-slate-500">
      Cargando gráficos financieros...
    </p>
  }

  if (error) {
    return <p className="mt-6 text-red-600">
      No se pudo cargar la información financiera.
    </p>
  }

  if (!periodos.length) {
    return null
  }

  return (

    <section className="fabre-finanzas">

      <div className="fabre-finanzas-heading">

        <div>
          <h2>Análisis financiero</h2>
          <p>
            Seguimiento de la administración residencial.
          </p>
        </div>

        <select
          aria-label="Periodo financiero"
          value={seleccion}
          onChange={e => setSeleccion(e.target.value)}
        >
          {periodos.map(p => (
            <option key={p.id} value={p.id}>
              {MESES[p.mes - 1]} {p.anio}
            </option>
          ))}
        </select>

      </div>

      {b && (

        <div className="fabre-finanzas-kpis">

          {[
            ['Cuotas emitidas', b.cuotas_emitidas],
            ['Ingresos recaudados', b.ingresos_validados],
            ['Egresos pagados', b.egresos_pagados],
            ['Saldo pendiente', b.cuentas_pendientes]
          ].map(([nombre, valor]) => (

            <article
              className="fabre-finanzas-kpi"
              key={nombre}
            >
              <p>{nombre}</p>
              <strong>{soles(valor)}</strong>
            </article>

          ))}

        </div>

      )}

      <div className="fabre-finanzas-grid">

        <article className="fabre-chart-card">

          <h3>Ingresos y egresos</h3>
          <p>Movimientos de los últimos seis periodos</p>

          <ResponsiveContainer width="100%" height={300}>

            <BarChart data={historico}>

              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="#E2E8E5"
              />

              <XAxis
                dataKey="mes"
                tick={{ fontSize: 11 }}
                axisLine={false}
              />

              <YAxis
                tick={{ fontSize: 11 }}
                axisLine={false}
              />

              <Tooltip
                formatter={valor => soles(Number(valor))}
              />

              <Legend />

              <Bar
                dataKey="ingresos"
                name="Ingresos"
                fill="#007B5B"
                radius={[5, 5, 0, 0]}
              />

              <Bar
                dataKey="egresos"
                name="Egresos"
                fill="#98CC00"
                radius={[5, 5, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </article>

        <article className="fabre-chart-card">

          <h3>Estado de las cuotas</h3>
          <p>Distribución de departamentos</p>

          {total > 0 ? (

            <ResponsiveContainer width="100%" height={300}>

              <PieChart>

                <Pie
                  data={distribucion}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={65}
                  outerRadius={100}
                  paddingAngle={3}
                >
                  {distribucion.map((item, indice) => (
                    <Cell
                      key={item.name}
                      fill={COLORES[indice]}
                    />
                  ))}
                </Pie>

                <Tooltip />
                <Legend />

              </PieChart>

            </ResponsiveContainer>

          ) : (

            <p className="py-20 text-center">
              No hay cuotas emitidas en este periodo.
            </p>

          )}

        </article>

        <article className="fabre-chart-card fabre-chart-wide">

          <h3>Evolución de la recaudación</h3>
          <p>Porcentaje de cuotas cobradas por periodo</p>

          <ResponsiveContainer width="100%" height={270}>

            <LineChart data={historico}>

              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#E2E8E5"
                vertical={false}
              />

              <XAxis dataKey="mes" />

              <YAxis
                domain={[0, 100]}
                tickFormatter={v => `${v}%`}
              />

              <Tooltip
                formatter={v => `${Number(v).toFixed(2)}%`}
              />

              <Line
                type="monotone"
                dataKey="recaudacion"
                name="Recaudación"
                stroke="#007B5B"
                strokeWidth={3}
                dot={{ r: 5 }}
              />

            </LineChart>

          </ResponsiveContainer>

        </article>

      </div>

    </section>
  )
}
