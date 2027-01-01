import { useState } from 'react'
import Logo from './Logo.jsx'
import { BookIcon, ChartIcon, ChevronIcon, ClockIcon, GearIcon, HomeIcon } from './Icons.jsx'

const ITEMS = [
  ['home', 'Inicio', HomeIcon, false],
  ['results', 'Resultados', ChartIcon, true],
  ['history', 'Historial', ClockIcon, false],
  ['theory', 'Teoría', BookIcon, false],
  ['settings', 'Configuración', GearIcon, false],
]

// El navegador puede negar el almacenamiento: el menu abre desplegado
function leerMenu() {
  try { return localStorage.getItem('menu') !== 'plegado' } catch { return true }
}

export default function Sidebar({ page, setPage, hasRun }) {
  const [abierto, setAbierto] = useState(leerMenu)
  const alternar = () => {
    try { localStorage.setItem('menu', abierto ? 'plegado' : 'abierto') } catch { /* sin memoria */ }
    setAbierto(!abierto)
  }
  return (
    <aside className="side" data-abierto={abierto}>
      <div className="side-inner">
        <div className="brand">
          <Logo variant="dark" width={104} />
        </div>
        <nav className="nav" aria-label="Navegación principal">
          {ITEMS.map(([id, label, Icon, needsRun]) => (
            <button key={id} aria-current={page === id ? 'page' : undefined} disabled={needsRun && !hasRun}
              title={needsRun && !hasRun ? 'Ejecuta Gauss-Seidel primero' : abierto ? undefined : label} onClick={() => setPage(id)}>
              <Icon /><span className="texto">{label}</span>
            </button>
          ))}
        </nav>
        <button type="button" className="plegar" aria-expanded={abierto} title={abierto ? 'Contraer menú' : 'Expandir menú'} onClick={alternar}>
          <ChevronIcon /><span className="texto">Contraer menú</span>
        </button>
        <div className="side-note">
          <b>Tu privacidad primero</b>
          Las fotos se eliminan solas a las 24 h.
          <div className="bar"><i /></div>
        </div>
      </div>
    </aside>
  )
}
