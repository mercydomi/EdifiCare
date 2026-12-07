import { Activity, CheckCircle2, CircleAlert, LoaderCircle } from 'lucide-react'
import type { EstadoServicio } from '../types/salud'

export function ServiceCard({ nombre, descripcion, estado }: { nombre: string; descripcion: string; estado?: EstadoServicio }) {
  return <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
    <div className="mb-6 flex items-start justify-between"><span className="rounded-xl bg-slate-100 p-3 text-[#102440]"><Activity size={21} /></span>
      {estado === 'conectado' ? <CheckCircle2 className="text-emerald-600" size={20} /> : estado === 'desconectado' ? <CircleAlert className="text-amber-600" size={20} /> : <LoaderCircle className="animate-spin text-slate-400" size={20} />}
    </div>
    <h3 className="text-lg font-semibold text-[#102440]">{nombre}</h3><p className="mt-1 text-sm text-slate-500">{descripcion}</p>
    <p aria-live="polite" className={`mt-5 text-sm font-semibold ${estado === 'conectado' ? 'text-emerald-700' : estado === 'desconectado' ? 'text-amber-700' : 'text-slate-500'}`}>
      {estado === 'conectado' ? 'Conectado' : estado === 'desconectado' ? 'Sin conexión' : 'Comprobando…'}
    </p>
  </article>
}
