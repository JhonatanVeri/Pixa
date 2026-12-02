import { useRef, useState } from 'react'

// Comparador antes/despues: arrastra la linea para revelar una imagen sobre la otra.
export default function CompareSlider({ left, right, leftLabel, rightLabel }) {
  const box = useRef(null)
  const [pos, setPos] = useState(50)

  const move = (clientX) => {
    const r = box.current.getBoundingClientRect()
    setPos(Math.min(100, Math.max(0, ((clientX - r.left) / r.width) * 100)))
  }

  return (
    <div
      className="compare"
      ref={box}
      role="slider"
      aria-label={`Comparar ${leftLabel} y ${rightLabel}`}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(pos)}
      tabIndex={0}
      onPointerDown={(e) => { e.currentTarget.setPointerCapture(e.pointerId); move(e.clientX) }}
      onPointerMove={(e) => e.buttons && move(e.clientX)}
      onKeyDown={(e) => {
        if (e.key === 'ArrowLeft') setPos((p) => Math.max(0, p - 5))
        if (e.key === 'ArrowRight') setPos((p) => Math.min(100, p + 5))
      }}
    >
      <img src={right} alt={rightLabel} draggable={false} />
      <div className="top" style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }}>
        <img src={left} alt={leftLabel} draggable={false} />
      </div>
      <div className="handle" style={{ left: `${pos}%` }} />
      <span className="tag l">{leftLabel}</span>
      <span className="tag r">{rightLabel}</span>
    </div>
  )
}
