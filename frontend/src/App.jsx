import { useEffect, useRef, useState } from 'react'
import { runZoom } from './api.js'
import ConvergencePanel from './components/ConvergencePanel.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'
import HomePage from './components/HomePage.jsx'
import { SearchIcon } from './components/Icons.jsx'
import IterationsPanel from './components/IterationsPanel.jsx'
import ParamsPanel from './components/ParamsPanel.jsx'
import RefinePanel from './components/RefinePanel.jsx'
import ResultPanel from './components/ResultPanel.jsx'
import RunBar from './components/RunBar.jsx'
import ScalesPanel from './components/ScalesPanel.jsx'
import Sidebar from './components/Sidebar.jsx'
import TheoryPanel from './components/TheoryPanel.jsx'
import ThemeToggle from './components/ThemeToggle.jsx'
import useTheme from './useTheme.js'
import useProfile from './useProfile.js'
import Avatar from './components/Avatar.jsx'
import UserPage from './components/UserPage.jsx'

const SUBTABS = [
  ['result', 'Resultado'],
  ['iter', 'Iteraciones'],
  ['conv', 'Convergencia'],
  ['scales', 'Escalas'],
  ['refine', 'Refinamiento'],
]
const DEFAULTS = { mode: 'evaluar', scale: 2, eps_s: 0.1, max_iter: 1000, vecinos: 4, channel: 'rgb' }
const TITLES = {
  results: ['Resultados', 'Compara, mide y analiza la última ejecución.'],
  history: ['Historial', 'Cada ejecución queda registrada con sus parámetros y métricas.'],
  theory: ['Cómo funciona', 'La matemática detrás del zoom sin pixelado.'],
  settings: ['Configuración', 'Ajusta el método antes de ejecutar.'],
  user: ['Usuario', 'Tu perfil dentro de Pixa.'],
}

export default function App() {
  const [theme, setTheme] = useTheme()
  const [profile, setProfile] = useProfile()
  const [page, setPage] = useState('home')
  const [tab, setTab] = useState('result')
  const [params, setParams] = useState(DEFAULTS)
  const [file, setFile] = useState(null)
  const [sample, setSample] = useState('')
  const [run, setRun] = useState(null)
  const [loading, setLoading] = useState(false)
  const [slow, setSlow] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState('')
  const [runs, setRuns] = useState(0)
  const [query, setQuery] = useState('')
  const [gone, setGone] = useState(null) // corrida cuyas imagenes ya no cargan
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
      setRun(r); setTab('result'); setPage('results'); setRuns((n) => n + 1)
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

  // Navegación de las pestañas internas con flechas (patrón WAI-ARIA).
  const onTabKey = (e) => {
    if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return
    e.preventDefault()
    const ids = SUBTABS.map(([id]) => id)
    const i = ids.indexOf(tab)
    const next = e.key === 'Home' ? 0 : e.key === 'End' ? ids.length - 1 : (i + (e.key === 'ArrowRight' ? 1 : -1) + ids.length) % ids.length
    setTab(ids[next])
    document.getElementById(`tab-${ids[next]}`)?.focus()
  }

  const onSearch = (e) => {
    setQuery(e.target.value)
    if (e.target.value && page !== 'history') setPage('history')
  }

  return (
    <div className="app">
      <a className="skip" href="#contenido">Saltar al contenido</a>
      <Sidebar page={page} setPage={setPage} hasRun={Boolean(run)} />
      <main className="main" id="contenido" tabIndex={-1}>
        <div className="topbar">
          <label className="search">
            <SearchIcon />
            <input type="search" placeholder="Buscar una imagen en el historial…" value={query} onChange={onSearch} aria-label="Buscar una imagen en el historial" />
          </label>
          <div className="spacer" />
          <ThemeToggle pref={theme} onChange={setTheme} />
          <button className={`avatar-btn${page === 'user' ? ' on' : ''}`} onClick={() => setPage('user')} aria-label="Mi perfil" title={profile.name || 'Mi perfil'}>
            <Avatar profile={profile} size={40} />
          </button>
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

        {page === 'home' && (
          <HomePage {...{ params, setParams, file, setFile, sample, setSample, ready, loading, onRun, onCancel }} goSettings={() => setPage('settings')} />
        )}

        {page !== 'home' && (
          <div className="page-title">
            <h1>{TITLES[page][0]}</h1>
            <p>{TITLES[page][1]}</p>
          </div>
        )}

        {page === 'settings' && (
          <>
            <ParamsPanel {...{ params, setParams, defaults: DEFAULTS, loading }} />
            <div style={{ marginTop: 16 }}><RunBar {...{ ready, loading, onRun, onCancel }} /></div>
            {!ready && <p className="hint">Elige una foto en <button className="linkbtn" onClick={() => setPage('home')}>Inicio</button>.</p>}
          </>
        )}

        {page === 'results' && run && (
          <>
            <div className="tabs" role="tablist" aria-label="Secciones del resultado" onKeyDown={onTabKey}>
              {SUBTABS.map(([id, label]) => (
                <button key={id} id={`tab-${id}`} role="tab" aria-selected={tab === id} aria-controls="panel" tabIndex={tab === id ? 0 : -1} onClick={() => setTab(id)}>{label}</button>
              ))}
            </div>
            {gone === run.id && (
              <div className="note warn" role="status">
                Algunas imágenes ya no están disponibles: se borran solas al cabo de unas horas. Vuelve a ejecutar el experimento.
              </div>
            )}
            <div className="card" role="tabpanel" id="panel" aria-labelledby={`tab-${tab}`}
              onErrorCapture={(e) => e.target.tagName === 'IMG' && setGone(run.id)}>
              {tab === 'result' && <ResultPanel key={run.id} run={run} />}
              {tab === 'iter' && <IterationsPanel run={run} />}
              {tab === 'conv' && <ConvergencePanel run={run} />}
              {tab === 'scales' && <ScalesPanel run={run} />}
              {tab === 'refine' && <RefinePanel key={run.id} run={run} />}
            </div>
          </>
        )}

        {page === 'history' && <div className="card"><HistoryPanel refreshKey={runs} query={query} /></div>}
        {page === 'user' && <UserPage {...{ profile, setProfile }} />}
        {page === 'theory' && <div className="card"><TheoryPanel /></div>}
      </main>
    </div>
  )
}
