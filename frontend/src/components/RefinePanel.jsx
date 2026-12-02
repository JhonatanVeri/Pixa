import { useState } from 'react'
import CompareSlider from './CompareSlider.jsx'
import { imageUrl, refine } from '../api.js'
import { fmt } from '../format.js'

export default function RefinePanel({ run }) {
  const [form, setForm] = useState({ eps_s: 0.01, max_iter: 1000, vecinos: run.params.vecinos === 4 ? 8 : 4 })
  const [child, setChild] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const go = async () => {
    setLoading(true); setError('')
    try { setChild(await refine(run.id, form)) } catch (e) { setError(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <h2 style={{ marginBottom: 8 }}>Segunda ejecución (refinamiento)</h2>
      <div className="note warn">
        <b>Condiciones de frontera:</b> el refinamiento parte del resultado anterior pero <b>mantiene fijos los píxeles originales (B = 0)</b> y solo recalcula las incógnitas. Así no se modifica información real ni se trata toda la imagen como desconocida.
      </div>
      <div className="row" style={{ margin: '14px 0' }}>
        <div className="field" style={{ margin: 0 }}>
          <label htmlFor="rf-eps">Nueva tolerancia ε<sub>s</sub> (%)</label>
          <input id="rf-eps" type="number" step="any" min={0.0001} max={100} value={form.eps_s} onChange={(e) => setForm({ ...form, eps_s: +e.target.value })} />
        </div>
        <div className="field" style={{ margin: 0 }}>
          <label htmlFor="rf-it">Iteraciones máximas</label>
          <input id="rf-it" type="number" min={1} max={20000} value={form.max_iter} onChange={(e) => setForm({ ...form, max_iter: +e.target.value })} />
        </div>
        <div className="field" style={{ margin: 0 }}>
          <label htmlFor="rf-v">Vecindad</label>
          <select id="rf-v" value={form.vecinos} onChange={(e) => setForm({ ...form, vecinos: +e.target.value })}>
            <option value={4}>4 vecinos</option><option value={8}>8 vecinos</option>
          </select>
        </div>
      </div>
      <button className="btn inline" disabled={loading} onClick={go}>{loading ? <><span className="spinner" />Refinando…</> : 'Refinar resultado'}</button>
      {error && <div className="error" style={{ marginTop: 12 }}>{error}</div>}
      {child && (
        <div style={{ marginTop: 18 }}>
          <CompareSlider left={imageUrl(run.id, 'gs')} right={imageUrl(child.id, 'gs')} leftLabel="1.ª ejecución" rightLabel="2.ª (refinada)" />
          <div className="scroll" style={{ marginTop: 14 }}><table>
            <thead><tr><th>Versión</th><th>Vecindad</th><th>Iteraciones</th><th>MSE</th><th>PSNR (dB)</th></tr></thead>
            <tbody>
              <tr><td>1.ª ejecución</td><td>{run.params.vecinos}</td><td>{run.iterations}</td><td>{fmt(run.metrics?.gs.mse)}</td><td>{fmt(run.metrics?.gs.psnr)}</td></tr>
              <tr><td>2.ª refinada</td><td>{child.params.vecinos}</td><td>{child.iterations}</td><td>{fmt(child.metrics?.gs.mse)}</td><td>{fmt(child.metrics?.gs.psnr)}</td></tr>
            </tbody>
          </table></div>
          <p style={{ color: 'var(--muted)', marginTop: 10 }}>Cambio promedio entre versiones (MSE): <b className="mono">{fmt(child.delta_vs_parent, 4)}</b>. Si usas la misma vecindad, una primera ejecución ya convergida casi no cambia; la mejora viene de cambiar de 4 a 8 vecinos o de bajar la tolerancia.</p>
        </div>
      )}
    </div>
  )
}
