import { useEffect, useState } from 'react'

const KEY = 'gausslens-theme'
const media = () => window.matchMedia('(prefers-color-scheme: dark)')

// pref: 'light' | 'dark' | 'system'. Resuelve a data-theme en <html> (el script de index.html evita el parpadeo).
export default function useTheme() {
  const [pref, setPref] = useState(() => localStorage.getItem(KEY) || 'system')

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
    localStorage.setItem(KEY, value)
    setPref(value)
  }
  return [pref, choose]
}
