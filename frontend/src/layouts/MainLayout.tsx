
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  MapPin,
  Globe,
  Phone,
  Mail,
  Clock,
  ChevronRight
} from 'lucide-react'
import { FabreLogo } from '../components/FabreLogo'

const serviciosFabre = [
  'Venta de Proyectos',
  'Asesoría Financiera',
  'Post-venta Expert',
  'Atención 24/7',
  'TEAM FABRE',
  'Terrenos en aporte'
]

export function MainLayout({ children }: { children: ReactNode }) {
  return (
    <div className="fabre-public-layout">

      <div className="fabre-academic-banner">
        EdifiCare - Prototipo académico basado en
        Inmobiliaria Fabre. Plataforma no oficial.
      </div>

      {/* CABECERA */}

      <header className="fabre-public-header">
        <div className="fabre-header-inner">

          <Link to="/" aria-label="Ir al inicio">
            <FabreLogo />
          </Link>

          <nav className="fabre-public-nav">
            <Link to="/">Inicio</Link>
            <a href="/#proyectos">Proyectos</a>
            <a href="/#servicios">Servicios</a>
            <a href="#contacto">Contacto</a>

            <a
              href="https://www.inmobiliariafabre.com/"
              target="_blank"
              rel="noreferrer"
            >
              Inmobiliaria
            </a>
          </nav>

          <Link to="/login" className="fabre-header-login">
            Mi comunidad
            <ArrowRight size={17} />
          </Link>

        </div>
      </header>

      <main>
        {children}
      </main>

      {/* PIE DE PAGINA */}

      <footer className="fabre-public-footer" id="contacto">

        <div className="fabre-footer-grid">

          {/* LOGO E INFORMACION */}

          <div className="fabre-footer-about">

            <Link
              to="/"
              className="fabre-footer-logo"
              aria-label="Volver al inicio"
            >
              <FabreLogo />
            </Link>

            <h3>Construyendo espacios para vivir mejor.</h3>

            <p>
              EdifiCare es una plataforma de gestión
              residencial que conecta propietarios,
              residentes y administradores.
            </p>

            <p>
              Consulta tus cuotas, revisa tus pagos
              y disfruta de los espacios comunes
              de tu comunidad.
            </p>

            <a
              className="fabre-footer-website"
              href="https://www.inmobiliariafabre.com/"
              target="_blank"
              rel="noreferrer"
            >
              <Globe size={19} />
              Visitar página oficial
              <ArrowRight size={15} />
            </a>

          </div>

          {/* SERVICIOS */}

          <div className="fabre-footer-services">

            <h3 className="fabre-footer-title">
              <ChevronRight size={20} />
              Servicios
            </h3>

            <ul className="fabre-footer-service-list">
              {serviciosFabre.map(servicio => (
                <li key={servicio}>
                  <span className="fabre-footer-dot" />
                  {servicio}
                </li>
              ))}
            </ul>

          </div>

          {/* CONTACTO */}

          <div className="fabre-footer-contact">

            <h3 className="fabre-footer-title">
              <ChevronRight size={20} />
              Contacto
            </h3>

            <div className="fabre-contact-item">

              <span className="fabre-contact-icon">
                <Phone size={21} />
              </span>

              <a href="tel:+51964247545">
                +51 964 247 545
              </a>

            </div>

            <div className="fabre-contact-item">

              <span className="fabre-contact-icon">
                <Phone size={21} />
              </span>

              <a href="tel:+51933262614">
                +51 933 262 614
              </a>

            </div>

            <div className="fabre-contact-item">

              <span className="fabre-contact-icon">
                <Mail size={21} />
              </span>

              <a href="mailto:gerencia@inmobiliariafabre.com">
                gerencia@inmobiliariafabre.com
              </a>

            </div>

            <div className="fabre-contact-item">

              <span className="fabre-contact-icon">
                <MapPin size={21} />
              </span>

              <a
                href="https://www.google.com/maps/search/?api=1&query=Jiron+Libertad+129+Huancayo+Peru"
                target="_blank"
                rel="noreferrer"
              >
                Jr. Libertad 129,
                <br />
                Huancayo, Junín - Perú
              </a>

            </div>

            <div className="fabre-contact-item fabre-contact-hours">

              <span className="fabre-contact-icon">
                <Clock size={21} />
              </span>

              <div>
                <strong>Oficina:</strong>

                <p>Lun - Vie: 9:00 am - 6:00 pm</p>
                <p>Sáb: 9:00 am - 1:00 pm</p>

                <strong>Call Center:</strong>

                <p>Lun - Dom: 9:00 am - 7:00 pm</p>
              </div>

            </div>

          </div>

        </div>

        {/* DERECHOS Y AVISO ACADEMICO */}

        <div className="fabre-footer-bottom">

          <div className="fabre-footer-bottom-inner">

            <p>
              © 2026 EdifiCare | Gestión residencial
            </p>

            <p>
              Proyecto académico basado en Inmobiliaria Fabre.
              Sin afiliación oficial.
            </p>

          </div>

        </div>

      </footer>

    </div>
  )
}
