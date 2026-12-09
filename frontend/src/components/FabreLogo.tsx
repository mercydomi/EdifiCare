import { useState } from 'react'
import { Building2 } from 'lucide-react'

export function FabreLogo() {
  const [error, setError] = useState(false)

  return (
    <div className="fabre-logo">
      {!error ? (
        <img
          src="/images/fabre/logo-fabre.png"
          alt="Inmobiliaria Fabre"
          onError={() => setError(true)}
        />
      ) : (
        <div className="fabre-logo-fallback">
          <Building2 size={44} />
          <div>
            <small>INMOBILIARIA</small>
            <strong>FABRE</strong>
          </div>
        </div>
      )}
    </div>
  )
}
