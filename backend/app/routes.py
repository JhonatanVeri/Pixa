"""Endpoints REST de la API."""
import hashlib
import re
from datetime import timedelta
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from .services import cleanup, history, limits, persistence, runs
from .services.storage import get_storage

router = APIRouter(prefix="/api")
MAX_UPLOAD = 15 * 1024 * 1024
SAMPLES_DIR = Path(__file__).resolve().parents[2] / "imagenes_prueba"
IMAGE_NAMES = {
    "original", "small", "nearest", "bilinear", "bicubic", "gs", "mask", "error_gs", "error_nearest",
}


def owner_id(x_pixa_owner: str = Header("")) -> Optional[str]:
    """Identificador anonimo que genera cada navegador. Se guarda solo su huella."""
    if not re.fullmatch(r"[0-9a-f]{32}", x_pixa_owner):
        return None
    return hashlib.sha256(x_pixa_owner.encode()).hexdigest()


def quota(request: Request) -> None:
    # Render pasa por Cloudflare, que pone la IP real en esta cabecera
    client = request.headers.get("cf-connecting-ip") or (request.client.host if request.client else "")
    if not limits.allow(client):
        raise HTTPException(429, "Demasiados cálculos seguidos. Espera unos minutos.", headers={"Retry-After": "300"})


def _run(run_id: str) -> runs.Run:
    try:
        return persistence.load_run(run_id)
    except KeyError as e:
        raise HTTPException(404, str(e)) from None
    except persistence.Expired as e:
        raise HTTPException(410, str(e)) from None


def _guard(fn, *a, **k):
    try:
        return fn(*a, **k)
    except runs.ApiError as e:
        raise HTTPException(400, str(e)) from None


@router.get("/health")
async def health():   # fuera del grupo de hilos: responde aunque haya calculos en curso
    """Estado del servicio y de que almacenamiento y base de datos usa (sin revelar secretos)."""
    try:
        storage = "cloudinary" if get_storage().cloud else "local"
    except Exception:  # un CLOUDINARY_URL mal formado no debe tumbar el health
        storage = "error"
    db = history._url().split(":", 1)[0].split("+", 1)[0]
    return {"status": "ok", "storage": storage, "db": db}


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


@router.post("/zoom", dependencies=[Depends(quota)])
def zoom(
    file: UploadFile = File(None),
    sample: str = Form(""),
    mode: str = Form("evaluar"),
    scale: int = Form(2),
    eps_s: float = Form(0.1),
    max_iter: int = Form(1000),
    vecinos: int = Form(4),
    channel: str = Form("rgb"),
    owner: Optional[str] = Depends(owner_id),
):
    if file is not None and file.filename:
        data, name = file.file.read(MAX_UPLOAD + 1), file.filename
    elif sample:
        path = SAMPLES_DIR / Path(sample).name
        if not path.is_file():
            raise HTTPException(404, "Imagen de ejemplo no encontrada")
        data, name = path.read_bytes(), path.name
    else:
        raise HTTPException(400, "Sube una imagen o elige una de ejemplo")
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "La imagen supera 15 MB")
    with limits.turn():
        src = _guard(runs.make_source, name, data, mode)
        run = _guard(runs.execute, src, scale, eps_s, max_iter, vecinos, channel)
    return persistence.persist(run, runs.summary(run), owner)


@router.get("/runs/{run_id}")
def run_summary(run_id: str):
    return persistence.with_meta(runs.summary(_run(run_id)))


@router.get("/runs/{run_id}/image/{name}")
def run_image(run_id: str, name: str):
    data = None
    if name in IMAGE_NAMES:
        try:
            data = persistence.load_image(run_id, name)
        except KeyError as e:
            raise HTTPException(404, str(e)) from None
        except persistence.Expired as e:
            raise HTTPException(410, str(e)) from None
    if data is None:
        raise HTTPException(404, "Imagen no disponible para esta corrida")
    return Response(data, media_type="image/png", headers={"Cache-Control": "max-age=3600"})


@router.get("/runs/{run_id}/iter/{k}")
def run_iter(run_id: str, k: int):
    run = runs.peek(run_id)
    if run is not None and k in run.snaps:
        return Response(run.snaps[k], media_type="image/jpeg", headers={"Cache-Control": "max-age=3600"})
    row = history.get_row(run_id)          # tras un reinicio: servir desde el almacen
    if row is None or row["status"] != "active" or row["snaps_deleted"]:
        raise HTTPException(404, "La captura ya no esta disponible (se eliminan a las 2 h)")
    data = get_storage().get(run_id, f"iter_{k}")
    if data is None:
        raise HTTPException(404, "No hay captura para esa iteracion")
    return Response(data, media_type="image/jpeg", headers={"Cache-Control": "max-age=3600"})


class PinBody(BaseModel):
    pinned: bool = True


@router.post("/runs/{run_id}/pin")
def pin(run_id: str, body: PinBody, owner: Optional[str] = Depends(owner_id)):
    row = history.get_row(run_id)
    if row is None or row["status"] != "active" or not owner or row["owner"] != owner:
        raise HTTPException(404, "Corrida no disponible")
    if body.pinned and not row["pinned"]:
        if history.count_pinned(owner) >= cleanup.MAX_PINNED_PER_OWNER:
            raise HTTPException(409, f"Ya tienes {cleanup.MAX_PINNED_PER_OWNER} resultados fijados; desfija alguno primero")
        if history.count_pinned() >= cleanup.MAX_PINNED:
            raise HTTPException(409, "No quedan cupos para fijar en este momento")
    expires = history.pin_expiry(cleanup.PIN_DAYS) if body.pinned else history.now() + timedelta(hours=cleanup.TTL_HOURS)
    history.set_pinned(run_id, body.pinned, expires)
    return persistence.with_meta(row["summary"])


class RefineBody(BaseModel):
    eps_s: float = Field(0.01, gt=0, le=100)
    max_iter: int = Field(1000, ge=1, le=20000)
    vecinos: int = 8


@router.post("/runs/{run_id}/refine", dependencies=[Depends(quota)])
def refine(run_id: str, body: RefineBody, owner: Optional[str] = Depends(owner_id)):
    parent = _run(run_id)
    p = parent.params
    with limits.turn():
        run = _guard(runs.execute, parent.source, p["scale"], body.eps_s, body.max_iter, body.vecinos, p["channel"],
                     parent)
    return persistence.persist(run, runs.summary(run), owner)


class ToleranceBody(BaseModel):
    tolerances: List[float] = Field([1.0, 0.1, 0.01], min_length=1, max_length=6)


@router.post("/runs/{run_id}/convergence", dependencies=[Depends(quota)])
def convergence(run_id: str, body: ToleranceBody):
    run = _run(run_id)
    p = run.params
    with limits.turn():
        out = [
            _guard(runs.solve_only, run.source, p["scale"], t, max(p["max_iter"], 3000), p["vecinos"], p["channel"])
            for t in body.tolerances
        ]
    return {"results": out}


class ScalesBody(BaseModel):
    scales: List[int] = Field([2, 3, 4], min_length=1, max_length=3)


@router.post("/runs/{run_id}/scales", dependencies=[Depends(quota)])
def scales(run_id: str, body: ScalesBody):
    run = _run(run_id)
    p = run.params
    with limits.turn():
        out = [
            _guard(runs.solve_only, run.source, s, p["eps_s"], p["max_iter"], p["vecinos"], p["channel"])
            for s in body.scales
        ]
    return {"results": out}


@router.get("/history")
def get_history(limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0),
                owner: Optional[str] = Depends(owner_id)):
    return history.list_owned(owner, limit, offset)


@router.delete("/history")
def delete_history(owner: Optional[str] = Depends(owner_id)):
    persistence.delete_owned(owner)
    return {"ok": True}


@router.get("/history/export")
def export_history(format: str = "csv", owner: Optional[str] = Depends(owner_id)):
    if format not in ("csv", "xlsx"):
        raise HTTPException(400, "format debe ser csv o xlsx")
    content, mime, filename = history.export(format, owner)
    return Response(content, media_type=mime, headers={"Content-Disposition": f'attachment; filename="{filename}"'})
