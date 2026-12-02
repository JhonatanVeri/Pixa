import { useEffect, useState } from 'react'
import { getSamples, sampleUrl } from '../api.js'

const TOLS = [1, 0.1, 0.01, 0.001]

export default function ConfigPanel({ params, setParams, file, setFile, sample, setSample, onRun, loading }) {
  const [samples, setSamples] = useState([])
  const [preview, setPreview] = useState(null)
  const [over, setOver] = useState(false)
  const set = (k, v) => setParams((p) => ({ ...p, [k]: v }))

  useEffect(() => { getSamples().then(setSamples).catch(() => {}) }, [])
  useEffect(() => {
    if (file) {
      const url = URL.createObjectURL(file)
      setPreview(url)
      return () => URL.revokeObjectURL(url)
    }
    setPreview(sample ? sampleUrl(sample) : null)
  }, [file, sample])

  const pick = (f) => { if (f) { setFile(f); setSample('') } }
  const tolIndex = Math.max(0, TOLS.indexOf(params.eps_s))
  const ready = file || sample

  return (
    <aside className="sidebar">
      <section className="card">
        <h3>1 · Foto</h3>
        <label
          className={`drop ${over ? 'on' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setOver(true) }}
          onDragLeave={() => setOver(false)}
          onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files[0]) }}
          style={{ marginTop: 10 }}
        >
          {preview ? <img src={preview} alt="Vista previa" /> : null}
          {file ? file.name : 'Arrastra una imagen o haz clic (PNG/JPG)'}
          <input type="file" accept="image/png,image/jpeg" hidden onChange={(e) => pick(e.target.files[0])} />
        </label>
        {samples.length > 0 && (
          <div className="samples" role="group" aria-label="Imágenes de ejemplo">
            {samples.map((s) => (
              <button key={s} className="chip" aria-pressed={sample === s && !file} onClick={() => { setSample(s); setFile(null) }}>
                {s.replace(/\.[^.]+$/, '')}
              </button>
            ))}
          </div>
        )}
      </section>

      <section className="card">
        <h3>2 · Modo y escala</h3>
        <div className="field" style={{ marginTop: 10 }}>
          <label>Modo</label>
          <div className="seg" role="group" aria-label="Modo">
            <button aria-pressed={params.mode === 'evaluar'} onClick={() => set('mode', 'evaluar')}>Evaluar</button>
            <button aria-pressed={params.mode === 'ampliar'} onClick={() => set('mode', 'ampliar')}>Ampliar</button>
          </div>
          <small style={{ color: 'var(--muted)' }}>
            {params.mode === 'evaluar'
              ? 'Reduce la foto, la reconstruye y mide MSE/PSNR contra la original.'
              : 'Amplía la foto tal cual (sin referencia, no hay métricas).'}
          </small>
        </div>
        <div className="field">
          <label>Factor de ampliación</label>
          <div className="seg" role="group" aria-label="Factor">
            {[2, 3, 4].map((s) => (
              <button key={s} aria-pressed={params.scale === s} onClick={() => set('scale', s)}>{s}×</button>
            ))}
          </div>
          {params.scale !== 2 && <small style={{ color: 'var(--warn)' }}>Experimental: el requisito oficial es 2×.</small>}
        </div>
        <div className="field">
          <label>Canales</label>
          <div className="seg" role="group" aria-label="Canales">
            <button aria-pressed={params.channel === 'rgb'} onClick={() => set('channel', 'rgb')}>RGB</button>
            <button aria-pressed={params.channel === 'gray'} onClick={() => set('channel', 'gray')}>Grises</button>
          </div>
        </div>
      </section>

      <section className="card">
        <h3>3 · Gauss-Seidel</h3>
        <div className="field" style={{ marginTop: 10 }}>
          <label>Tolerancia ε<sub>s</sub> <b>{params.eps_s} %</b></label>
          <input type="range" min={0} max={TOLS.length - 1} step={1} value={tolIndex} onChange={(e) => set('eps_s', TOLS[+e.target.value])} aria-label="Tolerancia" />
        </div>
        <div className="field">
          <label>Iteraciones máximas</label>
          <input type="number" min={1} max={20000} value={params.max_iter} onChange={(e) => set('max_iter', Math.max(1, Math.min(20000, +e.target.value || 1)))} />
        </div>
        <div className="field">
          <label>Vecindad</label>
          <div className="seg" role="group" aria-label="Vecindad">
            <button aria-pressed={params.vecinos === 4} onClick={() => set('vecinos', 4)}>4 vecinos</button>
            <button aria-pressed={params.vecinos === 8} onClick={() => set('vecinos', 8)}>8 vecinos</button>
          </div>
        </div>
        <button className="btn" disabled={!ready || loading} onClick={onRun}>
          {loading ? <><span className="spinner" />Calculando…</> : 'Ejecutar Gauss-Seidel'}
        </button>
        <small style={{ color: 'var(--muted)', display: 'block', marginTop: 10 }}>
          Tus fotos se eliminan automáticamente a las 24 h.
        </small>
      </section>
    </aside>
  )
}
