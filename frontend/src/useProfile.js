import { useEffect, useState } from 'react'

const KEY = 'pixa-profile'
const load = () => {
  try { return { name: '', photo: '', ...JSON.parse(localStorage.getItem(KEY) || '{}') } } catch { return { name: '', photo: '' } }
}

// Perfil local: la foto y el nombre se guardan solo en este navegador (nunca se envian al servidor).
export default function useProfile() {
  const [profile, setProfile] = useState(load)
  useEffect(() => {
    try { localStorage.setItem(KEY, JSON.stringify(profile)) } catch { /* almacenamiento lleno o bloqueado */ }
  }, [profile])
  return [profile, setProfile]
}

// Recorta al centro y reduce a 256 px para que la foto pese poco en localStorage.
export function fileToAvatar(file, size = 256) {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file)
    const img = new Image()
    img.onload = () => {
      const s = Math.min(img.width, img.height)
      const c = document.createElement('canvas')
      c.width = c.height = size
      c.getContext('2d').drawImage(img, (img.width - s) / 2, (img.height - s) / 2, s, s, 0, 0, size, size)
      URL.revokeObjectURL(url)
      resolve(c.toDataURL('image/jpeg', 0.85))
    }
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('No se pudo leer la imagen.')) }
    img.src = url
  })
}
