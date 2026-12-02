"""Metricas de calidad (MSE, PSNR, SSIM) y mapa de error."""
import numpy as np
from skimage.metrics import mean_squared_error, peak_signal_noise_ratio, structural_similarity


def to_uint8(U: np.ndarray) -> np.ndarray:
    return np.clip(np.rint(U), 0, 255).astype(np.uint8)


def evaluate(ref: np.ndarray, img: np.ndarray) -> dict:
    """MSE, PSNR (dB) y SSIM de ``img`` frente a la foto sana ``ref``."""
    if ref.ndim == 3 and ref.shape[2] == 1:
        ref, img = ref[:, :, 0], img[:, :, 0]
    a = ref.astype(np.float64)
    b = img.astype(np.float64)
    mse = float(mean_squared_error(a, b))
    psnr = float("inf") if mse == 0 else float(peak_signal_noise_ratio(ref, img, data_range=255))
    channel_axis = 2 if ref.ndim == 3 and ref.shape[2] > 1 else None
    ssim = float(structural_similarity(ref, img, data_range=255, channel_axis=channel_axis))
    return {"mse": round(mse, 4), "psnr": None if psnr == float("inf") else round(psnr, 3), "ssim": round(ssim, 5)}


def error_map(ref: np.ndarray, img: np.ndarray) -> np.ndarray:
    """Mapa de calor del error absoluto (0 = igual). Devuelve uint8 de un canal."""
    d = np.abs(ref.astype(np.float64) - img.astype(np.float64))
    if d.ndim == 3:
        d = d.mean(axis=2)
    return np.clip(d * 4, 0, 255).astype(np.uint8)
