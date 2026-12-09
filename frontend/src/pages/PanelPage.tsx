
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import {
  ArrowRight,
  Building2,
  Wallet,
  CalendarDays,
  Receipt,
  DoorOpen,
  ChartColumn,
  MapPin
} from 'lucide-react'

import { useSesion } from '../context/SesionContext'
import { ResumenInmuebles } from '../components/ResumenInmuebles'
import { ResumenFinanciero } from '../components/ResumenFinanciero'
import { ResumenComunidad } from '../components/ResumenComunidad'
import { GraficosFinancieros } from '../components/GraficosFinancieros'

import { edificio } from '../services/inmuebles'
import type { Edificio } from '../services/inmuebles'

export function PanelPage() {

  const { usuario } = useSesion()

  const [inmueble, setInmueble] =
    useState<Edificio | null>(null)

  const esAdmin = usuario?.rol === 'ADMIN_EDIFICIO'
  const base = esAdmin ? '/admin' : '/residente'

  useEffect(() => {

    let activo = true

    edificio()
      .then(datos => {
        if (activo) setInmueble(datos)
      })
      .catch(() => {
        if (activo) setInmueble(null)
      })

    return () => { activo = false }

  }, [usuario?.id])

  const nombre = inmueble?.nombre || 'Mi comunidad'

  const imagen = nombre.toLowerCase().includes('brindizi')
    ? 'brindizi.png'
    : nombre.toLowerCase().includes('wabi')
      ? 'wabi-sabi.png'
      : 'portada.jpg'

  const accesos = esAdmin
    ? [
        {
          nombre: 'Departamentos',
          ruta: 'departamentos',
          icono: DoorOpen,
          texto: 'Gestiona las unidades residenciales.'
        },
        {
          nombre: 'Cuotas mensuales',
          ruta: 'cuotas',
          icono: Wallet,
          texto: 'Administra las obligaciones de mantenimiento.'
        },
        {
          nombre: 'Balance financiero',
          ruta: 'balance',
          icono: ChartColumn,
          texto: 'Consulta los ingresos y egresos.'
        },
      ]
    : [
        {
          nombre: 'Mis recibos',
          ruta: 'recibos',
          icono: Receipt,
          texto: 'Consulta tus cuotas de mantenimiento.'
        },
        {
          nombre: 'Mis pagos',
          ruta: 'pagos',
          icono: Wallet,
          texto: 'Revisa tus operaciones registradas.'
        },
        {
          nombre: 'Reservas',
          ruta: 'reservas',
          icono: CalendarDays,
          texto: 'Disfruta de los espacios de tu comunidad.'
        },
      ]

  const [fecha, setFecha] = useState('')
  useEffect(() => {
    const timer = window.setTimeout(() => setFecha(new Intl.DateTimeFormat('es-PE', {
      day: 'numeric', month: 'long', year: 'numeric', timeZone: 'America/Lima'
    }).format(new Date())), 0)
    return () => window.clearTimeout(timer)
  }, [])

  return (

    <section className="fabre-dashboard">

      <div className="fabre-dashboard-heading">

        <div>

          <span className="fabre-dashboard-eyebrow">
            {esAdmin
              ? 'GESTIÓN ADMINISTRATIVA'
              : 'PORTAL DEL RESIDENTE'}
          </span>

          <h1>Hola, {usuario?.nombres}</h1>

          <p>
            {esAdmin
              ? 'Supervisa la administración de tu edificio.'
              : 'Bienvenido a tu comunidad residencial.'}
          </p>

        </div>

        <span className="fabre-dashboard-date">
          <CalendarDays size={18} />
          {fecha}
        </span>

      </div>

      <div
        className="fabre-dashboard-banner"
        style={{
          backgroundImage:
            `linear-gradient(90deg, #003b2bed, #003b2b35),
            url('/images/fabre/${imagen}')`
        }}
      >

        <div className="fabre-dashboard-banner-content">

          <span>
            <Building2 size={17} />
            TU COMUNIDAD
          </span>

          <h2>{nombre}</h2>

          <p>
            <MapPin size={17} />
            {inmueble?.direccion || 'Huancayo, Junín'}
          </p>

          <div className="fabre-dashboard-banner-tag">
            Gestión residencial
          </div>

        </div>

      </div>

      <ResumenInmuebles admin={esAdmin} />

      {esAdmin ? (
        <GraficosFinancieros />
      ) : (
        <ResumenFinanciero admin={esAdmin} />
      )}

      <div className="fabre-dashboard-quick">

        <h2>Accesos rápidos</h2>

        <div className="fabre-dashboard-quick-grid">

          {accesos.map(({
            nombre,
            ruta,
            icono: Icono,
            texto
          }) => (

            <Link
              className="fabre-dashboard-quick-card"
              key={ruta}
              to={`${base}/${ruta}`}
            >

              <div className="fabre-dashboard-quick-icon">
                <Icono size={24} />
              </div>

              <h3>{nombre}</h3>

              <p>{texto}</p>

              <span>
                Abrir módulo
                <ArrowRight size={16} />
              </span>

            </Link>

          ))}

        </div>

      </div>

      <ResumenComunidad admin={esAdmin} />


      <div className="fabre-dashboard-footer">
        EdifiCare - Gestión residencial Fabre
        · Caso práctico académico
      </div>

    </section>
  )
}
