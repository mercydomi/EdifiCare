import type { ReactNode } from 'react'
import { Building2 } from 'lucide-react'
import { Link } from 'react-router-dom'

export function MainLayout({ children }: { children: ReactNode }) {
  return <div className="min-h-screen">
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-3 text-[#102440]"><span className="rounded-xl bg-[#102440] p-2 text-white"><Building2 size={23} /></span><span className="text-xl font-bold tracking-tight">EdifiCare</span></div>
        <Link to="/login" className="rounded-lg bg-[#102440] px-4 py-2 text-sm font-semibold text-white hover:bg-[#1b395f]">Iniciar sesión</Link>
      </div>
    </header>
    <main className="mx-auto max-w-6xl px-6 py-12 sm:py-20">{children}</main>
  </div>
}
