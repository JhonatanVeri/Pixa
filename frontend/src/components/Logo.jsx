// Logo de Pixa. `variant="dark"` usa letras claras (para fondos oscuros).
export default function Logo({ variant = 'light', width = 150, mark = false }) {
  const src = mark ? '/pixa-mark.png' : variant === 'dark' ? '/pixa-logo-dark.png' : '/pixa-logo.png'
  return <img src={src} width={width} alt="Pixa" style={{ height: 'auto', display: 'block' }} />
}
