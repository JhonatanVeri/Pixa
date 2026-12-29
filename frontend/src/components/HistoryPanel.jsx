import { useEffect, useState } from 'react'
import { clearHistory, downloadHistory, getHistory } from '../api.js'
import { fmt } from '../format.js'

const PAGE = 100

export default function HistoryPanel({ refreshKey, query = '' }) {
  const [rows, setRows] = useState([])
  const [error, setError] = useState('')
  const [more, setMore] = useState(false)
  // offset 0 recarga la lista; mayor que 0 agrega la pagina siguiente
  const load = (offset = 0) =>
    getHistory(PAGE, offset)
      .then((page) => {
        setRows((prev) => (offset ? [...prev, ...page] : page))
        setMore(page.length === PAGE)
        setError('')
      })
      .catch((e) => setError(e.message))
  useEffect(() => { load() }, [refreshKey])

  const shown = query ? rows.filter((r) => r.image.toLowerCase().includes(query.toLowerCase())) : rows

  const download = (fmt) => downloadHistory(fmt).catch((e) => setError(e.message))

  const clear = async () => {
    if (!window.confirm('¿Borrar todo el historial de experimentos?')) return
    try {
      await clearHistory()
    } catch (e) {
      setError(e.message) // no se recarga: borraria el aviso
      return
    }
    load()
  }

  return (
    <div>
      <p>Expórtalas para armar las tablas del informe.</p>
      <div className="row" style={{ marginBottom: 14 }}>
        <button className="btn ghost inline" style={{ flex: '0 0 auto' }} onClick={() => download('csv')}>⬇ CSV</button>
        <button className="btn ghost inline" style={{ flex: '0 0 auto' }} onClick={() => download('xlsx')}>⬇ Excel</button>
        <button className="btn ghost danger inline" style={{ flex: '0 0 auto' }} disabled={!rows.length} onClick={clear}>Borrar historial</button>
      </div>
      {error && <div className="error">{error}</div>}
      {shown.length === 0 ? <div className="empty">{rows.length ? 'Ninguna imagen coincide con la búsqueda.' : 'Aún no hay experimentos.'}</div> : (
        <div className="scroll"><table>
          <thead><tr><th>Fecha</th><th>Imagen</th><th>Tipo</th><th>Salida</th><th>Esc.</th><th>Vec.</th><th>ε<sub>s</sub></th><th>Iter.</th><th>t (s)</th><th>MSE</th><th>PSNR</th><th>SSIM</th></tr></thead>
          <tbody>{shown.map((r) => (
            <tr key={r.id}>
              <td>{r.created_at.replace('T', ' ')}</td><td>{r.image}</td><td>{r.kind}</td><td>{r.out_w}×{r.out_h}</td><td>{r.scale}×</td><td>{r.vecinos}</td>
              <td>{r.eps_s}</td><td>{r.iterations}</td><td>{fmt(r.time_s, 2)}</td><td>{fmt(r.mse)}</td><td>{fmt(r.psnr)}</td><td>{fmt(r.ssim, 4)}</td>
            </tr>
          ))}</tbody>
        </table></div>
      )}
      {more && <button className="btn ghost inline" style={{ marginTop: 12 }} onClick={() => load(rows.length)}>Ver más</button>}
    </div>
  )
}
