"""Rol 1: entrada de imagen, conversion a float64 y creacion de la rejilla 2x con su mascara B."""
import numpy as np
import cv2


def cargar_imagen(fuente):
    """Carga una imagen (ruta o bytes) y la devuelve como RGB uint8 (M, N, 3)."""
    if isinstance(fuente, (bytes, bytearray)):
        data = np.frombuffer(fuente, np.uint8)
        bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    else:
        data = np.fromfile(str(fuente), np.uint8)  # soporta rutas con tildes en Windows
        bgr = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ValueError("No se pudo leer la imagen")
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def reducir_a_mitad(img_hr):
    """Imagen pequena = pixeles de filas/columnas pares de la original.
    Asi los pixeles 'conocidos' son exactamente los de la original (comparacion justa)."""
    M, N = img_hr.shape[:2]
    return img_hr[0:M - M % 2:2, 0:N - N % 2:2].copy()


def crear_rejilla_zoom(img_pequena):
    """Crea U (2M x 2N x 3, float64) y la mascara B (2M x 2N).
    Pixeles originales -> posiciones [2i, 2j] con B=0 (fijos).
    Todo lo demas (75 %) -> B=1 (incognitas), inicializado con el vecino original mas cercano
    para acelerar la convergencia (valor inicial k = 0)."""
    M, N = img_pequena.shape[:2]
    pequena = img_pequena.astype(np.float64)
    U = np.zeros((2 * M, 2 * N, 3), dtype=np.float64)
    B = np.ones((2 * M, 2 * N), dtype=np.uint8)
    U[0::2, 0::2] = pequena
    B[0::2, 0::2] = 0
    U[0::2, 1::2] = pequena
    U[1::2, 0::2] = pequena
    U[1::2, 1::2] = pequena
    return U, B
