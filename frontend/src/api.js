// Cliente de la API FastAPI. En desarrollo el proxy de Vite redirige /api al puerto 8000;
// en produccion (Vercel) se define VITE_API_URL con la URL de Render.
const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

async function parse(res) {
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
    } catch {
      /* respuesta sin JSON */
    }
    throw new Error(detail)
  }
  return res.json()
}

const post = (url, body) =>
  fetch(BASE + url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(parse)

export const runZoom = (formData) => fetch(BASE + '/api/zoom', { method: 'POST', body: formData }).then(parse)
export const refine = (id, body) => post(`/api/runs/${id}/refine`, body)
export const convergence = (id, tolerances) => post(`/api/runs/${id}/convergence`, { tolerances })
export const scales = (id, list) => post(`/api/runs/${id}/scales`, { scales: list })
export const pin = (id, pinned) => post(`/api/runs/${id}/pin`, { pinned })
export const getSamples = () => fetch(BASE + '/api/samples').then(parse)
export const getHistory = () => fetch(BASE + '/api/history').then(parse)
export const clearHistory = () => fetch(BASE + '/api/history', { method: 'DELETE' }).then(parse)

export const imageUrl = (id, name) => `${BASE}/api/runs/${id}/image/${name}`
export const iterUrl = (id, k) => `${BASE}/api/runs/${id}/iter/${k}`
export const sampleUrl = (name) => `${BASE}/api/samples/${encodeURIComponent(name)}`
export const exportUrl = (fmt) => `${BASE}/api/history/export?format=${fmt}`
