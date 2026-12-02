import { useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { convergence } from '../api.js'
import { fmt } from '../format.js'

// Colores desde variables CSS para que el gráfico respete el tema claro/oscuro.
const COLORS = ['var(--c1)', 'var(--c2)', 'var(--c3)', 'var(--c4)']
const AXIS = { stroke: 'var(--muted)' }
const LABEL = { fill: 'var(--muted)' }

function Chart({ series, tolerances }) {
  const maxLen = Math.max(...series.map((s) => s.history.length))
  const data = Array.from({ length: maxLen }, (_, i) => {
    const row = { k: i + 1 }
    series.forEach((s) => { if (i < s.history.length) row[s.key] = Math.max(s.history[i], 1e-6) })
    return row
  })
  return (
    <div style={{ width: '100%', height: 320 }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 8, right: 16, bottom: 8, left: 0 }}>
          <CartesianGrid stroke="var(--line)" />
          <XAxis dataKey="k" {...AXIS} tick={LABEL} label={{ value: 'Iteración k', position: 'insideBottom', offset: -2, ...LABEL }} />
          <YAxis scale="log" domain={['auto', 'auto']} {...AXIS} tick={LABEL} tickFormatter={(v) => Number(v).toPrecision(1)} label={{ value: 'ε_a,máx (%)', angle: -90, position: 'insideLeft', ...LABEL }} />
          <Tooltip contentStyle={{ background: 'var(--panel)', border: '1px solid var(--line)', color: 'var(--text)' }} formatter={(v) => `${Number(v).toFixed(4)} %`} labelFormatter={(k) => `Iteración ${k}`} />
          <Legend />
          {tolerances.map((t, i) => <ReferenceLine key={t} y={t} stroke={COLORS[i % 4]} strokeDasharray="4 4" />)}
          {series.map((s, i) => <Line key={s.key} type="monotone" dataKey={s.key} name={s.name} stroke={COLORS[i % 4]} dot={false} strokeWidth={2} isAnimationActive={false} />)}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

export default function ConvergencePanel({ run }) {
  const [res, setRes] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const TOLS = [1, 0.1, 0.01]

  const go = async () => {
    setLoading(true); setError('')
    try { setRes((await convergence(run.id, TOLS)).results) } catch (e) { setError(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <h2 style={{ marginBottom: 8 }}>Error de esta ejecución</h2>
      <p>La línea punteada es la tolerancia ε<sub>s</sub> = {run.params.eps_s} %. El algoritmo se detiene cuando ε<sub>a,máx</sub> cae por debajo de ella.</p>
      <Chart series={[{ key: 'run', name: `ε_s = ${run.params.eps_s} %`, history: run.history }]} tolerances={[run.params.eps_s]} />

      <h2 style={{ margin: '28px 0 8px' }}>Comparar tolerancias 1 % · 0.1 % · 0.01 %</h2>
      <p>Ejecuta de nuevo con los mismos parámetros y tres tolerancias (las pruebas obligatorias de la guía).</p>
      <button className="btn inline" disabled={loading} onClick={go}>{loading ? <><span className="spinner" />Calculando…</> : 'Ejecutar comparación'}</button>
      {error && <div className="error" style={{ marginTop: 12 }}>{error}</div>}
      {res && (
        <>
          <div style={{ marginTop: 16 }}><Chart series={res.map((r, i) => ({ key: `t${i}`, name: `ε_s = ${r.eps_s} %`, history: r.history }))} tolerances={res.map((r) => r.eps_s)} /></div>
          <div className="scroll"><table>
            <thead><tr><th>ε<sub>s</sub> (%)</th><th>Iteraciones</th><th>Tiempo (s)</th><th>MSE</th><th>PSNR (dB)</th><th>SSIM</th></tr></thead>
            <tbody>{res.map((r) => (
              <tr key={r.eps_s}><td>{r.eps_s}</td><td>{r.iterations}{r.converged ? '' : ' (máx.)'}</td><td>{fmt(r.time, 3)}</td><td>{fmt(r.mse)}</td><td>{fmt(r.psnr)}</td><td>{fmt(r.ssim, 4)}</td></tr>
            ))}</tbody>
          </table></div>
          <div className="note">Bajar la tolerancia exige más iteraciones, pero el MSE casi no cambia: después de las primeras vueltas la imagen ya es prácticamente estable. Es un buen punto para el análisis de la sustentación.</div>
        </>
      )}
    </div>
  )
}
