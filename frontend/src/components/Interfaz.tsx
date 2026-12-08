import type { ReactNode } from 'react'

export function EncabezadoPagina({seccion,titulo,descripcion,accion}:{seccion:string;titulo:string;descripcion?:string;accion?:ReactNode}) {
  return <header className="flex flex-wrap items-start justify-between gap-4"><div><p className="text-xs font-bold uppercase tracking-[0.14em] text-emerald-700">{seccion}</p><h1 className="mt-2 text-3xl font-bold tracking-tight text-[#005C44] sm:text-4xl">{titulo}</h1>{descripcion&&<p className="mt-3 max-w-2xl leading-6 text-slate-600">{descripcion}</p>}</div>{accion}</header>
}
export function Indicador({titulo,valor,detalle}:{titulo:string;valor:ReactNode;detalle?:string}) {
  return <article className="ec-card"><p className="text-sm font-medium text-slate-600">{titulo}</p><p className="mt-3 break-words text-xl font-bold tracking-tight text-[#005C44] sm:text-2xl">{valor}</p>{detalle&&<p className="mt-2 text-sm leading-5 text-slate-500">{detalle}</p>}</article>
}
const etiquetas:Record<string,string>={BORRADOR:'Borrador',GENERADO:'Generado',CERRADO:'Cerrado',PENDIENTE:'Pendiente',PENDIENTE_VALIDACION:'Por validar',PARCIAL:'Parcial',PAGADA:'Pagada',VALIDADO:'Validado',RECHAZADO:'Rechazado',RECHAZADA:'Rechazada',CONFIRMADA:'Confirmada',CANCELADA:'Cancelada',FINALIZADA:'Finalizada',PUBLICADO:'Publicado',ARCHIVADO:'Archivado'}
export function Estado({valor}:{valor:string}) {
  const tono=['PAGADA','VALIDADO','CONFIRMADA','PUBLICADO','GENERADO'].includes(valor)?'bg-emerald-50 text-emerald-800':valor.startsWith('RECHAZAD')?'bg-red-50 text-red-800':['PENDIENTE','PENDIENTE_VALIDACION','PARCIAL','BORRADOR'].includes(valor)?'bg-amber-50 text-amber-800':'bg-slate-100 text-slate-700'
  return <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${tono}`}>{etiquetas[valor]||valor}</span>
}
export function Aviso({tipo='error',children}:{tipo?:'error'|'exito'|'info';children:ReactNode}) {
  const estilo=tipo==='error'?'bg-red-50 text-red-800 border-red-200':tipo==='exito'?'bg-emerald-50 text-emerald-800 border-emerald-200':'bg-slate-50 text-slate-700 border-slate-200'
  return <p role={tipo==='error'?'alert':'status'} className={`rounded-xl border px-4 py-3 text-sm leading-6 ${estilo}`}>{children}</p>
}
export function Vacio({children}:{children:ReactNode}) { return <div className="ec-card text-sm leading-6 text-slate-600">{children}</div> }
