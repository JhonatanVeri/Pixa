"""Genera docs/arquitectura.svg: diagrama de arquitectura de alto nivel de Pixa.

Se dibuja con codigo para que cada texto y cada flecha sean exactos y se pueda
regenerar al cambiar la arquitectura.   Uso:  python scripts/make_architecture.py
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/arquitectura.svg"
LOGO = ROOT / "frontend/public/pixa-logo.png"

W, H = 1650, 1000
DARK, GREEN, MINT, PALE, LINE, MUTED = "#0A3326", "#0B7A52", "#34D399", "#DCF3E8", "#BFE3D2", "#4A6358"
parts: list[str] = []


def add(s: str) -> None:
    parts.append(s)


def rect(x, y, w, h, r=18, fill="#fff", stroke=LINE, sw=1.5, shadow=False):
    f = ' filter="url(#sh)"' if shadow else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{f}/>')


def text(x, y, s, size=15, weight=400, fill=DARK, anchor="start"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def pill(x, y, w, s, fill=PALE, color=GREEN):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{fill}" stroke="{LINE}"/>')
    text(x + w / 2, y + 18, s, 13, 600, color, "middle")


def zone(x, y, w, h, title):
    rect(x, y, w, h, 28, fill="#F4FBF7", stroke=LINE)
    add(f'<rect x="{x + 16}" y="{y + 14}" width="{len(title) * 11 + 34}" height="38" rx="19" fill="{DARK}"/>')
    text(x + 33, y + 39, title, 17, 700, "#fff")


def card(x, y, w, h, title, lines, tag=None, tag_w=0):
    rect(x, y, w, h, 16, shadow=True)
    text(x + 18, y + 30, title, 19, 700)
    if tag:
        pill(x + w - tag_w - 14, y + 12, tag_w, tag)
    for i, ln in enumerate(lines):
        add(f'<circle cx="{x + 24}" cy="{y + 54 + i * 21 - 5}" r="3" fill="{MINT}"/>')
        text(x + 36, y + 54 + i * 21, ln, 13.5, 400, MUTED)


def arrow(d, dashed=False, label=None, lx=0, ly=0, lw=0):
    cls = "auto" if dashed else "req"
    add(f'<path d="{d}" class="{cls}" fill="none" marker-end="url(#{"ad" if dashed else "ar"})"/>')
    if label:
        add(f'<rect x="{lx - lw / 2}" y="{ly - 12}" width="{lw}" height="22" rx="11" fill="#fff" stroke="{LINE}"/>')
        text(lx, ly + 4, label, 12, 600, GREEN, "middle")


# ---------------------------------------------------------------- fondo y cabecera
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Inter, Segoe UI, Arial, sans-serif">')
add(f'''<defs>
<filter id="sh" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0B7A52" flood-opacity="0.12"/></filter>
<marker id="ar" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GREEN}"/></marker>
<marker id="ad" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#EAF7F0"/></linearGradient>
<style>.req{{stroke:{GREEN};stroke-width:2.6}} .auto{{stroke:{MUTED};stroke-width:2.2;stroke-dasharray:7 6}}</style>
</defs>''')
add(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
if LOGO.exists():
    b64 = base64.b64encode(LOGO.read_bytes()).decode()
    add(f'<image x="40" y="22" width="100" height="82" href="data:image/png;base64,{b64}"/>')
add(f'<line x1="170" y1="30" x2="170" y2="96" stroke="{LINE}" stroke-width="2"/>')
text(195, 64, "Arquitectura de alto nivel", 34, 700)
text(195, 92, "Ampliación de imágenes 2× · Gauss-Seidel iterativo · evaluación de calidad", 16, 400, MUTED)

# ---------------------------------------------------------------- zonas
zone(40, 130, 200, 570, "01 · CLIENTE")
zone(260, 130, 310, 570, "02 · VERCEL")
zone(590, 130, 500, 570, "03 · RENDER")
zone(1110, 130, 450, 570, "04 · DATOS")
zone(40, 730, 1520, 205, "05 · GITHUB / CI-CD")

# ---------------------------------------------------------------- cliente
rect(60, 330, 160, 130, 16, shadow=True)
add(f'<circle cx="140" cy="372" r="20" fill="{PALE}"/><circle cx="140" cy="366" r="7" fill="{GREEN}"/><path d="M127,386 q13,-14 26,0" fill="{GREEN}"/>')
text(140, 422, "Usuario /", 18, 700, DARK, "middle")
text(140, 444, "Navegador", 18, 700, DARK, "middle")

# ---------------------------------------------------------------- vercel
card(280, 190, 270, 480, "Vercel · CDN", [], None)
text(298, 244, "Frontend", 17, 700, GREEN)
pill(298, 254, 80, "React 18")
pill(386, 254, 60, "Vite")
for i, ln in enumerate([
    "Pantallas:", "Inicio · Resultados", "Comparador · Iteraciones", "Convergencia · Escalas",
    "Refinamiento · Historial", "Teoría · Configuración", "Usuario",
]):
    text(298, 316 + i * 21, ln, 13.5, 600 if i == 0 else 400, DARK if i == 0 else MUTED)
for i, ln in enumerate(["Modo claro / oscuro", "Perfil y foto: solo en el", "localStorage del navegador"]):
    text(298, 490 + i * 21, ln, 13.5, 400, MUTED)
pill(298, 566, 150, "VITE_API_URL")
text(298, 630, "Despliegue automático", 13, 400, MUTED)
text(298, 648, "desde la rama main", 13, 400, MUTED)

# ---------------------------------------------------------------- render
card(610, 190, 460, 140, "Backend · FastAPI", [
    "API REST (routes):",
    "/api/zoom · /runs · /convergence · /scales",
    "/api/refine · /history · /health · /samples",
    "HTTPS · CORS solo para el dominio de Vercel",
], "Python 3.12 · Uvicorn", 170)
card(610, 350, 460, 170, "Núcleo numérico (core)", [
    "Rejilla y máscara B",
    "Solver Gauss-Seidel (Numba), desde cero",
    "Métricas: MSE · PSNR · SSIM (scikit-image)",
    "Referencias OpenCV: más cercano · bilineal",
    "· bicúbica (solo para comparar)",
])
card(610, 540, 460, 140, "Servicios", [
    "Ejecución de experimentos · historial (SQLAlchemy)",
    "Almacenamiento: Cloudinary o disco local",
    "Política de limpieza · tope 500 MB",
])
arrow("M840,330 L840,350")
arrow("M840,520 L840,540")

# ---------------------------------------------------------------- datos
card(1130, 190, 410, 190, "Neon · Base de datos", [
    "PostgreSQL en Neon", "Historial · parámetros · métricas", "Fechas de expiración", "Local: SQLite",
])
pill(1388, 300, 140, "DATABASE_URL")
card(1130, 410, 410, 260, "Cloudinary · Imágenes", [
    "Foto fuente · resultado", "Capturas de iteraciones", "Local: disco",
    "Las capturas llegan al navegador",
    "por redirección HTTP 307",
])
pill(1388, 566, 140, "CLOUDINARY_URL")

# ---------------------------------------------------------------- fila CI/CD
card(60, 790, 300, 120, "GitHub", ["JhonatanVeri/Pixa", "Rama main · pull requests"])
card(400, 790, 300, 120, "ci.yml", ["Pull requests: ruff · pytest", "Build del frontend · commitlint"])
card(740, 790, 320, 120, "warmup.yml", ["Ping de calentamiento a Render", "Antes de una demostración"])
card(1130, 790, 410, 120, "cleanup.yml", [
    "Cada hora y diario", "Fotos 24 h · capturas 2 h · métricas 90 días", "Tope de almacenamiento: 500 MB",
])

# ---------------------------------------------------------------- flechas: peticiones y datos (solidas)
arrow("M220,395 L280,395", label="HTTPS", lx=250, ly=372, lw=58)
arrow("M550,260 L610,260", label="API REST", lx=580, ly=240, lw=74)
arrow("M1070,600 L1100,600 L1100,285 L1130,285", label="PostgreSQL", lx=1100, ly=470, lw=88)
arrow("M1070,640 L1130,640", label="Archivos", lx=1100, ly=660, lw=70)
arrow("M1335,670 L1335,712 L140,712 L140,460", label="HTTP 307: capturas", lx=760, ly=712, lw=150)

# ---------------------------------------------------------------- flechas: automatizacion (punteadas)
arrow("M360,850 L400,850", dashed=True, label="PR", lx=380, ly=830, lw=34)
arrow("M325,790 L325,670", dashed=True, label="push a main", lx=325, ly=732, lw=92)
arrow("M345,790 L345,766 L680,766 L680,680", dashed=True, label="push a main", lx=520, ly=766, lw=92)
arrow("M900,790 L900,680", dashed=True, label="ping", lx=900, ly=735, lw=48)
arrow("M1250,790 L1250,670", dashed=True, label="borra", lx=1250, ly=735, lw=56)
arrow("M1480,790 L1480,760 L1585,760 L1585,250 L1540,250", dashed=True, label="borra", lx=1585, ly=500, lw=56)

# ---------------------------------------------------------------- leyenda
add(f'<path d="M60,970 L130,970" class="req" marker-end="url(#ar)"/>')
text(140, 975, "Peticiones y datos", 13, 400, MUTED)
add(f'<path d="M330,970 L400,970" class="auto" marker-end="url(#ad)"/>')
text(410, 975, "Automatización: CI/CD, despliegue, limpieza", 13, 400, MUTED)
text(1600, 975, "Pixa · README", 13, 400, MUTED, "end")
add("</svg>")

OUT.write_text("\n".join(parts), encoding="utf-8")
print(f"Diagrama generado en {OUT}")
