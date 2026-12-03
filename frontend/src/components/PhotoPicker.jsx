import { useEffect, useState } from 'react'
import { getSamples, sampleUrl } from '../api.js'
import { ImagePlusIcon, UploadIcon } from './Icons.jsx'

const MAX_MB = 15

export default function PhotoPicker({ file, setFile, sample, setSample }) {
  const [samples, setSamples] = useState([])
  const [preview, setPreview] = useState(null)
  const [over, setOver] = useState(false)
  const [fileError, setFileError] = useState('')

  useEffect(() => { getSamples().then(setSamples).catch(() => {}) }, [])
  useEffect(() => {
    if (file) {
      const url = URL.createObjectURL(file)
      setPreview(url)
      return () => URL.revokeObjectURL(url)
    }
    setPreview(sample ? sampleUrl(sample) : null)
  }, [file, sample])

  // Prevención de errores: se valida el archivo antes de enviarlo.
  const pick = (f) => {
    if (!f) return
    if (!/^image\/(png|jpeg)$/.test(f.type)) return setFileError('Formato no admitido: usa una imagen PNG o JPG.')
    if (f.size > MAX_MB * 1024 * 1024) return setFileError(`La imagen pesa más de ${MAX_MB} MB.`)
    setFileError('')
    setFile(f)
    setSample('')
  }

  return (
    <div>
      <label
        className={`drop ${over ? 'on' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setOver(true) }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files[0]) }}
      >
        {preview ? <img src={preview} alt="Vista previa de la foto elegida" /> : <ImagePlusIcon />}
        <strong>{file ? file.name : sample ? sample : 'Arrastra una imagen o haz clic'}</strong>
        <small>PNG, JPG, máx. {MAX_MB} MB</small>
        <span className="pick"><UploadIcon /> Seleccionar archivo</span>
        <input type="file" accept="image/png,image/jpeg" className="sr-only" onChange={(e) => pick(e.target.files[0])} aria-describedby="file-error" />
      </label>
      <p id="file-error" className="hint warn" role="alert" style={{ margin: '6px 0 0' }}>{fileError}</p>
      {samples.length > 0 && (
        <div className="samples" role="group" aria-label="Imágenes de ejemplo">
          <span className="hint">¿Sin foto a mano? Prueba una de ejemplo:</span>
          {samples.map((s) => (
            <button key={s} className="chip" aria-pressed={sample === s && !file} onClick={() => { setSample(s); setFile(null); setFileError('') }}>
              {s.replace(/\.[^.]+$/, '')}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
