import { useState } from 'react'
import { scales } from '../api.js'
import { fmt } from '../format.js'

export default function ScalesPanel({ run }) {
  const [res, setRes] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const go = async () => {
    setLoading(true); setError('')
    try { setRes((await scales(run.id, [2, 3, 4])).results) } catch (e) { setError(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <h2 style={{ marginBottom: 8 }}>Experimento 2× · 3× · 4×</h2>
      <p>El requisito oficial es 2×. Aquí se estudia cómo crece el problema con el factor: más píxeles desconocidos, más iteraciones y más tiempo. Usa los mismos parámetros ({run.params.vecinos} vecinos, ε<sub>s</sub> = {run.params.eps_s} %).</p>
      <button className="btn inline" disabled={loading} onClick={go}>{loading ? <><span className="spinner" />Calculando…</> : 'Ejecutar experimento'}</button>
      {error && <div className="error" style={{ marginTop: 12 }}>{error}</div>}
      {res && (
        <div className="scroll" style={{ marginTop: 16 }}><table>
          <thead><tr><th>Factor</th><th>Tamaño final</th><th>Píxeles desconocidos</th><th>Iteraciones</th><th>Tiempo (s)</th><th>MSE</th><th>PSNR (dB)</th><th>PSNR bilineal</th></tr></thead>
          <tbody>{res.map((r) => (
            <tr key={r.scale}><td>{r.scale}×</td><td>{r.out_size[0]}×{r.out_size[1]}</td><td>{r.unknown_pixels.toLocaleString()}</td><td>{r.iterations}</td><td>{fmt(r.time, 3)}</td><td>{fmt(r.mse)}</td><td>{fmt(r.psnr)}</td><td>{fmt(r.bilinear_psnr)}</td></tr>
          ))}</tbody>
        </table></div>
      )}
      <div className="note">A mayor factor hay menos información conocida (89 % de incógnitas en 3×, 94 % en 4×), por eso la calidad baja y se necesitan más vueltas.</div>
    </div>
  )
}
