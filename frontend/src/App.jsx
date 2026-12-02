import { useEffect, useRef, useState } from 'react'
import { runZoom } from './api.js'
import ConfigPanel from './components/ConfigPanel.jsx'
import ConvergencePanel from './components/ConvergencePanel.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'
import IterationsPanel from './components/IterationsPanel.jsx'
import Logo from './components/Logo.jsx'
import RefinePanel from './components/RefinePanel.jsx'
import ResultPanel from './components/ResultPanel.jsx'
import ScalesPanel from './components/ScalesPanel.jsx'
import TheoryPanel from './components/TheoryPanel.jsx'
import ThemeToggle from './components/ThemeToggle.jsx'
import useTheme from './useTheme.js'

const TABS = [
  ['result', 'Resultado', true],
  ['iter', 'Iteraciones', true],
  ['conv', 'Convergencia', true],
  ['scales', 'Escalas', true],
  ['refine', 'Refinamiento', true],
  ['history', 'Historial', false],
  ['theory', 'Teoría', false],
]
const DEFAULTS = { mode: 'evaluar', scale: 2, eps_s: 0.1, max_iter: 1000, vecinos: 4, channel: 'rgb' }

export default function App() {
  const [theme, setTheme] = useTheme()
  const [params, setParams] = useState(DEFAULTS)
  const [file, setFile] = useState(null)
  const [sample, setSample] = useState('')
  const [run, setRun] = useState(null)
  const [tab, setTab] = useState('result')
  const [loading, setLoading] = useState(false)
  const [slow, setSlow] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState('')
  const [runs, setRuns] = useState(0)
  const abort = useRef(null)
  const latest = useRef(() => {})

  const ready = Boolean(file || sample)

  const onRun = async () => {
    if (loading || !ready) return
    abort.current = new AbortController()
    setLoading(true); setError(''); setDone(''); setSlow(false)
    const timer = setTimeout(() => setSlow(true), 6000)
    const fd = new FormData()
    if (file) fd.append('file', file)
    else fd.append('sample', sample)
    Object.entries(params).forEach(([k, v]) => fd.append(k, v))
    try {
      const r = await runZoom(fd, abort.current.signal)
      setRun(r); setTab('result'); setRuns((n) => n + 1)
      setDone(`Listo: ${r.iterations} iteraciones en ${r.time.toFixed(2)} s.`)
    } catch (e) {
      if (e.name === 'AbortError') setDone('Ejecución cancelada.')
      else setError(e.message)
    } finally {
      clearTimeout(timer); setLoading(false); setSlow(false)
    }
  }
  const onCancel = () => abort.current?.abort()

  // Atajo de teclado: Ctrl/Cmd + Enter ejecuta (flexibilidad para usuarios expertos).
  latest.current = onRun
  useEffect(() => {
    const onKey = (e) => { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); latest.current() } }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  // Navegación de pestañas con flechas (patrón WAI-ARIA).
  const enabled = TABS.filter(([, , needsRun]) => !needsRun || run).map(([id]) => id)
  const onTabKey = (e) => {
    if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return
    e.preventDefault()
    const i = enabled.indexOf(tab)
    const next = e.key === 'Home' ? 0 : e.key === 'End' ? enabled.length - 1 : (i + (e.key === 'ArrowRight' ? 1 : -1) + enabled.length) % enabled.length
    setTab(enabled[next])
    document.getElementById(`tab-${enabled[next]}`)?.focus()
  }

  return (
    <>
      <a className="skip" href="#contenido">Saltar al contenido</a>
      <header className="topbar">
        <Logo size={38} />
        <div>
          <h1>Gauss <span className="brand-accent">Lens</span></h1>
          <small>Zoom sin pixelado con Gauss-Seidel · Algoritmos Numéricos para Ingeniería</small>
        </div>
        <div className="spacer" />
        <ThemeToggle pref={theme} onChange={setTheme} />
      </header>
      <main className="layout">
        <ConfigPanel {...{ params, setParams, defaults: DEFAULTS, file, setFile, sample, setSample, onRun, onCancel, loading }} />
        <section id="contenido" tabIndex={-1}>
          <div className="tabs" role="tablist" aria-label="Secciones" onKeyDown={onTabKey}>
            {TABS.map(([id, label, needsRun]) => (
              <button key={id} id={`tab-${id}`} role="tab" aria-selected={tab === id} aria-controls="panel" tabIndex={tab === id ? 0 : -1}
                disabled={needsRun && !run} title={needsRun && !run ? 'Ejecuta Gauss-Seidel primero' : undefined} onClick={() => setTab(id)}>{label}</button>
            ))}
          </div>

          {/* Visibilidad del estado del sistema: siempre se informa qué está pasando. */}
          <div aria-live="polite">
            {loading && (
              <div className="status"><span className="spinner" />Calculando Gauss-Seidel…{slow && ' El servidor gratuito puede estar despertando; puede tardar hasta 1 minuto.'}</div>
            )}
            {!loading && done && <div className="status ok" role="status">✔ {done}</div>}
          </div>
          {error && (
            <div className="error" role="alert">
              <span>{error}</span>
              <button className="btn ghost inline" onClick={onRun} disabled={!ready}>Reintentar</button>
            </div>
          )}

          <div className="card" role="tabpanel" id="panel" aria-labelledby={`tab-${tab}`}>
            {tab === 'result' && (run ? <ResultPanel run={run} /> : (
              <div className="empty">
                <h2>Elige una foto y ejecuta Gauss-Seidel</h2>
                <p>Verás el zoom pixelado frente al reconstruido numéricamente, con MSE, PSNR y SSIM.</p>
                <p className="hint">Tip: empieza con una foto de ejemplo en el panel izquierdo.</p>
              </div>
            ))}
            {tab === 'iter' && run && <IterationsPanel run={run} />}
            {tab === 'conv' && run && <ConvergencePanel run={run} />}
            {tab === 'scales' && run && <ScalesPanel run={run} />}
            {tab === 'refine' && run && <RefinePanel key={run.id} run={run} />}
            {tab === 'history' && <HistoryPanel refreshKey={runs} />}
            {tab === 'theory' && <TheoryPanel />}
          </div>
        </section>
      </main>
      <footer className="footer">
        <span><kbd>Ctrl</kbd> + <kbd>Enter</kbd> ejecuta</span>
        <span><kbd>←</kbd> <kbd>→</kbd> cambian de pestaña y mueven los deslizadores</span>
        <span>¿Dudas del método? Pestaña <b>Teoría</b>.</span>
      </footer>
    </>
  )
}
