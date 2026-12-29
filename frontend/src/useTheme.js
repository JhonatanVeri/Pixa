import { useEffect, useState } from 'react'

const KEY = 'pixa-theme'
const media = () => window.matchMedia('(prefers-color-scheme: dark)')

// pref: 'light' | 'dark' | 'system'. Resuelve a data-theme en <html> (el script de index.html evita el parpadeo).
export default function useTheme() {
  const [pref, setPref] = useState(() => {
    try {
      return localStorage.getItem(KEY) || 'system'
    } catch {
      return 'system' // almacenamiento bloqueado
    }
  })

  useEffect(() => {
    const apply = () => {
      const resolved = pref === 'system' ? (media().matches ? 'dark' : 'light') : pref
      document.documentElement.dataset.theme = resolved
    }
    apply()
    if (pref === 'system') {
      const m = media()
      m.addEventListener('change', apply)
      return () => m.removeEventListener('change', apply)
    }
  }, [pref])

  const choose = (value) => {
    try {
      localStorage.setItem(KEY, value)
    } catch {
      /* sin almacenamiento, el tema dura lo que dure la pestaña */
    }
    setPref(value)
  }
  return [pref, choose]
}
