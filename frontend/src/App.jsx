import { useState } from 'react'
import { runZoom } from './api.js'
import ConfigPanel from './components/ConfigPanel.jsx'
import ConvergencePanel from './components/ConvergencePanel.jsx'
import Logo from './components/Logo.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'
import IterationsPanel from './components/IterationsPanel.jsx'
import RefinePanel from './components/RefinePanel.jsx'
import ResultPanel from './components/ResultPanel.jsx'
import ScalesPanel from './components/ScalesPanel.jsx'
import TheoryPanel from './components/TheoryPanel.jsx'

const TABS = [
  ['result', 'Resultado', true],
  ['iter', 'Iteraciones', true],
  ['conv', 'Convergencia', true],
  ['scales', 'Escalas', true],
  ['refine', 'Refinamiento', true],
  ['history', 'Historial', false],
  ['theory', 'Teoría', false],
]

export default function App() {
  const [params, setParams] = useState({ mode: 'evaluar', scale: 2, eps_s: 0.1, max_iter: 1000, vecinos: 4, channel: 'rgb' })
  const [file, setFile] = useState(null)
  const [sample, setSample] = useState('')
  const [run, setRun] = useState(null)
  const [tab, setTab] = useState('result')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [runs, setRuns] = useState(0)

  const onRun = async () => {
    setLoading(true); setError('')
    const fd = new FormData()
    if (file) fd.append('file', file)
    else fd.append('sample', sample)
    Object.entries(params).forEach(([k, v]) => fd.append(k, v))
    try {
      setRun(await runZoom(fd)); setTab('result'); setRuns((n) => n + 1)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <header className="topbar">
        <Logo size={38} />
        <div>
          <h1>Gauss <span className="brand-accent">Lens</span></h1>
          <small>Zoom sin pixelado con Gauss-Seidel · Algoritmos Numéricos para Ingeniería</small>
        </div>
      </header>
      <main className="layout">
        <ConfigPanel {...{ params, setParams, file, setFile, sample, setSample, onRun, loading }} />
        <section>
          <div className="tabs" role="tablist">
            {TABS.map(([id, label, needsRun]) => (
              <button key={id} role="tab" aria-selected={tab === id} disabled={needsRun && !run} onClick={() => setTab(id)}>{label}</button>
            ))}
          </div>
          {error && <div className="error" role="alert">{error}</div>}
          <div className="card">
            {tab === 'result' && (run ? <ResultPanel run={run} /> : (
              <div className="empty">
                <h2>Elige una foto y ejecuta Gauss-Seidel</h2>
                <p>Verás el zoom pixelado frente al reconstruido numéricamente, con MSE, PSNR y SSIM.</p>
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
    </>
  )
}
