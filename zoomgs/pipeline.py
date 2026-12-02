"""Une todo: original -> reducir -> rejilla + mascara -> Gauss-Seidel -> metricas."""
from .mascara import reducir_a_mitad, crear_rejilla_zoom
from .gauss_seidel import gauss_seidel
from .metricas import a_uint8, mse, psnr, zoom_referencia


def ejecutar(img_original, eps_s=0.1, max_iter=1000, vecinos=4):
    h = img_original.shape[0] - img_original.shape[0] % 2
    w = img_original.shape[1] - img_original.shape[1] % 2
    ref = img_original[:h, :w]                       # original recortada a tamano par
    pequena = reducir_a_mitad(ref)
    U, B = crear_rejilla_zoom(pequena)
    res, hist, k, t = gauss_seidel(U, B, eps_s, max_iter, vecinos)
    res = a_uint8(res)
    out = {"original": ref, "pequena": pequena, "mascara": B, "resultado": res,
           "historial": hist, "iteraciones": k, "tiempo": t,
           "mse": mse(ref, res), "psnr": psnr(ref, res), "referencias": {}}
    for m in ("nearest", "bilinear", "bicubic"):
        z = zoom_referencia(pequena, m)
        out["referencias"][m] = {"img": z, "mse": mse(ref, z), "psnr": psnr(ref, z)}
    return out
