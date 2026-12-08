
import {
  ArrowRight,
  Building2,
  Wallet,
  CalendarDays,
  ShieldCheck,
  MapPin,
  Megaphone,
  Receipt
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { MainLayout } from '../layouts/MainLayout'

const proyectos = [
  {
    nombre: 'Lumen Park',
    direccion: 'Paseo Las Retamas Mz. B, lote 11',
    estado: 'En acabados',
    imagen: '/images/fabre/lumen-park.jpg',
    entregado: false
  },
  {
    nombre: 'Edificio Brindizi',
    direccion: 'Lorenzo de Brindisi N.º 166, San Carlos',
    estado: 'Entregado',
    imagen: '/images/fabre/brindizi.jpg',
    entregado: true
  },
  {
    nombre: 'Residencial Wabi Sabi',
    direccion: 'Calle Edmundo Mezger 164, San Carlos',
    estado: 'Entregado',
    imagen: '/images/fabre/wabi-sabi.jpg',
    entregado: true
  }
]

const beneficios = [
  {
    icono: Wallet,
    titulo: 'Finanzas transparentes',
    texto: 'Consulta tus cuotas, pagos y gastos de mantenimiento.'
  },
  {
    icono: CalendarDays,
    titulo: 'Reserva tus espacios',
    texto: 'Organiza el uso de las áreas comunes de tu edificio.'
  },
  {
    icono: Megaphone,
    titulo: 'Comunidad conectada',
    texto: 'Mantente informado de las novedades de tu residencia.'
  },
  {
    icono: Receipt,
    titulo: 'Control de recibos',
    texto: 'Accede al historial de tus obligaciones y movimientos.'
  }
]

export function HomePage() {
  return (
    <MainLayout>

      <section className="fabre-home-hero" id="inicio">

        <div className="fabre-home-hero-inner">

          <div className="fabre-home-intro">

            <span className="fabre-home-tag">
              <ShieldCheck size={16} />
              GESTIÓN RESIDENCIAL DIGITAL
            </span>

            <h1>
              Tu hogar.<br />
              Tu comunidad.<br />
              <span>Todo en un lugar.</span>
            </h1>

            <p>
              Una plataforma diseñada para conectar
              propietarios, residentes y administradores
              de edificios en Huancayo.
            </p>

            <div className="fabre-home-actions">
              <Link to="/login" className="fabre-home-button">
                Acceder a mi comunidad
                <ArrowRight size={19} />
              </Link>

              <a href="#proyectos" className="fabre-home-secondary">
                Conocer proyectos
              </a>
            </div>

            <div className="fabre-home-location">
              <MapPin size={17} />
              Huancayo, Junín - Perú
            </div>

          </div>

          <div className="fabre-home-hero-image">

            <div className="fabre-hero-image-caption">
              <Building2 size={25} />
              <div>
                <strong>Una nueva forma de vivir</strong>
                <p>Administración residencial inteligente</p>
              </div>
            </div>

          </div>

        </div>

      </section>

      <section id="proyectos" className="fabre-home-section">

        <div className="fabre-section-heading">
          <span>PROYECTOS INMOBILIARIOS</span>
          <h2>Espacios para vivir mejor</h2>
          <p>
            Conoce los proyectos de Inmobiliaria Fabre
            considerados en este caso práctico.
          </p>
        </div>

        <div className="fabre-project-grid">

          {proyectos.map(proyecto => (
            <article
              className="fabre-project-card"
              key={proyecto.nombre}
            >

              <div
                className="fabre-project-image"
                style={{
                  backgroundImage: `url("${proyecto.imagen}")`
                }}
              >
                <span
                  className={
                    proyecto.entregado
                      ? 'fabre-project-status delivered'
                      : 'fabre-project-status construction'
                  }
                >
                  {proyecto.estado}
                </span>
              </div>

              <div className="fabre-project-info">

                <small>DEPARTAMENTOS</small>

                <h3>{proyecto.nombre}</h3>

                <p>
                  <MapPin size={18} />
                  {proyecto.direccion}
                </p>

                {proyecto.entregado ? (
                  <Link to="/login" className="fabre-project-link">
                    Acceder al portal residencial
                    <ArrowRight size={17} />
                  </Link>
                ) : (
                  <span className="fabre-project-pending">
                    Próxima incorporación al portal
                  </span>
                )}

              </div>

            </article>
          ))}

        </div>

      </section>

      <section id="servicios" className="fabre-benefits-section">

        <div className="fabre-home-section">

          <div className="fabre-section-heading">
            <span>PORTAL DE PROPIETARIOS Y RESIDENTES</span>
            <h2>Todo lo que tu comunidad necesita</h2>
            <p>
              Simplifica la administración y disfruta
              de una comunidad mejor organizada.
            </p>
          </div>

          <div className="fabre-benefits-grid">

            {beneficios.map(({ icono: Icono, titulo, texto }) => (
              <article className="fabre-benefit-card" key={titulo}>
                <div className="fabre-benefit-icon">
                  <Icono size={27} />
                </div>
                <h3>{titulo}</h3>
                <p>{texto}</p>
              </article>
            ))}

          </div>

        </div>

      </section>

      <section className="fabre-home-section">
        <div className="fabre-home-cta">

          <div>
            <span>TU COMUNIDAD, MÁS CERCA</span>
            <h2>¿Ya tienes una cuenta?</h2>
            <p>
              Accede a tus servicios residenciales desde
              cualquier dispositivo.
            </p>
          </div>

          <Link to="/login" className="fabre-home-button">
            Iniciar sesión
            <ArrowRight size={19} />
          </Link>

        </div>
      </section>

    </MainLayout>
  )
}
