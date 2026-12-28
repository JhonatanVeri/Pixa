import io
import os
import tempfile

_TMP = tempfile.mkdtemp()
os.environ.setdefault("DATABASE_URL", "sqlite:///" + os.path.join(_TMP, "l.db").replace("\\", "/"))
os.environ.setdefault("ZOOMGS_MEDIA", os.path.join(_TMP, "media"))

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from PIL import Image

from app.main import app
from app.services import cleanup, history, limits
from app.services.storage import get_storage

client = TestClient(app, headers={"X-Pixa-Owner": "c" * 32})


def png(w, h):
    buf = io.BytesIO()
    Image.new("RGB", (w, h), (10, 20, 30)).save(buf, "PNG")
    return buf.getvalue()


def zoom(data, name="t.png"):
    return client.post("/api/zoom", data={"max_iter": "20"}, files={"file": (name, data, "image/png")})


@pytest.fixture(autouse=True)
def cuota_limpia():
    limits.reset()
    yield
    limits.reset()


def test_el_nombre_del_archivo_no_se_exporta_como_formula():
    assert zoom(png(96, 96), "=1+1.png").status_code == 200
    csv = client.get("/api/history/export?format=csv").content.decode("utf-8-sig")
    assert ",'=1+1.png," in csv
    xlsx = client.get("/api/history/export?format=xlsx").content
    celdas = [c for fila in load_workbook(io.BytesIO(xlsx)).active.iter_rows() for c in fila]
    assert any(c.value == "'=1+1.png" for c in celdas) and all(c.data_type != "f" for c in celdas)


def test_rechaza_imagenes_con_demasiados_pixeles():
    r = zoom(png(6000, 5000))
    assert r.status_code == 400 and "megapixeles" in r.json()["detail"]


def test_cuota_por_visitante(monkeypatch):
    monkeypatch.setattr(limits, "PER_CLIENT", 2)
    foto = png(96, 96)
    assert [zoom(foto).status_code for _ in range(3)] == [200, 200, 429]
    assert client.get("/api/history").status_code == 200   # consultar no gasta cuota


def test_con_la_cola_llena_responde_ocupado_sin_bloquear():
    for _ in range(limits.MAX_QUEUE):
        limits._queue.acquire()
    try:
        assert zoom(png(96, 96)).status_code == 429
        assert client.get("/api/health").status_code == 200
    finally:
        for _ in range(limits.MAX_QUEUE):
            limits._queue.release()


def test_el_tope_borra_solo_lo_necesario(monkeypatch):
    history.clear()
    st = get_storage()
    for rid in st.list_run_ids():
        st.delete_run(rid)
    ids = [zoom(png(96, 96)).json()["id"] for _ in range(3)]
    total = sum(st.sizes().values())
    monkeypatch.setattr(cleanup, "MAX_STORAGE_MB", (total - 1) / 1024 / 1024)
    monkeypatch.setattr(type(st), "delete_run", lambda self, rid: None)   # cifras que no se actualizan
    assert cleanup.run_cleanup()["cap_deleted"] == ids[:1]
