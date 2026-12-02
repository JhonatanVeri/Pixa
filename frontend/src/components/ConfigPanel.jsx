import { useEffect, useState } from 'react'
import { getSamples, sampleUrl } from '../api.js'

const TOLS = [1, 0.1, 0.01, 0.001]
const MAX_MB = 15

export default function ConfigPanel({ params, setParams, defaults, file, setFile, sample, setSample, onRun, onCancel, loading }) {
  const [samples, setSamples] = useState([])
  const [preview, setPreview] = useState(null)
  const [over, setOver] = useState(false)
  const [fileError, setFileError] = useState('')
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

  // Prevención de errores: se valida el archivo antes de enviarlo.
  const pick = (f) => {
    if (!f) return
    if (!/^image\/(png|jpeg)$/.test(f.type)) return setFileError('Formato no admitido: usa una imagen PNG o JPG.')
    if (f.size > MAX_MB * 1024 * 1024) return setFileError(`La imagen pesa más de ${MAX_MB} MB.`)
    setFileError('')
    setFile(f)
    setSample('')
  }
  const tolIndex = Math.max(0, TOLS.indexOf(params.eps_s))
  const ready = file || sample
  const heavy = params.eps_s <= 0.001 && params.max_iter > 5000
  const changed = JSON.stringify(params) !== JSON.stringify(defaults)

  return (
    <aside className="sidebar" aria-label="Configuración">
      <section className="card">
        <h3>1 · Foto</h3>
        <label
          className={`drop ${over ? 'on' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setOver(true) }}
          onDragLeave={() => setOver(false)}
          onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files[0]) }}
          style={{ marginTop: 10 }}
        >
          {preview ? <img src={preview} alt="Vista previa de la foto elegida" /> : null}
          {file ? file.name : 'Arrastra una imagen o haz clic (PNG/JPG, máx. 15 MB)'}
          <input type="file" accept="image/png,image/jpeg" className="sr-only" onChange={(e) => pick(e.target.files[0])} aria-describedby="file-error" />
        </label>
        <p id="file-error" className="hint warn" role="alert" style={{ margin: '6px 0 0' }}>{fileError}</p>
        {samples.length > 0 && (
          <>
            <p className="hint" style={{ margin: '10px 0 0' }}>¿Sin foto a mano? Prueba una de ejemplo:</p>
            <div className="samples" role="group" aria-label="Imágenes de ejemplo">
              {samples.map((s) => (
                <button key={s} className="chip" aria-pressed={sample === s && !file} onClick={() => { setSample(s); setFile(null); setFileError('') }}>
                  {s.replace(/\.[^.]+$/, '')}
                </button>
              ))}
            </div>
          </>
        )}
      </section>

      <section className="card">
        <h3>2 · Modo y escala</h3>
        <div className="field" style={{ marginTop: 10 }}>
          <span className="lbl" id="lbl-mode">Modo</span>
          <div className="seg" role="group" aria-labelledby="lbl-mode">
            <button aria-pressed={params.mode === 'evaluar'} onClick={() => set('mode', 'evaluar')}>Evaluar</button>
            <button aria-pressed={params.mode === 'ampliar'} onClick={() => set('mode', 'ampliar')}>Ampliar</button>
          </div>
          <span className="hint">
            {params.mode === 'evaluar'
              ? 'Reduce la foto, la reconstruye y mide MSE/PSNR contra la original.'
              : 'Amplía la foto tal cual (sin referencia, no hay métricas).'}
          </span>
        </div>
        <div className="field">
          <span className="lbl" id="lbl-scale">Factor de ampliación</span>
          <div className="seg" role="group" aria-labelledby="lbl-scale">
            {[2, 3, 4].map((s) => (
              <button key={s} aria-pressed={params.scale === s} onClick={() => set('scale', s)}>{s}×</button>
            ))}
          </div>
          {params.scale !== 2 && <span className="hint warn">Experimental: el requisito oficial es 2×.</span>}
        </div>
        <div className="field">
          <span className="lbl" id="lbl-ch">Canales</span>
          <div className="seg" role="group" aria-labelledby="lbl-ch">
            <button aria-pressed={params.channel === 'rgb'} onClick={() => set('channel', 'rgb')}>RGB (color)</button>
            <button aria-pressed={params.channel === 'gray'} onClick={() => set('channel', 'gray')}>Grises</button>
          </div>
        </div>
      </section>

      <section className="card">
        <h3>3 · Gauss-Seidel</h3>
        <div className="field" style={{ marginTop: 10 }}>
          <label htmlFor="eps">Tolerancia ε<sub>s</sub> <b>{params.eps_s} %</b></label>
          <input id="eps" type="range" min={0} max={TOLS.length - 1} step={1} value={tolIndex} onChange={(e) => set('eps_s', TOLS[+e.target.value])} aria-valuetext={`${params.eps_s} por ciento`} aria-describedby="eps-hint" />
          <span id="eps-hint" className="hint">Se detiene cuando el mayor cambio por vuelta es menor que este valor. Menor = más preciso y más lento.</span>
        </div>
        <div className="field">
          <label htmlFor="maxit">Iteraciones máximas</label>
          <input id="maxit" type="number" min={1} max={20000} value={params.max_iter} onChange={(e) => set('max_iter', Math.max(1, Math.min(20000, +e.target.value || 1)))} />
          <span className="hint">Tope de seguridad: entre 1 y 20 000.</span>
        </div>
        <div className="field">
          <span className="lbl" id="lbl-vec">Vecindad</span>
          <div className="seg" role="group" aria-labelledby="lbl-vec">
            <button aria-pressed={params.vecinos === 4} onClick={() => set('vecinos', 4)}>4 vecinos</button>
            <button aria-pressed={params.vecinos === 8} onClick={() => set('vecinos', 8)}>8 vecinos</button>
          </div>
          <span className="hint">4: arriba, abajo, izquierda, derecha. 8: suma también las diagonales.</span>
        </div>
        {heavy && <p className="hint warn">Con esta tolerancia y tantas iteraciones el cálculo puede tardar bastante.</p>}

        <div className="btn-row">
          {loading ? (
            <button className="btn" onClick={onCancel}><span className="spinner" />Cancelar</button>
          ) : (
            <button className="btn" disabled={!ready} onClick={onRun}>Ejecutar Gauss-Seidel</button>
          )}
          <button className="btn ghost inline" style={{ flex: '0 0 auto' }} disabled={!changed || loading} onClick={() => setParams(defaults)} title="Volver a los valores por defecto">Restablecer</button>
        </div>
        <p className="hint" style={{ margin: '10px 0 0' }}>
          {ready ? <>Atajo: <kbd>Ctrl</kbd> + <kbd>Enter</kbd>. Tus fotos se eliminan automáticamente a las 24 h.</> : 'Elige o sube una foto para poder ejecutar.'}
        </p>
      </section>
    </aside>
  )
}
