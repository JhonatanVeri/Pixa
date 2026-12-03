"""Genera los recursos del logo de Pixa a partir de docs/brand/pixa-original.png.

Quita el fondo negro (transparencia), separa el simbolo de la palabra y crea:
  frontend/public/pixa-logo.png       logo completo para fondo claro
  frontend/public/pixa-logo-dark.png  logo completo con letras claras (fondo oscuro)
  frontend/public/pixa-mark.png       solo el simbolo
  frontend/public/favicon.png         icono 64x64
  docs/brand/banner.png, social-preview.png
Uso:  python scripts/make_logo_assets.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/brand/pixa-original.png"
PUB = ROOT / "frontend/public"
BRAND = ROOT / "docs/brand"
SPLIT_Y = 648  # el simbolo termina arriba de esta fila; la palabra empieza debajo
TEXT_LIGHT = (232, 243, 238)
BG = (10, 51, 38)


def transparent(img: Image.Image) -> np.ndarray:
    a = np.array(img.convert("RGB")).astype(float)
    alpha = np.clip(a.max(axis=2) / 40.0, 0, 1)
    rgb = np.clip(a / np.maximum(alpha[..., None], 1e-3), 0, 255)
    return np.dstack([rgb, alpha * 255]).astype(np.uint8)


def trim(arr: np.ndarray, pad: int = 8) -> Image.Image:
    im = Image.fromarray(arr, "RGBA")
    l, t, r, b = im.getbbox()
    return im.crop((max(l - pad, 0), max(t - pad, 0), r + pad, b + pad))


def fit(im: Image.Image, width: int) -> Image.Image:
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def main() -> None:
    arr = transparent(Image.open(SRC))
    full = trim(arr)
    fit(full, 900).save(PUB / "pixa-logo.png", optimize=True)

    dark = arr.copy()
    text = dark[SPLIT_Y:]
    text[..., :3] = TEXT_LIGHT  # color plano; el alfa conserva la forma
    dark_full = trim(dark)
    fit(dark_full, 900).save(PUB / "pixa-logo-dark.png", optimize=True)

    mark_arr = arr.copy()
    mark_arr[SPLIT_Y:, :, 3] = 0
    mark = trim(mark_arr)
    fit(mark, 600).save(PUB / "pixa-mark.png", optimize=True)

    side = max(mark.size)
    icon = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    icon.paste(mark, ((side - mark.width) // 2, (side - mark.height) // 2), mark)
    icon.resize((64, 64), Image.LANCZOS).save(PUB / "favicon.png", optimize=True)

    for name, size in (("banner.png", (1600, 400)), ("social-preview.png", (1280, 640))):
        canvas = Image.new("RGBA", size, BG + (255,))
        h = int(size[1] * 0.78)
        lg = dark_full.resize((round(dark_full.width * h / dark_full.height), h), Image.LANCZOS)
        canvas.paste(lg, ((size[0] - lg.width) // 2, (size[1] - lg.height) // 2), lg)
        canvas.convert("RGB").save(BRAND / name, optimize=True)
    print("Logo de Pixa generado.")


if __name__ == "__main__":
    main()
