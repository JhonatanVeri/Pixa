"""Gauss-Seidel propio para el zoom (sin cv2.inpaint ni interpolacion de OpenCV).

Cada incognita u[i, j] (B = 1) se reemplaza por el promedio de sus vecinos:

    4 vecinos:  (arriba + abajo + izq + der) / 4
    8 vecinos:  (los 4 anteriores + 4 diagonales) / 8

La actualizacion es inmediata (Gauss-Seidel): arriba e izquierda ya traen el
valor de la vuelta actual. Un vecino fuera de la imagen se ajusta al borde
(clamp), de modo que la ultima fila y columna tambien se calculan.

Error aproximado por vuelta (Ecuacion 2 de la guia):
    eps_a[i, j] = |u_k - u_(k-1)| / (u_k + 1e-8) * 100 %
y se toma el maximo sobre los pixeles B = 1 y sobre todos los canales.

El bucle es codigo Python plano; si numba esta instalado se compila (mismo codigo).
"""
import time
from typing import Callable, Optional

import numpy as np

try:
    from numba import njit
except Exception:  # sin numba: Python puro, mas lento pero identico

    def njit(*a, **k):
        if a and callable(a[0]):
            return a[0]
        return lambda f: f


@njit(cache=True)
def sweep(u, B, vecinos):
    """Una vuelta completa de Gauss-Seidel sobre un canal. Devuelve eps_a,max (%)."""
    M, N = u.shape
    eps_max = 0.0
    for i in range(M):
        for j in range(N):
            if B[i, j] == 1:
                a = i - 1 if i > 0 else 0
                b = i + 1 if i < M - 1 else M - 1
                l = j - 1 if j > 0 else 0  # noqa: E741
                r = j + 1 if j < N - 1 else N - 1
                s = u[a, j] + u[b, j] + u[i, l] + u[i, r]
                if vecinos == 8:
                    s += u[a, l] + u[a, r] + u[b, l] + u[b, r]
                    nuevo = s / 8.0
                else:
                    nuevo = s / 4.0
                eps = abs((nuevo - u[i, j]) / (nuevo + 0.00000001)) * 100.0
                if eps > eps_max:
                    eps_max = eps
                u[i, j] = nuevo
    return eps_max


def gauss_seidel(
    U: np.ndarray,
    B: np.ndarray,
    eps_s: float = 0.1,
    max_iter: int = 1000,
    vecinos: int = 4,
    on_iter: Optional[Callable[[int, list, float], None]] = None,
):
    """Itera sobre todos los canales de ``U`` hasta eps_a,max < eps_s o k = max_iter.

    ``on_iter(k, canales, eps)`` se llama al terminar cada vuelta (util para
    guardar capturas de las iteraciones). Devuelve un dict con el resultado.
    """
    if vecinos not in (4, 8):
        raise ValueError("vecinos debe ser 4 u 8")
    canales = [np.ascontiguousarray(U[:, :, c]) for c in range(U.shape[2])]
    historial = []
    t0 = time.perf_counter()
    k = 0
    converged = False
    while k < max_iter:
        k += 1
        eps_k = max(float(sweep(c, B, vecinos)) for c in canales)
        historial.append(eps_k)
        if on_iter is not None:
            on_iter(k, canales, eps_k)
        if eps_k < eps_s:
            converged = True
            break
    elapsed = time.perf_counter() - t0
    out = np.stack(canales, axis=2)
    return {
        "U": out,
        "history": historial,
        "iterations": k,
        "time": elapsed,
        "converged": converged,
    }
