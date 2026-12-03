import Logo from './Logo.jsx'
import { BookIcon, ChartIcon, ClockIcon, GearIcon, HomeIcon } from './Icons.jsx'

const ITEMS = [
  ['home', 'Inicio', HomeIcon, false],
  ['results', 'Resultados', ChartIcon, true],
  ['history', 'Historial', ClockIcon, false],
  ['theory', 'Teoría', BookIcon, false],
  ['settings', 'Configuración', GearIcon, false],
]

export default function Sidebar({ page, setPage, hasRun }) {
  return (
    <aside className="side">
      <div className="side-inner">
        <div className="brand">
          <Logo size={64} />
          <div className="name">Gauss <span>Lens</span></div>
        </div>
        <nav className="nav" aria-label="Navegación principal">
          {ITEMS.map(([id, label, Icon, needsRun]) => (
            <button key={id} aria-current={page === id ? 'page' : undefined} disabled={needsRun && !hasRun}
              title={needsRun && !hasRun ? 'Ejecuta Gauss-Seidel primero' : undefined} onClick={() => setPage(id)}>
              <Icon />{label}
            </button>
          ))}
        </nav>
        <div className="side-note">
          <b>Tu privacidad primero</b>
          Las fotos se eliminan solas a las 24 h.
          <div className="bar"><i /></div>
        </div>
      </div>
    </aside>
  )
}
