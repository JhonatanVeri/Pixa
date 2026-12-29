"""Lectura y codificacion de imagenes."""
import io
import os

import cv2
import numpy as np
from PIL import Image

MAX_SIDE = int(os.environ.get("MAX_SIDE", 600))   # lado maximo de la foto de entrada (Render gratis: 512 MB)
MAX_IN_PIXELS = 25_000_000  # se comprueba antes de descomprimir: un PNG pequeno puede pedir gigas
MAX_OUT_PIXELS = 1_500_000  # con mas, el pico de memoria pasa de los 512 MB de Render


def decode(data: bytes) -> np.ndarray:
    """Bytes -> RGB uint8 (H, W, 3)."""
    try:
        with Image.open(io.BytesIO(data)) as img:  # solo lee la cabecera
            ancho, alto = img.size
    except Image.DecompressionBombError:
        ancho, alto = MAX_IN_PIXELS + 1, 1
    except Exception:
        raise ValueError("No se pudo leer la imagen (usa PNG o JPG)") from None
    if ancho * alto > MAX_IN_PIXELS:
        raise ValueError(f"La imagen tiene demasiados pixeles (maximo {MAX_IN_PIXELS // 1_000_000} megapixeles)")
    arr = np.frombuffer(data, np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError("No se pudo leer la imagen (usa PNG o JPG)")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def limit_side(rgb: np.ndarray, max_side: int = MAX_SIDE) -> np.ndarray:
    h, w = rgb.shape[:2]
    m = max(h, w)
    if m <= max_side:
        return rgb
    f = max_side / m
    return cv2.resize(rgb, (max(1, int(w * f)), max(1, int(h * f))), interpolation=cv2.INTER_AREA)


def to_gray(rgb: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)[:, :, None]


def encode(arr: np.ndarray, fmt: str = "png", quality: int = 88) -> bytes:
    """Codifica (H, W) / (H, W, 1) / (H, W, 3 RGB) a PNG o JPG."""
    if arr.ndim == 3 and arr.shape[2] == 3:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    elif arr.ndim == 3:
        arr = arr[:, :, 0]
    if fmt == "jpg":
        ok, buf = cv2.imencode(".jpg", arr, [cv2.IMWRITE_JPEG_QUALITY, quality])
    else:
        ok, buf = cv2.imencode(".png", arr)
    if not ok:
        raise ValueError("No se pudo codificar la imagen")
    return buf.tobytes()
