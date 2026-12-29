"""Politica de autoborrado de imagenes y metadatos.

* Foto fuente y resultado GS ......... TTL_HOURS (24 h); fijados: PIN_DAYS (14 d)
* Capturas de iteraciones ............ SNAP_TTL_HOURS (2 h)
* Filas de metricas .................. METRICS_DAYS (90 d)
* Tope de almacenamiento ............. MAX_STORAGE_MB (500): borra primero lo mas viejo no fijado
* Huerfanos (en el almacen y no en BD) opcional con orphans=True

Es idempotente: primero se borra del almacen y luego se marca la fila, asi un fallo
a mitad de camino se completa en la siguiente ejecucion.
"""
import os
from datetime import timedelta

from sqlalchemy import delete, select, update

from . import history
from .storage import get_storage

TTL_HOURS = float(os.environ.get("TTL_HOURS", 24))
SNAP_TTL_HOURS = float(os.environ.get("SNAP_TTL_HOURS", 2))
PIN_DAYS = int(os.environ.get("PIN_DAYS", 14))
MAX_PINNED = int(os.environ.get("MAX_PINNED", 30))
MAX_PINNED_PER_OWNER = int(os.environ.get("MAX_PINNED_PER_OWNER", 5))
METRICS_DAYS = int(os.environ.get("METRICS_DAYS", 90))
MAX_STORAGE_MB = float(os.environ.get("MAX_STORAGE_MB", 500))
MAX_CAP_DELETES = 50   # por ejecucion: un calculo de uso erroneo no puede vaciar el almacen

E = history.experiments


def run_cleanup(dry_run: bool = False, orphans: bool = False, now=None) -> dict:
    now = now or history.now()
    st = get_storage()
    rep = {"dry_run": dry_run, "expired_runs": [], "snapshots_deleted": [], "metrics_rows_deleted": 0,
           "cap_deleted": [], "orphans_deleted": [], "usage_mb": None}
    eng = history.engine()

    with eng.connect() as con:
        expired = [r[0] for r in con.execute(select(E.c.run_id).where(E.c.status == "active", E.c.expires_at < now))]
        snaps = [r[0] for r in con.execute(select(E.c.run_id).where(
            E.c.status == "active", E.c.snaps_deleted.is_(False), E.c.snaps_expires_at < now))]
    for rid in expired:
        rep["expired_runs"].append(rid)
        if not dry_run:
            st.delete_run(rid)
            with eng.begin() as con:
                con.execute(update(E).where(E.c.run_id == rid).values(status="expired", pinned=False, snaps_deleted=True))
    for rid in snaps:
        if rid in expired:
            continue
        rep["snapshots_deleted"].append(rid)
        if not dry_run:
            st.delete_snapshots(rid)
            with eng.begin() as con:
                con.execute(update(E).where(E.c.run_id == rid).values(snaps_deleted=True))

    cutoff = now - timedelta(days=METRICS_DAYS)
    with eng.connect() as con:
        old = [r[0] for r in con.execute(select(E.c.id).where(E.c.created_at < cutoff))]
    rep["metrics_rows_deleted"] = len(old)
    if old and not dry_run:
        with eng.begin() as con:
            con.execute(delete(E).where(E.c.id.in_(old)))

    # Tope de almacenamiento: lo mas antiguo primero, sin tocar lo fijado.
    limit = MAX_STORAGE_MB * 1024 * 1024
    sizes = st.sizes()
    usage = sum(sizes.values())
    if usage > limit:
        with eng.connect() as con:
            candidates = [r[0] for r in con.execute(select(E.c.run_id).where(
                E.c.status == "active", E.c.pinned.is_(False)).order_by(E.c.created_at))]
        for rid in candidates:
            if usage <= limit or len(rep["cap_deleted"]) >= MAX_CAP_DELETES:
                break
            rep["cap_deleted"].append(rid)
            usage -= sizes.get(rid, 0)   # el almacen tarda en actualizar sus cifras
            if not dry_run:
                st.delete_run(rid)
                with eng.begin() as con:
                    con.execute(update(E).where(E.c.run_id == rid).values(status="expired", snaps_deleted=True))
    rep["usage_mb"] = round(usage / 1024 / 1024, 2)

    if orphans:
        with eng.connect() as con:
            active = {r[0] for r in con.execute(select(E.c.run_id).where(E.c.status == "active"))}
        for rid in st.list_run_ids():
            if rid not in active:
                rep["orphans_deleted"].append(rid)
                if not dry_run:
                    st.delete_run(rid)
    return rep
