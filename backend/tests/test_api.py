import io
import os
import tempfile

_TMP = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_TMP, "t.db").replace("\\", "/")
os.environ["ZOOMGS_MEDIA"] = os.path.join(_TMP, "media")

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.services import runs

client = TestClient(app)


def photo_bytes(h=96, w=96):
    y, x = np.mgrid[0:h, 0:w]
    img = np.stack([127 + 100 * np.sin(x / 8), 127 + 100 * np.cos(y / 10), (x + y) * 255 / (h + w)], axis=2)
    buf = io.BytesIO()
    Image.fromarray(img.astype(np.uint8)).save(buf, "PNG")
    return buf.getvalue()


def post_zoom(**over):
    data = {"mode": "evaluar", "scale": "2", "eps_s": "0.1", "max_iter": "500", "vecinos": "4", "channel": "rgb"}
    data.update({k: str(v) for k, v in over.items()})
    return client.post("/api/zoom", data=data, files={"file": ("t.png", photo_bytes(), "image/png")})


def test_zoom_flow_and_images():
    r = post_zoom()
    assert r.status_code == 200, r.text
    s = r.json()
    assert s["info"]["out_size"] == [96, 96]
    assert s["info"]["unknown_pct"] == 75.0
    assert s["metrics"]["gs"]["mse"] < s["metrics"]["nearest"]["mse"]
    assert s["snapshots"][0] == 0 and s["snapshots"][-1] == s["iterations"]
    for name in ("gs", "nearest", "bilinear", "small", "mask", "original", "error_gs"):
        assert client.get(f"/api/runs/{s['id']}/image/{name}").headers["content-type"] == "image/png"
    assert client.get(f"/api/runs/{s['id']}/iter/{s['iterations']}").status_code == 200


def test_ampliar_mode_has_no_metrics():
    s = post_zoom(mode="ampliar", scale=3).json()
    assert s["metrics"] is None
    assert s["info"]["out_size"] == [3 * 96, 3 * 96]


def test_gray_channel_and_validation():
    assert post_zoom(channel="gray").status_code == 200
    assert post_zoom(scale=7).status_code == 400
    assert post_zoom(vecinos=5).status_code == 400
    assert client.post("/api/zoom", data={"mode": "evaluar"}).status_code == 400


def test_refine_convergence_scales_history_export():
    s = post_zoom().json()
    ref = client.post(f"/api/runs/{s['id']}/refine", json={"eps_s": 0.01, "max_iter": 500, "vecinos": 8})
    assert ref.status_code == 200 and ref.json()["parent_id"] == s["id"]
    conv = client.post(f"/api/runs/{s['id']}/convergence", json={"tolerances": [1, 0.1, 0.01]}).json()["results"]
    assert [c["iterations"] for c in conv] == sorted(c["iterations"] for c in conv)
    sc = client.post(f"/api/runs/{s['id']}/scales", json={"scales": [2, 3, 4]}).json()["results"]
    assert [x["unknown_pixels"] > 0 for x in sc] == [True] * 3
    h = client.get("/api/history").json()
    assert len(h) >= 2
    assert client.get("/api/history/export?format=csv").content.startswith(b"\xef\xbb\xbf")
    assert client.get("/api/history/export?format=xlsx").status_code == 200
    assert client.delete("/api/history").json()["ok"] is True
    assert client.get("/api/history").json() == []


def test_unknown_run():
    assert client.get("/api/runs/nope").status_code == 404


def test_rehydrate_after_restart_and_iter_from_storage():
    s = post_zoom().json()
    runs._RUNS.clear()                       # simula un reinicio del servidor
    r = client.get(f"/api/runs/{s['id']}")
    assert r.status_code == 200 and r.json()["metrics"]["gs"]["mse"] == s["metrics"]["gs"]["mse"]
    runs._RUNS.clear()
    assert client.get(f"/api/runs/{s['id']}/iter/{s['iterations']}").status_code == 200
    runs._RUNS.clear()
    assert client.post(f"/api/runs/{s['id']}/convergence", json={"tolerances": [1]}).status_code == 200


def test_pin_limit_and_unpin():
    s = post_zoom().json()
    assert client.post(f"/api/runs/{s['id']}/pin", json={"pinned": True}).status_code == 200
    assert client.get(f"/api/runs/{s['id']}").json()["pinned"] is True
    assert client.post(f"/api/runs/{s['id']}/pin", json={"pinned": False}).status_code == 200


def test_health_informa_almacenamiento_y_base_de_datos():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["storage"] in ("local", "cloudinary", "error")
    assert body["db"] in ("sqlite", "postgresql")
