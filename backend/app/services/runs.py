"""Ejecucion de experimentos de zoom y almacen en memoria de las corridas."""
import threading
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from ..core.grid import build_grid, crop_multiple, downsample, unknown_count
from ..core.metrics import error_map, evaluate, to_uint8
from ..core.references import reference_zoom
from ..core.solver import gauss_seidel
from . import imaging

MAX_RUNS = 8
CROP = 12  # mcm de 2, 3 y 4: la misma referencia sirve para todos los factores
METHODS = ("nearest", "bilinear", "bicubic")


class ApiError(ValueError):
    """Error de validacion con mensaje para el usuario."""


@dataclass
class Source:
    name: str
    rgb: np.ndarray      # (H, W, 3) uint8
    mode: str            # 'evaluar' (reduce y reconstruye) | 'ampliar' (amplia la foto tal cual)


@dataclass
class Run:
    id: str
    source: Source
    params: dict
    info: dict
    metrics: Optional[dict]
    history: list
    iterations: int
    converged: bool
    time: float
    U: np.ndarray
    B: np.ndarray
    images: dict
    snaps: dict
    parent_id: Optional[str] = None
    extra: dict = field(default_factory=dict)


_RUNS: "OrderedDict[str, Run]" = OrderedDict()
_LOCK = threading.Lock()


def put(run: Run) -> None:
    with _LOCK:
        _RUNS[run.id] = run
        while len(_RUNS) > MAX_RUNS:
            _RUNS.popitem(last=False)


def forget(run_id: str) -> None:
    """Saca la corrida de la memoria."""
    _RUNS.pop(run_id, None)


def peek(run_id: str) -> Optional[Run]:
    """Corrida en memoria (o None)."""
    with _LOCK:
        return _RUNS.get(run_id)


def thin(ks: list, n: int = 12) -> list:
    """Reduce la lista de iteraciones a n capturas repartidas (incluye la primera y la ultima)."""
    ks = sorted(ks)
    if len(ks) <= n:
        return ks
    idx = {round(i * (len(ks) - 1) / (n - 1)) for i in range(n)}
    return [ks[i] for i in sorted(idx)]


def get(run_id: str) -> Run:
    with _LOCK:
        run = _RUNS.get(run_id)
    if run is None:
        raise KeyError("La corrida ya no existe en memoria; vuelve a ejecutar el experimento")
    return run


def make_source(name: str, data: bytes, mode: str) -> Source:
    if mode not in ("evaluar", "ampliar"):
        raise ApiError("mode debe ser 'evaluar' o 'ampliar'")
    try:
        rgb = imaging.limit_side(imaging.decode(data))
    except ValueError as e:
        raise ApiError(str(e)) from None
    if mode == "evaluar":
        rgb = crop_multiple(rgb, CROP)
        if min(rgb.shape[:2]) < CROP * 4:
            raise ApiError("La foto es demasiado pequena para evaluar (minimo 48 px por lado)")
    elif min(rgb.shape[:2]) < 2:
        raise ApiError("La foto es demasiado pequena")
    return Source(name=name[:200], rgb=rgb, mode=mode)  # la columna admite 255


def validate(scale: int, eps_s: float, max_iter: int, vecinos: int, channel: str) -> None:
    if scale not in (2, 3, 4):
        raise ApiError("scale debe ser 2, 3 o 4")
    if not (0 < eps_s <= 100):
        raise ApiError("eps_s debe estar entre 0 y 100 (%)")
    if not (1 <= max_iter <= 20000):
        raise ApiError("max_iter debe estar entre 1 y 20000")
    if vecinos not in (4, 8):
        raise ApiError("vecinos debe ser 4 u 8")
    if channel not in ("rgb", "gray"):
        raise ApiError("channel debe ser 'rgb' o 'gray'")


def _prepare(src: Source, scale: int, channel: str):
    data = src.rgb if channel == "rgb" else imaging.to_gray(src.rgb)
    if src.mode == "evaluar":
        ref = data
        small = downsample(ref, scale)
    else:
        ref = None
        small = data
        h, w = small.shape[:2]
        if h * w * scale * scale > imaging.MAX_OUT_PIXELS:
            raise ApiError("La imagen ampliada superaria 1.5 millones de pixeles; usa una foto mas pequena o menos escala")
    return ref, np.ascontiguousarray(small)


def derived_image(src: Source, scale: int, channel: str, name: str, gs_png: Optional[bytes]) -> Optional[bytes]:
    """Una sola imagen de la corrida a partir de la fuente (y del resultado guardado), sin iterar."""
    ref, small = _prepare(src, scale, channel)
    if name == "small":
        return imaging.encode(small)
    if name == "mask":
        return imaging.encode(build_grid(small, scale)[1] * 255)
    if name in METHODS:
        return imaging.encode(reference_zoom(small, scale, name))
    if ref is None:
        return None
    if name == "original":
        return imaging.encode(ref)
    if name == "error_nearest":
        return imaging.encode(error_map(ref, reference_zoom(small, scale, "nearest")))
    if name == "error_gs" and gs_png is not None:
        gs = imaging.decode(gs_png)
        return imaging.encode(error_map(ref, gs if channel == "rgb" else gs[:, :, :1]))
    return None


def snapshot_ks(max_iter: int) -> set:
    ks = set(range(1, 11)) | set(range(15, 51, 5)) | set(range(75, 501, 25)) | set(range(600, 5001, 100))
    ks |= set(range(6000, 20001, 1000))
    return {k for k in ks if k <= max_iter}


def execute(src: Source, scale: int, eps_s: float, max_iter: int, vecinos: int, channel: str,
            parent: Optional[Run] = None, snapshots: bool = True, run_id: Optional[str] = None) -> Run:
    """Ejecuta Gauss-Seidel completo y arma todos los resultados para la interfaz."""
    validate(scale, eps_s, max_iter, vecinos, channel)
    ref, small = _prepare(src, scale, channel)
    if parent is None:
        U0, B = build_grid(small, scale)
    else:
        U0, B = parent.U.astype(np.float64), parent.B

    snaps: dict = {}
    wanted = snapshot_ks(max_iter) if snapshots else set()
    if snapshots:
        snaps[0] = imaging.encode(to_uint8(U0), "jpg")

    def on_iter(k, canales, eps):
        if k in wanted:
            snaps[k] = imaging.encode(to_uint8(np.stack(canales, axis=2)), "jpg")

    res = gauss_seidel(U0, B, eps_s, max_iter, vecinos, on_iter if snapshots else None)
    gs = to_uint8(res["U"])
    if snapshots:
        snaps[res["iterations"]] = imaging.encode(gs, "jpg")

    if snapshots:
        keep = set(thin(list(snaps)))
        snaps = {k: v for k, v in snaps.items() if k in keep}

    zooms = {m: reference_zoom(small, scale, m) for m in METHODS}
    metrics = None
    images = {"small": imaging.encode(small), "gs": imaging.encode(gs), "mask": imaging.encode(B * 255)}
    for m, z in zooms.items():
        images[m] = imaging.encode(z)
    if ref is not None:
        metrics = {"gs": evaluate(ref, gs)}
        for m, z in zooms.items():
            metrics[m] = evaluate(ref, z)
        images["original"] = imaging.encode(ref)
        images["error_gs"] = imaging.encode(error_map(ref, gs))
        images["error_nearest"] = imaging.encode(error_map(ref, zooms["nearest"]))

    H, W = gs.shape[:2]
    info = {
        "src_size": [int(src.rgb.shape[1]), int(src.rgb.shape[0])],
        "small_size": [int(small.shape[1]), int(small.shape[0])],
        "out_size": [int(W), int(H)],
        "unknown_pixels": unknown_count(B),
        "unknown_pct": round(100 * unknown_count(B) / B.size, 2),
    }
    run = Run(
        id=run_id or uuid.uuid4().hex, source=src,
        params={"scale": scale, "eps_s": eps_s, "max_iter": max_iter, "vecinos": vecinos, "channel": channel},
        info=info, metrics=metrics, history=[round(h, 6) for h in res["history"]],
        iterations=res["iterations"], converged=res["converged"], time=round(res["time"], 4),
        U=res["U"].astype(np.float32), B=B, images=images, snaps=snaps,
        parent_id=parent.id if parent else None,
    )
    if parent is not None:
        run.extra["delta_vs_parent"] = float(np.mean((res["U"] - parent.U.astype(np.float64)) ** 2))
    put(run)
    return run


def solve_only(src: Source, scale: int, eps_s: float, max_iter: int, vecinos: int, channel: str) -> dict:
    """Version ligera (sin imagenes) para barridos de tolerancia y de escala."""
    validate(scale, eps_s, max_iter, vecinos, channel)
    ref, small = _prepare(src, scale, channel)
    U0, B = build_grid(small, scale)
    res = gauss_seidel(U0, B, eps_s, max_iter, vecinos)
    out = {
        "scale": scale, "eps_s": eps_s, "iterations": res["iterations"], "converged": res["converged"],
        "time": round(res["time"], 4), "unknown_pixels": unknown_count(B),
        "out_size": [int(U0.shape[1]), int(U0.shape[0])], "history": [round(h, 6) for h in res["history"]],
        "mse": None, "psnr": None, "ssim": None,
    }
    if ref is not None:
        m = evaluate(ref, to_uint8(res["U"]))
        out.update(mse=m["mse"], psnr=m["psnr"], ssim=m["ssim"])
        nm = evaluate(ref, reference_zoom(small, scale, "bilinear"))
        out["bilinear_psnr"] = nm["psnr"]
    return out


def summary(run: Run) -> dict:
    return {
        "id": run.id, "parent_id": run.parent_id, "name": run.source.name, "mode": run.source.mode,
        "params": run.params, "info": run.info, "metrics": run.metrics, "iterations": run.iterations,
        "converged": run.converged, "time": run.time, "history": run.history,
        "snapshots": sorted(run.snaps), "has_reference": run.metrics is not None,
        "delta_vs_parent": run.extra.get("delta_vs_parent"),
    }
