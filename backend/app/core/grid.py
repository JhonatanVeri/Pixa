"""Rejilla ampliada y mascara B (Variacion 4: zoom sin pixelado).

Para un factor ``s`` la imagen pequena (M x N) se coloca en las posiciones
``[s*i, s*j]`` de una matriz (s*M x s*N). Esos pixeles quedan fijos (B = 0) y
el resto (1 - 1/s^2 de la imagen: 75 % si s = 2) son incognitas (B = 1).
"""
import numpy as np


def crop_multiple(img: np.ndarray, m: int) -> np.ndarray:
    """Recorta la imagen para que alto y ancho sean multiplos de ``m``."""
    h, w = img.shape[:2]
    return img[: h - h % m, : w - w % m]


def downsample(img_hr: np.ndarray, s: int) -> np.ndarray:
    """Imagen pequena = pixeles de las filas/columnas multiplos de ``s``.

    Asi los pixeles conocidos son exactamente los de la original y se puede
    medir el error de la reconstruccion contra la foto real.
    """
    return np.ascontiguousarray(img_hr[::s, ::s])


def build_grid(small: np.ndarray, s: int):
    """Devuelve ``(U, B)``.

    * ``U``: matriz float64 (s*M, s*N, C) con los originales en ``[s*i, s*j]``
      y, como valor inicial k = 0 de las incognitas, el vecino original mas cercano.
    * ``B``: mascara uint8 (s*M, s*N); 0 = pixel conocido, 1 = incognita.
    """
    if s < 2:
        raise ValueError("El factor de ampliacion debe ser >= 2")
    if small.ndim == 2:
        small = small[:, :, None]
    base = small.astype(np.float64)
    U = np.repeat(np.repeat(base, s, axis=0), s, axis=1)
    B = np.ones(U.shape[:2], dtype=np.uint8)
    B[::s, ::s] = 0
    return U, B


def unknown_count(B: np.ndarray) -> int:
    return int(B.sum())
