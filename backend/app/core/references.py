"""Metodos de referencia de OpenCV (solo para comparar, nunca para el resultado de GS)."""
import cv2
import numpy as np

FLAGS = {
    "nearest": cv2.INTER_NEAREST,
    "bilinear": cv2.INTER_LINEAR,
    "bicubic": cv2.INTER_CUBIC,
}


def reference_zoom(small: np.ndarray, s: int, method: str) -> np.ndarray:
    """Amplia ``small`` por un factor entero ``s`` con el metodo de OpenCV pedido."""
    h, w = small.shape[:2]
    out = cv2.resize(small, (w * s, h * s), interpolation=FLAGS[method])
    return out if out.ndim == 3 else out[:, :, None]
