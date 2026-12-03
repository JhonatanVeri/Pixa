"""Genera la identidad visual de Gauss Lens: logo, favicon, banner y vista previa social.

Concepto: una lupa. La mitad izquierda del lente muestra pixeles en bloques (B = 0, conocidos);
la derecha, el degrade continuo que calcula Gauss-Seidel (B = 1). Uso: python scripts/brand.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BG, PANEL, TEAL, BLUE, TEXT, MUTED = "#0a120e", "#101c16", "#34d399", "#059669", "#e8f3ee", "#94aaa0"
A, B_ = np.array([110, 231, 183]), np.array([5, 150, 105])  # verde claro -> verde esmeralda

# Geometria del simbolo en un lienzo de 64 x 64
CX, CY, R_OUT = 27, 27, 21
GX, GY, CELL = 9, 9, 9          # rejilla 4x4 de celdas de 9 px dentro del lente


def grad(t: float) -> str:
    c = (A + (B_ - A) * min(max(t, 0), 1)).astype(int)
    return "#%02x%02x%02x" % tuple(c)


def mark_inner(uid: str, with_bg: bool = False) -> str:
    """Elementos SVG del simbolo (viewBox 0 0 64 64)."""
    cells = []
    for col in range(2):                       # mitad izquierda: pixeles en bloques
        for row in range(4):
            cx, cy = GX + col * CELL + CELL / 2, GY + row * CELL + CELL / 2
            t = ((cx - GX) + (cy - GY)) / (8 * CELL) + (0.16 if (row + col) % 2 else -0.10)
            cells.append(f'<rect x="{GX + col * CELL + .6}" y="{GY + row * CELL + .6}" width="{CELL - 1.2}" height="{CELL - 1.2}" rx="1.2" fill="{grad(t)}"/>')
    bg = f'<rect width="64" height="64" rx="14" fill="{BG}"/>' if with_bg else ""
    return (
        f'<defs><linearGradient id="g{uid}" gradientUnits="userSpaceOnUse" x1="{GX}" y1="{GY}" x2="{GX + 4 * CELL}" y2="{GY + 4 * CELL}">'
        f'<stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        f'<clipPath id="c{uid}"><circle cx="{CX}" cy="{CY}" r="{R_OUT - 2}"/></clipPath></defs>{bg}'
        f'<g clip-path="url(#c{uid})">{"".join(cells)}'
        f'<rect x="{GX + 2 * CELL - .6}" y="{GY}" width="{2 * CELL + .6}" height="{4 * CELL}" fill="url(#g{uid})"/></g>'
        f'<circle cx="{CX}" cy="{CY}" r="{R_OUT}" fill="none" stroke="{TEAL}" stroke-width="4"/>'
        f'<line x1="42.5" y1="42.5" x2="57" y2="57" stroke="{TEAL}" stroke-width="6" stroke-linecap="round"/>'
    )


def svg(w, h, body, vb=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{body}</svg>\n'


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def jsx_logo() -> str:
    inner = (mark_inner("h")
             .replace("stroke-width", "strokeWidth").replace("stroke-linecap", "strokeLinecap")
             .replace("stop-color", "stopColor").replace("clip-path", "clipPath")
             .replace("gradientUnits", "gradientUnits"))
    return (
        "// Generado por scripts/brand.py: simbolo de Gauss Lens.\n"
        "export default function Logo({ size = 36 }) {\n"
        "  return (\n"
        f'    <svg width={{size}} height={{size}} viewBox="0 0 64 64" role="img" aria-label="Gauss Lens">\n      {inner}\n    </svg>\n'
        "  )\n}\n"
    )


def wordmark(x, y, size, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="{size}" font-weight="700" fill="{TEXT}" text-anchor="{anchor}">Gauss '
            f'<tspan fill="{TEAL}">Lens</tspan></text>')


# ---- PNG (vista previa social) con Pillow -------------------------------------------------
def png_mark(size: int) -> Image.Image:
    k = size / 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([(CX - R_OUT + 2) * k, (CY - R_OUT + 2) * k, (CX + R_OUT - 2) * k, (CY + R_OUT - 2) * k], fill=255)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for col in range(2):
        for row in range(4):
            cx, cy = GX + col * CELL + CELL / 2, GY + row * CELL + CELL / 2
            t = ((cx - GX) + (cy - GY)) / (8 * CELL) + (0.16 if (row + col) % 2 else -0.10)
            x0, y0 = (GX + col * CELL + .6) * k, (GY + row * CELL + .6) * k
            d.rounded_rectangle([x0, y0, x0 + (CELL - 1.2) * k, y0 + (CELL - 1.2) * k], radius=1.2 * k, fill=grad(t))
    ys, xs = np.mgrid[0:size, 0:size]
    t = ((xs / k - GX) + (ys / k - GY)) / (8 * CELL)
    arr = (A + (B_ - A) * np.clip(t, 0, 1)[..., None]).astype(np.uint8)
    smooth = Image.fromarray(np.dstack([arr, np.full((size, size), 255, np.uint8)]), "RGBA")
    region = Image.new("L", (size, size), 0)
    ImageDraw.Draw(region).rectangle([(GX + 2 * CELL - .6) * k, GY * k, (GX + 4 * CELL) * k, (GY + 4 * CELL) * k], fill=255)
    layer.paste(smooth, (0, 0), region)
    img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([(CX - R_OUT) * k, (CY - R_OUT) * k, (CX + R_OUT) * k, (CY + R_OUT) * k], outline=TEAL, width=max(1, round(4 * k)))
    d.line([42.5 * k, 42.5 * k, 57 * k, 57 * k], fill=TEAL, width=round(6 * k))
    for px, py in ((42.5, 42.5), (57, 57)):
        d.ellipse([(px - 3) * k, (py - 3) * k, (px + 3) * k, (py + 3) * k], fill=TEAL)
    return img


def social_png(path: Path):
    W, H = 1280, 640
    ys, xs = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xs - 330) / 520) ** 2 + ((ys - 320) / 360) ** 2))[..., None]
    base = np.array([14, 17, 22]) * (1 - glow * .55) + np.array([20, 70, 80]) * glow * .55
    img = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")
    img.alpha_composite(png_mark(400), (130, 120))
    d = ImageDraw.Draw(img)
    bold, reg = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 112), ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 36)
    mono = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 28)
    d.text((580, 190), "Gauss ", font=bold, fill=TEXT)
    d.text((580 + d.textlength("Gauss ", font=bold), 190), "Lens", font=bold, fill=TEAL)
    d.text((584, 335), "Zoom sin pixelado con Gauss-Seidel", font=reg, fill=TEXT)
    d.text((584, 392), "Algoritmos Numéricos para Ingeniería", font=reg, fill=MUTED)
    d.text((584, 436), "Universidad de Pamplona · Grupo 4", font=reg, fill=MUTED)
    d.text((584, 520), "u[i,j] = (arriba + abajo + izq + der) / 4", font=mono, fill=TEAL)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path)


if __name__ == "__main__":
    brand = ROOT / "docs" / "brand"
    write(ROOT / "frontend" / "public" / "favicon.svg", svg(64, 64, mark_inner("f", with_bg=True)))
    write(brand / "logo-mark.svg", svg(64, 64, mark_inner("m")))
    write(brand / "logo.svg", svg(360, 80, f'<g transform="translate(6 8) scale(1)">{mark_inner("l")}</g>' + wordmark(84, 53, 44), "0 0 360 80"))
    write(brand / "banner.svg", svg(1280, 300,
          f'<rect width="1280" height="300" fill="{BG}"/><g transform="translate(90 60) scale(2.9)">{mark_inner("b")}</g>'
          + wordmark(330, 150, 86)
          + f'<text x="334" y="205" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="28" fill="{TEXT}">Zoom sin pixelado con Gauss-Seidel</text>'
          + f'<text x="334" y="245" font-family="Inter, Segoe UI, Arial, sans-serif" font-size="22" fill="{MUTED}">Algoritmos Numéricos para Ingeniería · Universidad de Pamplona</text>'))
    write(ROOT / "frontend" / "src" / "components" / "Logo.jsx", jsx_logo())
    social_png(brand / "social-preview.png")
    print("Identidad generada en", brand)
