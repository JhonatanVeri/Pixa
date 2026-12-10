import { useState } from 'react'
import CompareSlider from './CompareSlider.jsx'
import SizeCompare from './SizeCompare.jsx'
import { imageUrl, pin } from '../api.js'
import { fmt, METHOD_LABELS, SHORT_LABELS } from '../format.js'

export default function ResultPanel({ run }) {
  const m = run.metrics
  // El original siempre se puede elegir: al ampliar, es la foto tal como se subió ('small').
  const original = m ? 'original' : 'small'
  const options = [original, 'nearest', 'bilinear', 'bicubic', 'gs', ...(m ? ['error_gs', 'error_nearest'] : [])]
  const label = (k) => (k === original ? 'Original' : METHOD_LABELS[k])
  const [left, setLeft] = useState('nearest')
  const [right, setRight] = useState('gs')
  const [open, setOpen] = useState(false)
  const [pinned, setPinned] = useState(!!run.pinned)
  const [pinError, setPinError] = useState('')
  const togglePin = async () => {
    setPinError('')
    try {
      const r = await pin(run.id, !pinned)
      setPinned(!!r.pinned)
    } catch (e) {
      setPinError(e.message)
    }
  }
  const expires = run.expires_at ? new Date(run.expires_at).toLocaleString() : null

  const ranking = m ? ['gs', 'nearest', 'bilinear', 'bicubic'].filter((k) => m[k]) : []
  const bestKey = ranking.length ? ranking.reduce((a, b) => ((m[a].psnr ?? 999) >= (m[b].psnr ?? 999) ? a : b)) : null
  const [w, h] = run.info.out_size
  const [sw, sh] = run.info.small_size

  return (
    <div>
      <div className="stats">
        <div className="stat"><span>Foto pequeña → ampliada</span><b>{sw}×{sh} → {w}×{h}</b></div>
        <div className="stat"><span>Píxeles desconocidos (B=1)</span><b>{run.info.unknown_pct} %</b><small> {run.info.unknown_pixels.toLocaleString()} px</small></div>
        <div className="stat"><span>Iteraciones</span><b>{run.iterations}</b><small> {run.converged ? 'convergió' : 'llegó al máximo'}</small></div>
        <div className="stat"><span>Tiempo</span><b>{fmt(run.time, 2)} s</b></div>
        {m && <div className="stat"><span>PSNR Gauss-Seidel</span><b>{fmt(m.gs.psnr, 2)} dB</b></div>}
      </div>

      <p className="params-line mono">
        {run.params.scale}× · {run.params.vecinos} vecinos · ε<sub>s</sub> {run.params.eps_s} % · máx. {run.params.max_iter} it. · {run.params.channel === 'rgb' ? 'RGB' : 'grises'} · modo {run.mode}
      </p>

      <SizeCompare run={run} />

      <div className="row" style={{ marginBottom: 12 }}>
        {[['Izquierda', left, setLeft], ['Derecha', right, setRight]].map(([side, val, set]) => (
          <div className="field" key={side} style={{ margin: 0 }}>
            <label htmlFor={`sel-${side}`}>{side}</label>
            <select id={`sel-${side}`} value={val} onChange={(e) => set(e.target.value)}>
              {options.map((o) => <option key={o} value={o}>{label(o)}</option>)}
            </select>
          </div>
        ))}
      </div>
      <CompareSlider
        left={imageUrl(run.id, left)} right={imageUrl(run.id, right)}
        leftLabel={label(left)} rightLabel={label(right)}
      />

      <div className="row" style={{ marginTop: 14 }}>
        <a className="btn ghost inline" href={imageUrl(run.id, 'gs')} download={`zoom_${run.params.scale}x_gauss_seidel.png`}>⬇ Descargar resultado</a>
        <button className="btn ghost inline" onClick={togglePin} aria-pressed={pinned}>{pinned ? '📌 Fijado 14 días' : '📌 Fijar 14 días'}</button>
        <button className="btn ghost inline" onClick={() => setOpen((o) => !o)}>{open ? 'Ocultar' : 'Ver'} máscara B y foto pequeña</button>
      </div>
      {pinError && <div className="error" style={{ marginTop: 10 }}>{pinError}</div>}
      {expires && <p style={{ color: 'var(--muted)', marginTop: 10 }}>Las imágenes se eliminan automáticamente el {expires}. Fíjalo para conservarlo 14 días.</p>}

      {open && (
        <div className="grid2" style={{ marginTop: 14 }}>
          <div><h3>Foto pequeña (entrada)</h3><img className="thumb" style={{ marginTop: 8 }} src={imageUrl(run.id, 'small')} alt="Foto pequeña" /></div>
          <div><h3>Máscara B (blanco = incógnita)</h3><img className="thumb" style={{ marginTop: 8 }} src={imageUrl(run.id, 'mask')} alt="Máscara B" /></div>
        </div>
      )}

      {m ? (
        <section className="card" style={{ marginTop: 18 }}>
          <h2 style={{ marginBottom: 12 }}>Comparación de métodos</h2>
          <div className="scroll">
            <table>
              <thead><tr><th>Método</th><th>MSE ↓</th><th>PSNR (dB) ↑</th><th>SSIM ↑</th></tr></thead>
              <tbody>
                {ranking.map((k) => (
                  <tr key={k} className={k === bestKey ? 'best' : ''}>
                    <td>{SHORT_LABELS[k]}{k === bestKey ? ' ★' : ''}</td>
                    <td>{fmt(m[k].mse)}</td><td>{fmt(m[k].psnr)}</td><td>{fmt(m[k].ssim, 4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {bestKey !== 'gs' ? (
            <div className="note">
              <b>En esta prueba {SHORT_LABELS[bestKey]} obtuvo el mejor PSNR.</b> Es un resultado válido: esos métodos están pensados para ampliar.
              {m.gs.psnr > m.nearest.psnr && <> Gauss-Seidel supera al pixelado por {fmt(m.gs.psnr - m.nearest.psnr, 2)} dB.</>}
            </div>
          ) : (
            <div className="note"><b>Gauss-Seidel obtuvo el mejor PSNR en esta prueba.</b> Con ≥ 30 dB se considera una buena reconstrucción, y ≥ 40 dB excelente.</div>
          )}
        </section>
      ) : (
        <div className="note warn"><b>Modo «Ampliar»:</b> no hay foto sana de referencia, así que no se calculan MSE, PSNR ni SSIM. Cambia a «Evaluar» para medir la calidad.</div>
      )}
    </div>
  )
}
