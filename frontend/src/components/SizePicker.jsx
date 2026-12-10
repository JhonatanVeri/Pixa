import { useEffect, useState } from 'react'
import { sampleUrl } from '../api.js'

// Mismos limites que el backend (services/imaging.py y runs.py).
const MAX_SIDE = 600
const MAX_OUT_PIXELS = 1_500_000
const CROP = 12
const FACTORS = [2, 3, 4]

// Tamano de la foto de entrada y de la salida para un factor dado.
function sizes([w0, h0], factor, mode) {
  const f = Math.min(1, MAX_SIDE / Math.max(w0, h0))
  let w = Math.floor(w0 * f)
  let h = Math.floor(h0 * f)
  if (mode === 'evaluar') {
    w -= w % CROP
    h -= h % CROP
    return { in: [w / factor, h / factor], out: [w, h] }
  }
  return { in: [w, h], out: [w * factor, h * factor] }
}

const px = ([w, h]) => `${w}×${h}`

export default function SizePicker({ params, setParams, file, sample }) {
  const [dim, setDim] = useState(null)
  const set = (k, v) => setParams((p) => ({ ...p, [k]: v }))
  const ampliar = params.mode === 'ampliar'
  const tooBig = (s) => dim && ampliar && sizes(dim, s, 'ampliar').out.reduce((a, b) => a * b) > MAX_OUT_PIXELS

  useEffect(() => {
    setDim(null)
    if (!file && !sample) return
    const url = file ? URL.createObjectURL(file) : sampleUrl(sample)
    const img = new Image()
    let alive = true
    img.onload = () => alive && setDim([img.naturalWidth, img.naturalHeight])
    img.src = url
    return () => { alive = false; if (file) URL.revokeObjectURL(url) }
  }, [file, sample])

  // Prevencion de errores: si el factor elegido no cabe en el servidor, vuelve a 2x.
  useEffect(() => { if (tooBig(params.scale)) set('scale', 2) }, [dim, params.mode, params.scale])

  return (
    <div className="sizepick">
      <div className="seg" role="group" aria-label="Qué hacer con la foto">
        <button aria-pressed={ampliar} onClick={() => set('mode', 'ampliar')}>Ampliar mi foto</button>
        <button aria-pressed={!ampliar} onClick={() => set('mode', 'evaluar')}>Medir calidad</button>
      </div>
      <div className="factors" role="group" aria-label="Factor de ampliación">
        {FACTORS.map((s) => {
          const r = dim && sizes(dim, s, params.mode)
          return (
            <button key={s} aria-pressed={params.scale === s} disabled={tooBig(s)} onClick={() => set('scale', s)}>
              <b>{s}×</b>
              <span>{!r ? ' ' : tooBig(s) ? 'demasiado grande' : ampliar ? `${px(r.out)} px` : `${px(r.in)} → ${px(r.out)}`}</span>
            </button>
          )
        })}
      </div>
      <p className="hint">
        {ampliar
          ? 'El resultado sale más grande que tu foto. No se calculan métricas.'
          : 'Reduce tu foto y la reconstruye para medir MSE y PSNR. Para que salga más grande, elige «Ampliar mi foto».'}
        {dim && Math.max(...dim) > MAX_SIDE && ` Tu foto mide ${px(dim)}: antes de procesarla se reduce a ${MAX_SIDE} px de lado.`}
      </p>
    </div>
  )
}
