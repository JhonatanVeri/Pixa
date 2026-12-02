"""Rol 4: MSE, PSNR (scikit-image) y zooms de referencia."""
import numpy as np
import cv2
from skimage.metrics import mean_squared_error, peak_signal_noise_ratio


def a_uint8(U):
    return np.clip(U, 0, 255).astype(np.uint8)


def mse(a, b):
    return float(mean_squared_error(a.astype(np.float64), b.astype(np.float64)))


def psnr(a, b):
    return float(peak_signal_noise_ratio(a, b, data_range=255))


def zoom_referencia(img_pequena, metodo="nearest"):
    h, w = img_pequena.shape[:2]
    flag = {"nearest": cv2.INTER_NEAREST, "bilinear": cv2.INTER_LINEAR, "bicubic": cv2.INTER_CUBIC}[metodo]
    return cv2.resize(img_pequena, (2 * w, 2 * h), interpolation=flag)
