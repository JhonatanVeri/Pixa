"""Rol 2 y 3: motor Gauss-Seidel (bucle propio) + error eps_a y criterio de parada.

Ecuacion: promedio de los 4 vecinos (vecinos=4) o de los 8 vecinos (vecinos=8).
Bordes: un vecino que cae fuera de la imagen se ajusta al borde (clamp), asi tambien se
calculan la ultima fila/columna (que no tienen vecino conocido abajo/derecha).

Se compila con numba si esta disponible (es el mismo bucle Python); si no, corre en Python puro.
"""
import time
import numpy as np

try:
    from numba import njit
except Exception:
    def njit(*a, **k):
        if a and callable(a[0]):
            return a[0]
        return lambda f: f


@njit(cache=True)
def _vuelta(u, B, vecinos):
    """Una vuelta completa de Gauss-Seidel sobre UN canal. Devuelve eps_a,max (%) de la vuelta."""
    M, N = u.shape
    eps_max = 0.0
    for i in range(M):
        for j in range(N):
            if B[i, j] == 1:
                a = i - 1 if i > 0 else 0          # arriba (ya actualizado en esta vuelta)
                b = i + 1 if i < M - 1 else M - 1  # abajo (valor de la vuelta anterior)
                l = j - 1 if j > 0 else 0          # izquierda (ya actualizado)
                r = j + 1 if j < N - 1 else N - 1  # derecha (vuelta anterior)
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


def gauss_seidel(U, B, eps_s=0.1, max_iter=1000, vecinos=4):
    """Aplica Gauss-Seidel a las 3 capas R, G, B de U (trabaja sobre una copia).
    Itera hasta que eps_a,max (maximo de los 3 canales) < eps_s o k = max_iter.
    Devuelve (U_resultado, historial_eps, iteraciones, tiempo_s)."""
    U = U.copy()
    canales = [np.ascontiguousarray(U[:, :, c]) for c in range(3)]
    historial = []
    t0 = time.time()
    k = 0
    while k < max_iter:
        k += 1
        eps_k = max(_vuelta(c, B, vecinos) for c in canales)
        historial.append(eps_k)
        if eps_k < eps_s:
            break
    tiempo = time.time() - t0
    for c in range(3):
        U[:, :, c] = canales[c]
    return U, historial, k, tiempo
