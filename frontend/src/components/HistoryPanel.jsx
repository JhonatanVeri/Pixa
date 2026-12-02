import { useEffect, useState } from 'react'
import { clearHistory, exportUrl, getHistory } from '../api.js'
import { fmt } from '../format.js'

export default function HistoryPanel({ refreshKey }) {
  const [rows, setRows] = useState([])
  const [error, setError] = useState('')
  const load = () => getHistory().then(setRows).catch((e) => setError(e.message))
  useEffect(() => { load() }, [refreshKey])

  const clear = async () => {
    if (!window.confirm('¿Borrar todo el historial de experimentos?')) return
    await clearHistory(); load()
  }

  return (
    <div>
      <h2 style={{ marginBottom: 8 }}>Historial de experimentos</h2>
      <p>Cada ejecución queda registrada con sus parámetros y métricas. Expórtalas para armar las tablas del informe.</p>
      <div className="row" style={{ marginBottom: 14 }}>
        <a className="btn ghost inline" style={{ flex: '0 0 auto' }} href={exportUrl('csv')}>⬇ CSV</a>
        <a className="btn ghost inline" style={{ flex: '0 0 auto' }} href={exportUrl('xlsx')}>⬇ Excel</a>
        <button className="btn ghost danger inline" style={{ flex: '0 0 auto' }} disabled={!rows.length} onClick={clear}>Borrar historial</button>
      </div>
      {error && <div className="error">{error}</div>}
      {rows.length === 0 ? <div className="empty">Aún no hay experimentos.</div> : (
        <div className="scroll"><table>
          <thead><tr><th>Fecha</th><th>Imagen</th><th>Tipo</th><th>Salida</th><th>Esc.</th><th>Vec.</th><th>ε<sub>s</sub></th><th>Iter.</th><th>t (s)</th><th>MSE</th><th>PSNR</th><th>SSIM</th></tr></thead>
          <tbody>{rows.map((r) => (
            <tr key={r.id}>
              <td>{r.created_at.replace('T', ' ')}</td><td>{r.image}</td><td>{r.kind}</td><td>{r.out_w}×{r.out_h}</td><td>{r.scale}×</td><td>{r.vecinos}</td>
              <td>{r.eps_s}</td><td>{r.iterations}</td><td>{fmt(r.time_s, 2)}</td><td>{fmt(r.mse)}</td><td>{fmt(r.psnr)}</td><td>{fmt(r.ssim, 4)}</td>
            </tr>
          ))}</tbody>
        </table></div>
      )}
    </div>
  )
}
