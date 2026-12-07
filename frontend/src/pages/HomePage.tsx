import { ArrowRight, RefreshCw, ShieldCheck } from 'lucide-react'
import { ServiceCard } from '../components/ServiceCard'
import { useSalud } from '../hooks/useSalud'
import { MainLayout } from '../layouts/MainLayout'
import { servicios } from '../services/api'

export function HomePage() {
  const { estados, actualizar } = useSalud()
  return <MainLayout>
    <div className="max-w-3xl">
      <div className="mb-5 inline-flex items-center gap-2 rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700"><ShieldCheck size={15} /> GESTIÓN MÁS TRANSPARENTE</div>
      <h1 className="text-4xl font-bold tracking-tight text-[#102440] sm:text-5xl">Tu edificio, mejor organizado.</h1>
      <p className="mt-5 max-w-2xl text-base leading-7 text-slate-600 sm:text-lg">EdifiCare reúne la administración de cuotas, gastos y espacios comunes para una comunidad más informada.</p>
      <p className="mt-5 flex items-center gap-2 text-sm font-medium text-slate-500">Plataforma en preparación <ArrowRight size={16} /></p>
    </div>
    <section className="mt-16" aria-labelledby="estado-titulo">
      <div className="mb-5 flex flex-wrap items-end justify-between gap-4"><div><h2 id="estado-titulo" className="text-xl font-bold text-[#102440]">Estado de los servicios</h2><p className="mt-1 text-sm text-slate-500">Conectividad actual de la plataforma y su base de datos.</p></div>
        <button onClick={actualizar} className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"><RefreshCw size={16} /> Actualizar</button>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{servicios.map((servicio) => <ServiceCard key={servicio.id} nombre={servicio.nombre} descripcion={servicio.descripcion} estado={estados[servicio.id]} />)}</div>
      <p className="mt-5 text-xs leading-5 text-slate-500">Si un servicio aparece sin conexión, comprueba que esté iniciado y que su configuración permita el acceso desde este navegador.</p>
    </section>
  </MainLayout>
}
