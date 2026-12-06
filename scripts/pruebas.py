"""Pruebas del proyecto (Variacion 4: zoom 2x sin pixelado con Gauss-Seidel).

Para cada foto de ``imagenes_prueba/`` (o las que se indiquen):
  1. recorta a multiplo de 12 y la reduce a la mitad (modo "evaluar");
  2. la reconstruye con Gauss-Seidel para cada tolerancia (1 %, 0.1 %, 0.01 %) y
     cada vecindad (4 y 8 vecinos);
  3. mide MSE, PSNR y SSIM frente a la original y los compara con vecino mas
     cercano, bilineal y bicubica (OpenCV solo como referencia).

Salida en ``resultados/``:
  tabla.csv / tabla.md           iteraciones, tiempo, MSE, PSNR y SSIM
  convergencia_<foto>.png        error eps_a vs. iteracion (escala log) con las tolerancias
  comparacion_<foto>.png         original | pixelado | bilineal | Gauss-Seidel

Uso (desde la raiz del repo):
  python scripts/pruebas.py
  python scripts/pruebas.py mi_foto1.jpg mi_foto2.jpg --max-side 600
"""
import argparse
import csv
import sys
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.grid import build_grid, crop_multiple, downsample  # noqa: E402
from app.core.metrics import evaluate, to_uint8  # noqa: E402
from app.core.references import reference_zoom  # noqa: E402
from app.core.solver import gauss_seidel  # noqa: E402

S = 2
EXT = {".png", ".jpg", ".jpeg"}


def load(path: Path, max_side: int) -> np.ndarray:
    bgr = cv2.imread(str(path))
    if bgr is None:
        raise SystemExit(f"No se pudo leer la imagen: {path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    if max(h, w) > max_side:
        f = max_side / max(h, w)
        rgb = cv2.resize(rgb, (round(w * f), round(h * f)), interpolation=cv2.INTER_AREA)
    return crop_multiple(rgb, 12)


def label(img: np.ndarray, text: str) -> np.ndarray:
    out = img.copy()
    cv2.rectangle(out, (0, 0), (out.shape[1], 26), (10, 51, 38), -1)
    cv2.putText(out, text, (8, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (232, 243, 238), 1, cv2.LINE_AA)
    return out


def solve(small, v, tol, max_iter):
    """Gauss-Seidel guardando, por vuelta, el mayor cambio absoluto (en niveles de gris)."""
    U, B = build_grid(small, S)
    prev = [U[:, :, c].copy() for c in range(U.shape[2])]
    cambios = []

    def on_iter(k, canales, eps):
        cambios.append(max(float(np.abs(canales[c] - prev[c]).max()) for c in range(len(canales))))
        for c in range(len(canales)):
            prev[c][:] = canales[c]

    res = gauss_seidel(U, B, tol, max_iter, v, on_iter=on_iter)
    res["cambios"] = cambios
    return res


def run_image(path: Path, out: Path, tols, vecs, max_iter, max_side):
    name = path.stem
    hr = load(path, max_side)
    small = downsample(hr, S)
    rows = []
    print(f"\n== {name}: original {hr.shape[1]}x{hr.shape[0]}, reducida {small.shape[1]}x{small.shape[0]}")

    refs = {}
    for m, label_m in (("nearest", "Pixelado (vecino mas cercano)"), ("bilinear", "Bilineal (OpenCV)"), ("bicubic", "Bicubica (OpenCV)")):
        img = reference_zoom(small, S, m)
        refs[m] = img
        met = evaluate(hr, img)
        rows.append({"foto": name, "metodo": label_m, "vecinos": "", "tol_%": "", "iteraciones": "", "tiempo_s": "", **met})

    histories, abs_hist, best = {}, {}, None
    for v in vecs:
        for tol in tols:
            res = solve(small, v, tol, max_iter)
            img = to_uint8(res["U"])
            met = evaluate(hr, img)
            rows.append({
                "foto": name, "metodo": "Gauss-Seidel", "vecinos": v, "tol_%": tol,
                "iteraciones": res["iterations"], "tiempo_s": round(res["time"], 3), **met,
            })
            print(f"  GS {v} vecinos, eps_s={tol:<6} -> {res['iterations']:>4} it, {res['time']:.2f} s, PSNR {met['psnr']} dB, SSIM {met['ssim']}")
            if tol == min(tols):
                histories[v], abs_hist[v] = res["history"], res["cambios"]
                if v == 4 or best is None:
                    best = img

    # --- grafica de convergencia (eps_a vs iteracion) ---
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 4.4), dpi=130)
    colors = {4: "#0b7a52", 8: "#b45309"}
    for v, h in histories.items():
        ax.semilogy(range(1, len(h) + 1), h, color=colors.get(v), lw=1.8, label=f"{v} vecinos")
    for tol, style in zip(sorted(tols, reverse=True), (":", "--", "-.")):
        ax.axhline(tol, color="#64748b", lw=1, ls=style)
        ax.text(ax.get_xlim()[1], tol, f" ε_s = {tol} %", va="center", ha="right", fontsize=8, color="#475569", backgroundcolor="white")
    ax.set_xlabel("Iteración k")
    ax.set_ylabel("ε_a máx (%)")
    ax.set_title(f"Error relativo (criterio de parada) · {name}")
    ax.grid(True, which="both", alpha=0.25)
    ax.legend()
    for v, h in abs_hist.items():
        ax2.semilogy(range(1, len(h) + 1), np.maximum(h, 1e-12), color=colors.get(v), lw=1.8, label=f"{v} vecinos")
    ax2.axhline(0.5, color="#64748b", lw=1, ls="--")
    ax2.text(ax2.get_xlim()[1], 0.5, " 0.5 nivel (se redondea igual)", va="bottom", ha="right", fontsize=8, color="#475569")
    ax2.set_xlabel("Iteración k")
    ax2.set_ylabel("Mayor cambio absoluto (niveles de gris)")
    ax2.set_title("Cambio real en la imagen")
    ax2.grid(True, which="both", alpha=0.25)
    ax2.legend()
    fig.tight_layout()
    fig.savefig(out / f"convergencia_{name}.png")
    plt.close(fig)

    # --- imagen comparativa (recorte central ampliado para ver las diferencias) ---
    h, w = hr.shape[:2]
    cs = min(h, w, 200) // 2 * 2
    y0, x0 = (h - cs) // 2, (w - cs) // 2
    crop = lambda im: np.ascontiguousarray(im[y0:y0 + cs, x0:x0 + cs])  # noqa: E731
    zoom = lambda im: cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)  # noqa: E731
    tiles = [("Original", hr), ("Pixelado", refs["nearest"]), ("Bilineal", refs["bilinear"]), ("Gauss-Seidel", best)]
    strip = np.hstack([label(zoom(crop(im)), t) for t, im in tiles])
    cv2.imwrite(str(out / f"comparacion_{name}.png"), cv2.cvtColor(strip, cv2.COLOR_RGB2BGR))
    return rows


def write_tables(rows, out: Path):
    cols = ["foto", "metodo", "vecinos", "tol_%", "iteraciones", "tiempo_s", "mse", "psnr", "ssim"]
    with open(out / "tabla.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(rows)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    (out / "tabla.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fotos", nargs="*", help="Rutas de imagen (por defecto, imagenes_prueba/)")
    ap.add_argument("--out", default=str(ROOT / "resultados"))
    ap.add_argument("--tols", type=float, nargs="+", default=[1.0, 0.1, 0.01])
    ap.add_argument("--vecinos", type=int, nargs="+", default=[4, 8])
    ap.add_argument("--max-iter", type=int, default=5000)
    ap.add_argument("--max-side", type=int, default=600)
    a = ap.parse_args()

    paths = [Path(p) for p in a.fotos] or sorted(p for p in (ROOT / "imagenes_prueba").iterdir() if p.suffix.lower() in EXT)
    if not paths:
        raise SystemExit("No hay imagenes. Pon fotos en imagenes_prueba/ o pasalas como argumento.")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for p in paths:
        rows += run_image(p, out, a.tols, a.vecinos, a.max_iter, a.max_side)
    write_tables(rows, out)
    print(f"\nListo. Resultados en {out}")


if __name__ == "__main__":
    main()
