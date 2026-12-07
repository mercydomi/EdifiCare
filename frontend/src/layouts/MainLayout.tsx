import type { ReactNode } from 'react'
import { Building2 } from 'lucide-react'

export function MainLayout({ children }: { children: ReactNode }) {
  return <div className="min-h-screen">
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-3 text-[#102440]"><span className="rounded-xl bg-[#102440] p-2 text-white"><Building2 size={23} /></span><span className="text-xl font-bold tracking-tight">EdifiCare</span></div>
        <span className="text-xs font-semibold tracking-wide text-slate-500">PLATAFORMA DE ADMINISTRACIÓN</span>
      </div>
    </header>
    <main className="mx-auto max-w-6xl px-6 py-12 sm:py-20">{children}</main>
  </div>
}
