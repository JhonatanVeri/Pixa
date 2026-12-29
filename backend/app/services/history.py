"""Historial de experimentos y metadatos de corridas (SQLAlchemy).

* Local / tests: SQLite (``backend/data/history.db``).
* Produccion: PostgreSQL en Neon, con ``DATABASE_URL=postgresql://...``.
"""
import csv
import io
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    delete,
    func,
    insert,
    inspect,
    select,
    text,
    update,
)

DEFAULT_SQLITE = Path(__file__).resolve().parents[2] / "data" / "history.db"
_engine = None
metadata = MetaData()

experiments = Table(
    "experiments", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("run_id", String(32), unique=True, index=True),
    Column("created_at", DateTime, index=True),
    Column("kind", String(20)), Column("image", String(255)), Column("mode", String(10)),
    Column("src_w", Integer), Column("src_h", Integer), Column("out_w", Integer), Column("out_h", Integer),
    Column("scale", Integer), Column("channel", String(5)), Column("vecinos", Integer),
    Column("eps_s", Float), Column("max_iter", Integer), Column("iterations", Integer),
    Column("converged", Boolean), Column("time_s", Float), Column("unknown_pct", Float),
    Column("mse", Float), Column("psnr", Float), Column("ssim", Float),
    Column("nearest_mse", Float), Column("nearest_psnr", Float),
    Column("bilinear_mse", Float), Column("bilinear_psnr", Float),
    Column("summary_json", Text),
    Column("expires_at", DateTime, index=True),
    Column("snaps_expires_at", DateTime),
    Column("snaps_deleted", Boolean, default=False),
    Column("status", String(10), default="active"),     # active | expired
    Column("pinned", Boolean, default=False),
    Column("owner", String(64), index=True),                  # huella del navegador que la creo
)

EXPORT_COLUMNS = [
    "id", "created_at", "kind", "image", "mode", "src_w", "src_h", "out_w", "out_h", "scale", "channel",
    "vecinos", "eps_s", "max_iter", "iterations", "converged", "time_s", "unknown_pct",
    "mse", "psnr", "ssim", "nearest_mse", "nearest_psnr", "bilinear_mse", "bilinear_psnr", "status", "run_id",
]
PUBLIC_COLUMNS = EXPORT_COLUMNS + ["expires_at", "pinned"]


def now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _url() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        path = Path(os.environ.get("ZOOMGS_DB", DEFAULT_SQLITE))
        path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{path}"
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def engine():
    global _engine
    if _engine is None:
        _engine = create_engine(_url(), pool_pre_ping=True, pool_recycle=240)  # Neon se suspende al estar inactivo
        metadata.create_all(_engine)
        # create_all no toca tablas que ya existen: las bases anteriores no tienen la columna
        if "owner" not in {c["name"] for c in inspect(_engine).get_columns("experiments")}:
            with _engine.begin() as con:
                con.execute(text("ALTER TABLE experiments ADD COLUMN owner VARCHAR(64)"))
    return _engine


def reset_engine():
    """Para pruebas: vuelve a leer DATABASE_URL."""
    global _engine
    if _engine is not None:
        _engine.dispose()
    _engine = None


def record(summary: dict, expires_at: datetime, snaps_expires_at: datetime, owner: Optional[str] = None) -> None:
    m = summary.get("metrics") or {}
    gs, ne, bi = m.get("gs", {}), m.get("nearest", {}), m.get("bilinear", {})
    p, i = summary["params"], summary["info"]
    values = dict(
        run_id=summary["id"], created_at=now(), kind="refinamiento" if summary.get("parent_id") else "zoom",
        image=summary["name"], mode=summary["mode"], src_w=i["src_size"][0], src_h=i["src_size"][1],
        out_w=i["out_size"][0], out_h=i["out_size"][1], scale=p["scale"], channel=p["channel"],
        vecinos=p["vecinos"], eps_s=p["eps_s"], max_iter=p["max_iter"], iterations=summary["iterations"],
        converged=bool(summary["converged"]), time_s=summary["time"], unknown_pct=i["unknown_pct"],
        mse=gs.get("mse"), psnr=gs.get("psnr"), ssim=gs.get("ssim"),
        nearest_mse=ne.get("mse"), nearest_psnr=ne.get("psnr"), bilinear_mse=bi.get("mse"), bilinear_psnr=bi.get("psnr"),
        summary_json=json.dumps(summary), expires_at=expires_at, snaps_expires_at=snaps_expires_at,
        snaps_deleted=False, status="active", pinned=False, owner=owner,
    )
    with engine().begin() as con:
        con.execute(insert(experiments).values(**values))


def _row_dict(row, columns) -> dict:
    d = {c: row._mapping[c] for c in columns}
    for k, v in d.items():
        if isinstance(v, datetime):
            d[k] = v.isoformat(timespec="seconds")
    return d


def list_owned(owner: Optional[str], limit: Optional[int] = None, offset: int = 0) -> list:
    """Experimentos de un navegador; sin identificador no se devuelve nada."""
    if not owner:
        return []
    cols = [experiments.c[c] for c in PUBLIC_COLUMNS]
    with engine().connect() as con:
        query = select(*cols).where(experiments.c.owner == owner).order_by(experiments.c.id.desc())
        rows = con.execute(query.limit(limit).offset(offset)).fetchall()
    return [_row_dict(r, PUBLIC_COLUMNS) for r in rows]


def get_row(run_id: str) -> Optional[dict]:
    with engine().connect() as con:
        row = con.execute(select(experiments).where(experiments.c.run_id == run_id)).fetchone()
    if row is None:
        return None
    d = dict(row._mapping)
    d["summary"] = json.loads(d.pop("summary_json") or "{}")
    return d


def count_pinned(owner: Optional[str] = None) -> int:
    """Fijados activos: todos, o los de un navegador."""
    where = [experiments.c.pinned.is_(True), experiments.c.status == "active"]
    if owner:
        where.append(experiments.c.owner == owner)
    with engine().connect() as con:
        return con.execute(select(func.count()).select_from(experiments).where(*where)).scalar_one()


def set_pinned(run_id: str, pinned: bool, expires_at: datetime) -> None:
    with engine().begin() as con:
        con.execute(update(experiments).where(experiments.c.run_id == run_id).values(pinned=pinned, expires_at=expires_at))


def clear() -> None:
    with engine().begin() as con:
        con.execute(delete(experiments))


def delete_row(run_id: str) -> None:
    with engine().begin() as con:
        con.execute(delete(experiments).where(experiments.c.run_id == run_id))


def _texto_seguro(v):
    """Excel ejecuta como formula el texto que empieza asi (p. ej. el nombre de un archivo)."""
    if isinstance(v, str) and v.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + v
    return v


def export(fmt: str, owner: Optional[str]) -> tuple:
    rows = list_owned(owner)
    data = [[_texto_seguro(r.get(c)) for c in EXPORT_COLUMNS] for r in rows]
    if fmt == "xlsx":
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "experimentos"
        ws.append(EXPORT_COLUMNS)
        for r in data:
            ws.append(r)
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "historial.xlsx"
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(EXPORT_COLUMNS)
    w.writerows(data)
    return buf.getvalue().encode("utf-8-sig"), "text/csv", "historial.csv"


def pin_expiry(days: int) -> datetime:
    return now() + timedelta(days=days)
