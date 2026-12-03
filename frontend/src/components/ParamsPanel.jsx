const TOLS = [1, 0.1, 0.01, 0.001]

export default function ParamsPanel({ params, setParams, defaults, loading }) {
  const set = (k, v) => setParams((p) => ({ ...p, [k]: v }))
  const tolIndex = Math.max(0, TOLS.indexOf(params.eps_s))
  const heavy = params.eps_s <= 0.001 && params.max_iter > 5000
  const changed = JSON.stringify(params) !== JSON.stringify(defaults)

  return (
    <div className="settings">
      <section className="card">
        <h3>Modo y escala</h3>
        <div className="field" style={{ marginTop: 12 }}>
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
        <h3>Gauss-Seidel</h3>
        <div className="field" style={{ marginTop: 12 }}>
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
        <button className="btn ghost inline" disabled={!changed || loading} onClick={() => setParams(defaults)} title="Volver a los valores por defecto">Restablecer valores</button>
      </section>
    </div>
  )
}
