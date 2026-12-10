"""Metodos de referencia de OpenCV (solo para comparar, nunca para el resultado de GS)."""
import cv2
import numpy as np

FLAGS = {
    "nearest": cv2.INTER_NEAREST,
    "bilinear": cv2.INTER_LINEAR,
    "bicubic": cv2.INTER_CUBIC,
}


def reference_zoom(small: np.ndarray, s: int, method: str) -> np.ndarray:
    """Amplia ``small`` por un factor entero ``s`` con el metodo de OpenCV pedido.

    La salida usa la misma rejilla que Gauss-Seidel: el pixel pequeno (i, j) cae
    en (s*i, s*j). ``cv2.resize`` bilineal y bicubico alinean los centros de los
    pixeles, lo que desplaza la imagen respecto a la original y empeora sus
    metricas de forma artificial; por eso se usa ``warpAffine``.
    """
    h, w = small.shape[:2]
    size = (w * s, h * s)
    if method == "nearest":
        out = cv2.resize(small, size, interpolation=FLAGS[method])
    else:
        inversa = np.float32([[1 / s, 0, 0], [0, 1 / s, 0]])  # destino -> origen
        out = cv2.warpAffine(small, inversa, size, flags=FLAGS[method] | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REPLICATE)
    return out if out.ndim == 3 else out[:, :, None]
