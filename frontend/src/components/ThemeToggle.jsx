const OPTIONS = [
  ['light', '☀ Claro'],
  ['dark', '☾ Oscuro'],
  ['system', 'Auto'],
]

export default function ThemeToggle({ pref, onChange }) {
  return (
    <div className="theme" role="group" aria-label="Tema de la interfaz">
      {OPTIONS.map(([value, label]) => (
        <button key={value} aria-pressed={pref === value} onClick={() => onChange(value)} title={value === 'system' ? 'Seguir el tema del sistema' : `Tema ${label.slice(2).toLowerCase()}`}>
          {label}
        </button>
      ))}
    </div>
  )
}
