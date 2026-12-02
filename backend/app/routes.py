"""Endpoints REST de la API."""
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from .services import history, runs

router = APIRouter(prefix="/api")
SAMPLES_DIR = Path(__file__).resolve().parents[2] / "imagenes_prueba"
IMAGE_NAMES = {
    "original", "small", "nearest", "bilinear", "bicubic", "gs", "mask", "error_gs", "error_nearest",
}


def _run(run_id: str) -> runs.Run:
    try:
        return runs.get(run_id)
    except KeyError as e:
        raise HTTPException(404, str(e))


def _guard(fn, *a, **k):
    try:
        return fn(*a, **k)
    except runs.ApiError as e:
        raise HTTPException(400, str(e))


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/samples")
def samples():
    if not SAMPLES_DIR.exists():
        return []
    return sorted(p.name for p in SAMPLES_DIR.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))


@router.get("/samples/{name}")
def sample_file(name: str):
    path = (SAMPLES_DIR / Path(name).name)
    if not path.is_file():
        raise HTTPException(404, "Imagen de ejemplo no encontrada")
    return FileResponse(path)


@router.post("/zoom")
async def zoom(
    file: UploadFile = File(None),
    sample: str = Form(""),
    mode: str = Form("evaluar"),
    scale: int = Form(2),
    eps_s: float = Form(0.1),
    max_iter: int = Form(1000),
    vecinos: int = Form(4),
    channel: str = Form("rgb"),
):
    if file is not None and file.filename:
        data, name = await file.read(), file.filename
    elif sample:
        path = SAMPLES_DIR / Path(sample).name
        if not path.is_file():
            raise HTTPException(404, "Imagen de ejemplo no encontrada")
        data, name = path.read_bytes(), path.name
    else:
        raise HTTPException(400, "Sube una imagen o elige una de ejemplo")
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(413, "La imagen supera 15 MB")
    src = _guard(runs.make_source, name, data, mode)
    run = _guard(runs.execute, src, scale, eps_s, max_iter, vecinos, channel)
    summ = runs.summary(run)
    history.record(summ)
    return summ


@router.get("/runs/{run_id}")
def run_summary(run_id: str):
    return runs.summary(_run(run_id))


@router.get("/runs/{run_id}/image/{name}")
def run_image(run_id: str, name: str):
    run = _run(run_id)
    if name not in IMAGE_NAMES or name not in run.images:
        raise HTTPException(404, "Imagen no disponible para esta corrida")
    return Response(run.images[name], media_type="image/png", headers={"Cache-Control": "max-age=3600"})


@router.get("/runs/{run_id}/iter/{k}")
def run_iter(run_id: str, k: int):
    run = _run(run_id)
    if k not in run.snaps:
        raise HTTPException(404, "No hay captura para esa iteracion")
    return Response(run.snaps[k], media_type="image/jpeg", headers={"Cache-Control": "max-age=3600"})


class RefineBody(BaseModel):
    eps_s: float = Field(0.01, gt=0, le=100)
    max_iter: int = Field(1000, ge=1, le=20000)
    vecinos: int = 8


@router.post("/runs/{run_id}/refine")
def refine(run_id: str, body: RefineBody):
    parent = _run(run_id)
    p = parent.params
    run = _guard(runs.execute, parent.source, p["scale"], body.eps_s, body.max_iter, body.vecinos, p["channel"], parent)
    summ = runs.summary(run)
    history.record(summ)
    return summ


class ToleranceBody(BaseModel):
    tolerances: List[float] = Field([1.0, 0.1, 0.01], min_length=1, max_length=6)


@router.post("/runs/{run_id}/convergence")
def convergence(run_id: str, body: ToleranceBody):
    run = _run(run_id)
    p = run.params
    out = [
        _guard(runs.solve_only, run.source, p["scale"], t, max(p["max_iter"], 3000), p["vecinos"], p["channel"])
        for t in body.tolerances
    ]
    return {"results": out}


class ScalesBody(BaseModel):
    scales: List[int] = Field([2, 3, 4], min_length=1, max_length=3)


@router.post("/runs/{run_id}/scales")
def scales(run_id: str, body: ScalesBody):
    run = _run(run_id)
    p = run.params
    out = [
        _guard(runs.solve_only, run.source, s, p["eps_s"], p["max_iter"], p["vecinos"], p["channel"])
        for s in body.scales
    ]
    return {"results": out}


@router.get("/history")
def get_history():
    return history.list_all()


@router.delete("/history")
def delete_history():
    history.clear()
    return {"ok": True}


@router.get("/history/export")
def export_history(format: str = "csv"):
    if format not in ("csv", "xlsx"):
        raise HTTPException(400, "format debe ser csv o xlsx")
    content, mime, filename = history.export(format)
    return Response(content, media_type=mime, headers={"Content-Disposition": f'attachment; filename="{filename}"'})
