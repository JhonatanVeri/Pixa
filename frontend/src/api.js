// Cliente de la API FastAPI. En desarrollo el proxy de Vite redirige /api al puerto 8000;
// en produccion (Vercel) se define VITE_API_URL con la URL de Render.
const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

const NETWORK_MSG =
  'No se pudo conectar con el servidor. Si lleva un rato sin usarse, el plan gratuito puede tardar cerca de un minuto en despertar: reintenta en unos segundos.'

// Identificador anonimo de este navegador: el historial y sus fotos son solo suyos.
function newOwner() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('')
}

let owner
function ownerId() {
  if (owner) return owner
  try {
    owner = localStorage.getItem('pixa-owner')
    if (!owner) localStorage.setItem('pixa-owner', (owner = newOwner()))
  } catch {
    owner = owner || newOwner() // sin almacenamiento, dura lo que dure la pestaña
  }
  return owner
}

const send = (url, options = {}) =>
  fetch(BASE + url, { ...options, headers: { ...options.headers, 'X-Pixa-Owner': ownerId() } })

async function parse(res) {
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch {
      /* respuesta sin JSON */
    }
    if (res.status === 410) detail += ' Vuelve a ejecutar el experimento.'
    if (res.status >= 500) detail = 'Error interno del servidor. Intenta de nuevo; si persiste, avisa al equipo.'
    throw new Error(detail)
  }
  return res.json()
}

// Convierte los fallos de red en un mensaje comprensible; deja pasar las cancelaciones.
const request = (url, options) =>
  send(url, options)
    .catch((e) => {
      if (e.name === 'AbortError') throw e
      throw new Error(NETWORK_MSG)
    })
    .then(parse)

const post = (url, body) =>
  request(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

export const runZoom = (formData, signal) => request('/api/zoom', { method: 'POST', body: formData, signal })
export const refine = (id, body) => post(`/api/runs/${id}/refine`, body)
export const convergence = (id, tolerances) => post(`/api/runs/${id}/convergence`, { tolerances })
export const scales = (id, list) => post(`/api/runs/${id}/scales`, { scales: list })
export const pin = (id, pinned) => post(`/api/runs/${id}/pin`, { pinned })
export const getSamples = () => request('/api/samples')
export const getHistory = (limit, offset) => request(`/api/history?limit=${limit}&offset=${offset}`)
export const clearHistory = () => request('/api/history', { method: 'DELETE' })

export const imageUrl = (id, name) => `${BASE}/api/runs/${id}/image/${name}`
export const iterUrl = (id, k) => `${BASE}/api/runs/${id}/iter/${k}`
export const sampleUrl = (name) => `${BASE}/api/samples/${encodeURIComponent(name)}`
// La descarga pasa por fetch porque un enlace no puede enviar el identificador
export async function downloadHistory(fmt) {
  const res = await send(`/api/history/export?format=${fmt}`).catch(() => {
    throw new Error(NETWORK_MSG)
  })
  if (!res.ok) return parse(res)
  const link = document.createElement('a')
  link.href = URL.createObjectURL(await res.blob())
  link.download = `historial.${fmt}`
  link.click()
  URL.revokeObjectURL(link.href)
}
