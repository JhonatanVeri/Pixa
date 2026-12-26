import { useEffect } from 'react'

// Aviso de resultado: baja desde arriba, dibuja el check y se retira solo.
export default function Toast({ message, success, onClose }) {
  useEffect(() => {
    if (!message) return
    const t = setTimeout(onClose, 5000)
    return () => clearTimeout(t)
  }, [message])

  return (
    <div className="toast-zone" role="status">
      {message && (
        <div className="toast" key={message}>
          {success && (
            <svg className="draw-check" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="10" pathLength="1" />
              <path d="M7 12.5l3.2 3.2L17 9" pathLength="1" />
            </svg>
          )}
          <span>{message}</span>
        </div>
      )}
    </div>
  )
}
