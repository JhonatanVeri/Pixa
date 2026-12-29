import os
import tempfile

os.environ.setdefault("ZOOMGS_MEDIA", os.path.join(tempfile.mkdtemp(), "media"))

import pytest
from test_api import client, post_zoom

from app.services import cleanup, limits, runs, storage


@pytest.fixture(autouse=True)
def cuota_limpia():
    limits.reset()


def test_cupo_de_fijados_por_navegador(monkeypatch):
    client.delete("/api/history")
    monkeypatch.setattr(cleanup, "MAX_PINNED_PER_OWNER", 1)
    a, b = post_zoom().json(), post_zoom().json()
    assert client.post(f"/api/runs/{a['id']}/pin", json={"pinned": True}).status_code == 200
    assert client.post(f"/api/runs/{b['id']}/pin", json={"pinned": True}).status_code == 409
    client.delete("/api/history")


def test_un_nombre_larguisimo_se_recorta():
    assert len(runs.make_source("a" * 400 + ".png", client.get("/api/samples/cafe.png").content, "ampliar").name) == 200


@pytest.mark.parametrize("channel", ["rgb", "gray"])
def test_las_imagenes_de_una_corrida_antigua_no_repiten_el_calculo(channel, monkeypatch):
    s = post_zoom(channel=channel).json()
    names = ["original", "small", "nearest", "bilinear", "bicubic", "gs", "mask", "error_gs", "error_nearest"]
    before = {n: client.get(f"/api/runs/{s['id']}/image/{n}").content for n in names}
    runs._RUNS.clear()
    monkeypatch.setattr(runs, "gauss_seidel", lambda *a, **k: pytest.fail("se repitio el calculo"))
    for n in names:
        r = client.get(f"/api/runs/{s['id']}/image/{n}")
        assert r.status_code == 200 and r.content == before[n], n


def test_historial_paginado():
    client.delete("/api/history")
    ids = [post_zoom().json()["id"] for _ in range(3)]
    assert [r["run_id"] for r in client.get("/api/history?limit=2").json()] == ids[::-1][:2]
    assert [r["run_id"] for r in client.get("/api/history?limit=2&offset=2").json()] == ids[:1]
    assert client.get("/api/history?limit=0").status_code == 422


def test_cloudinary_firma_las_urls_y_borra_los_dos_tipos(monkeypatch):
    st = storage.CloudinaryStorage()
    st.cl.config(cloud_name="demo", api_key="1", api_secret="x")
    assert "/demo/image/authenticated/s--" in st.url("abc", "gs")
    borrados = []
    monkeypatch.setattr(st.api, "delete_resources_by_prefix", lambda p, **k: borrados.append(k["type"]))
    st.delete_run("abc")
    assert borrados == ["authenticated", "upload"]
