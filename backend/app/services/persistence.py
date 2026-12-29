"""Persistencia de una corrida: imagenes al almacen (Cloudinary) y metadatos a la BD (Neon).

Solo se guardan la foto fuente, el resultado Gauss-Seidel y unas pocas capturas.
Las comparaciones (pixelado, bilineal...) se regeneran desde la fuente cuando hacen falta.
Si el servidor se reinicia (Render gratis), una corrida se reconstruye desde la fuente guardada.
"""
from datetime import timedelta
from typing import Optional

from . import cleanup, history, imaging, limits, runs
from .storage import get_storage


class Expired(Exception):
    pass


def persist(run: runs.Run, summ: dict, owner: Optional[str] = None) -> dict:
    st = get_storage()
    now = history.now()
    st.put(run.id, "source", imaging.encode(run.source.rgb))
    st.put(run.id, "gs", run.images["gs"])
    for k, data in run.snaps.items():
        st.put(run.id, f"iter_{k}", data)
    history.record(
        summ,
        expires_at=now + timedelta(hours=cleanup.TTL_HOURS),
        snaps_expires_at=now + timedelta(hours=cleanup.SNAP_TTL_HOURS),
        owner=owner,
    )
    return with_meta(summ)


def delete_owned(owner: Optional[str]) -> None:
    """Borra las fotos y el historial de un navegador, y solo los suyos."""
    st = get_storage()
    for row in history.list_owned(owner):
        # Primero las fotos: si el almacen falla, la fila queda y se puede reintentar
        st.delete_run(row["run_id"])
        runs.forget(row["run_id"])
        history.delete_row(row["run_id"])


def with_meta(summ: dict) -> dict:
    row = history.get_row(summ["id"])
    if row:
        summ = dict(summ)
        summ["expires_at"] = row["expires_at"].isoformat(timespec="seconds") + "Z" if row["expires_at"] else None
        summ["pinned"] = bool(row["pinned"])
        summ["status"] = row["status"]
        if row["snaps_deleted"]:
            summ["snapshots"] = []
    return summ


def load_run(run_id: str) -> runs.Run:
    """Devuelve la corrida de memoria o la reconstruye desde el almacen."""
    run = runs.peek(run_id)
    if run is not None:
        return run
    with limits.turn():
        # Otra peticion pudo reconstruirla mientras esperaba el turno
        return runs.peek(run_id) or _rebuild(run_id)


def _stored(run_id: str) -> tuple:
    """Metadatos y foto fuente guardados de una corrida activa."""
    row = history.get_row(run_id)
    if row is None:
        raise KeyError("Corrida no encontrada")
    if row["status"] != "active":
        raise Expired("Esta corrida expiró: las fotos se eliminan automáticamente a las 24 h")
    data = get_storage().get(run_id, "source")
    if data is None:
        raise Expired("La foto fuente ya no está disponible")
    summ = row["summary"]
    return summ, runs.Source(name=summ["name"], rgb=imaging.decode(data), mode=summ["mode"])


def load_image(run_id: str, name: str) -> Optional[bytes]:
    """Una imagen de la corrida: de memoria, o rehecha desde el almacen sin recalcular."""
    run = runs.peek(run_id)
    if run is not None:
        return run.images.get(name)
    summ, src = _stored(run_id)
    gs = get_storage().get(run_id, "gs") if name in ("gs", "error_gs") else None
    if name == "gs":
        return gs
    p = summ["params"]
    return runs.derived_image(src, p["scale"], p["channel"], name, gs)


def _rebuild(run_id: str) -> runs.Run:
    summ, src = _stored(run_id)
    p = summ["params"]
    parent: Optional[runs.Run] = load_run(summ["parent_id"]) if summ.get("parent_id") else None
    return runs.execute(src, p["scale"], p["eps_s"], p["max_iter"], p["vecinos"], p["channel"],
                        parent=parent, snapshots=False, run_id=run_id)
