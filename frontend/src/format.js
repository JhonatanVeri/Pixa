export const fmt = (n, d = 2) => (n === null || n === undefined || Number.isNaN(n) ? '—' : Number(n).toFixed(d))

export const METHOD_LABELS = {
  original: 'Original (referencia)',
  small: 'Foto pequeña',
  nearest: 'Vecino más cercano (pixelado)',
  bilinear: 'Bilineal',
  bicubic: 'Bicúbica',
  gs: 'Gauss-Seidel',
  error_gs: 'Mapa de error · Gauss-Seidel',
  error_nearest: 'Mapa de error · Pixelado',
  mask: 'Máscara B',
}

export const SHORT_LABELS = { nearest: 'Pixelado', bilinear: 'Bilineal', bicubic: 'Bicúbica', gs: 'Gauss-Seidel' }
