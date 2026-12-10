import { imageUrl } from '../api.js'

// Original -> problema -> resultado, cada imagen con un ancho proporcional a sus pixeles.
export default function SizeCompare({ run }) {
  const [w, h] = run.info.out_size
  const [sw, sh] = run.info.small_size
  const s = run.params.scale
  const evaluar = !!run.metrics
  const items = [
    ...(evaluar ? [{ name: 'original', title: 'Original', w, h }] : []),
    { name: 'small', title: evaluar ? `Foto pequeña (1/${s})` : 'Tu foto', w: sw, h: sh },
    { name: 'gs', title: `Ampliada ${s}× con Gauss-Seidel`, w, h },
  ]

  return (
    <section className="sizes" aria-labelledby="sizes-title">
      <h2 id="sizes-title">Antes y después, a escala</h2>
      <p className="hint">Cada imagen ocupa un ancho proporcional a sus píxeles: así se ve cuánto crece.</p>
      <div className="sizes-row">
        {items.map((it, i) => (
          <figure key={it.name} style={{ flex: `${it.w} 1 0`, maxWidth: it.w }}>
            <img src={imageUrl(run.id, it.name)} width={it.w} height={it.h} alt={it.title} />
            <figcaption>
              <b>{i + 1}. {it.title}</b>
              <span className="mono">{it.w}×{it.h}</span>
            </figcaption>
          </figure>
        ))}
      </div>
    </section>
  )
}
