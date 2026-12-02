import { useEffect, useState } from 'react'
import { iterUrl } from '../api.js'
import { fmt } from '../format.js'

// Recorre las capturas guardadas: k = 0 es la aproximacion inicial (vecino mas cercano).
export default function IterationsPanel({ run }) {
  const ks = run.snapshots
  const [idx, setIdx] = useState(ks.length - 1)
  const [playing, setPlaying] = useState(false)

  useEffect(() => { setIdx(ks.length - 1); setPlaying(false) }, [run.id])
  useEffect(() => {
    if (!playing) return
    const t = setInterval(() => setIdx((i) => {
      if (i >= ks.length - 1) { setPlaying(false); return i }
      return i + 1
    }), 600)
    return () => clearInterval(t)
  }, [playing, ks.length])

  const k = ks[idx]
  const eps = k === 0 ? null : run.history[k - 1]

  return (
    <div>
      <p>Gauss-Seidel es un método <b>iterativo</b>: la imagen se va construyendo vuelta a vuelta. Aquí ves cómo evoluciona desde la aproximación inicial hasta la convergencia.</p>
      <div className="stats">
        <div className="stat"><span>Iteración</span><b>{k}</b><small> de {run.iterations}</small></div>
        <div className="stat"><span>ε<sub>a,máx</sub> en esta vuelta</span><b>{k === 0 ? 'inicio' : `${fmt(eps, 4)} %`}</b></div>
        <div className="stat"><span>Tolerancia ε<sub>s</sub></span><b>{run.params.eps_s} %</b></div>
      </div>
      <div className="compare" style={{ cursor: 'default' }}>
        <img src={iterUrl(run.id, k)} alt={`Imagen en la iteración ${k}`} />
        <span className="tag l">k = {k}</span>
      </div>
      <div className="row" style={{ marginTop: 14 }}>
        <button className="btn ghost inline" style={{ flex: '0 0 auto' }} onClick={() => { if (idx >= ks.length - 1) setIdx(0); setPlaying((p) => !p) }}>
          {playing ? '⏸ Pausa' : '▶ Reproducir'}
        </button>
        <input type="range" min={0} max={ks.length - 1} value={idx} onChange={(e) => { setPlaying(false); setIdx(+e.target.value) }} aria-label="Iteración" style={{ flex: '1 1 300px' }} />
      </div>
      <div className="samples" style={{ marginTop: 10 }}>
        {ks.map((v, i) => (
          <button key={v} className="chip" aria-pressed={i === idx} onClick={() => { setPlaying(false); setIdx(i) }}>{v}</button>
        ))}
      </div>
    </div>
  )
}
