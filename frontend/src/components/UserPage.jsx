import { useState } from 'react'
import { fileToAvatar } from '../useProfile.js'
import Avatar from './Avatar.jsx'

const MAX_MB = 5

export default function UserPage({ profile, setProfile }) {
  const [error, setError] = useState('')

  const onFile = async (e) => {
    const f = e.target.files[0]
    e.target.value = ''
    if (!f) return
    if (!/^image\/(png|jpeg|webp)$/.test(f.type)) return setError('Usa una imagen PNG, JPG o WEBP.')
    if (f.size > MAX_MB * 1024 * 1024) return setError(`La foto pesa más de ${MAX_MB} MB.`)
    try {
      setProfile((p) => ({ ...p, photo: '' }))
      const photo = await fileToAvatar(f)
      setProfile((p) => ({ ...p, photo }))
      setError('')
    } catch (err) { setError(err.message) }
  }

  return (
    <div className="card userpage">
      <div className="user-head">
        <Avatar profile={profile} size={96} />
        <div>
          <h2>{profile.name || 'Tu perfil'}</h2>
          <p className="hint">Personaliza cómo te ves en Pixa.</p>
        </div>
      </div>

      <div className="field">
        <label htmlFor="uname">Nombre</label>
        <input id="uname" type="text" maxLength={40} placeholder="Tu nombre" value={profile.name} onChange={(e) => setProfile((p) => ({ ...p, name: e.target.value }))} />
      </div>

      <div className="field">
        <span className="lbl">Foto de perfil</span>
        <div className="btn-row" style={{ marginTop: 0 }}>
          <label className="btn ghost" style={{ cursor: 'pointer' }}>
            {profile.photo ? 'Cambiar foto' : 'Subir foto'}
            <input type="file" accept="image/png,image/jpeg,image/webp" className="sr-only" onChange={onFile} />
          </label>
          {profile.photo && <button className="btn ghost danger" onClick={() => setProfile((p) => ({ ...p, photo: '' }))}>Quitar foto</button>}
        </div>
        <p className="hint warn" role="alert" style={{ margin: 0 }}>{error}</p>
        <span className="hint">PNG, JPG o WEBP, máx. {MAX_MB} MB. Se recorta en cuadrado.</span>
      </div>

      <p className="note"><b>Privacidad:</b> tu foto y tu nombre se guardan solo en este navegador. No se envían al servidor ni a nadie más.</p>
    </div>
  )
}
