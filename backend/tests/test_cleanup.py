import os
import tempfile
from datetime import timedelta

_TMP = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_TMP, "c.db").replace("\\", "/")
os.environ["ZOOMGS_MEDIA"] = os.path.join(_TMP, "media")

import pytest
from sqlalchemy import update

from app.services import cleanup, history
from app.services.storage import get_storage

E = history.experiments


def make(run_id, *, hours_left, snap_hours_left, pinned=False, age_days=0):
    summ = {"id": run_id, "name": "x.png", "mode": "evaluar", "iterations": 5, "converged": True, "time": 0.1,
            "params": {"scale": 2, "channel": "rgb", "vecinos": 4, "eps_s": 0.1, "max_iter": 10},
            "info": {"src_size": [8, 8], "out_size": [8, 8], "unknown_pct": 75.0}, "metrics": None}
    now = history.now()
    history.record(summ, now + timedelta(hours=hours_left), now + timedelta(hours=snap_hours_left))
    with history.engine().begin() as con:
        con.execute(update(E).where(E.c.run_id == run_id).values(pinned=pinned, created_at=now - timedelta(days=age_days)))
    st = get_storage()
    for n in ("source", "gs", "iter_1"):
        st.put(run_id, n, b"x" * 1000)


@pytest.fixture(autouse=True)
def fresh():
    history.clear()
    yield


def test_expired_and_snapshot_policy():
    make("vencida", hours_left=-1, snap_hours_left=-3)
    make("solo_caps", hours_left=10, snap_hours_left=-1)
    make("vigente", hours_left=10, snap_hours_left=1)
    rep = cleanup.run_cleanup()
    st = get_storage()
    assert rep["expired_runs"] == ["vencida"] and rep["snapshots_deleted"] == ["solo_caps"]
    assert st.get("vencida", "source") is None
    assert st.get("solo_caps", "iter_1") is None and st.get("solo_caps", "gs") is not None
    assert st.get("vigente", "iter_1") is not None
    assert history.get_row("vencida")["status"] == "expired"


def test_dry_run_changes_nothing():
    make("vencida", hours_left=-1, snap_hours_left=-1)
    rep = cleanup.run_cleanup(dry_run=True)
    assert rep["expired_runs"] == ["vencida"]
    assert get_storage().get("vencida", "source") is not None
    assert history.get_row("vencida")["status"] == "active"


def test_old_metrics_orphans_and_cap(monkeypatch):
    make("vieja", hours_left=10, snap_hours_left=10, age_days=100)
    rep = cleanup.run_cleanup()
    assert rep["metrics_rows_deleted"] == 1 and history.get_row("vieja") is None
    get_storage().put("huerfana", "source", b"x")
    assert cleanup.run_cleanup(orphans=True)["orphans_deleted"].count("huerfana") == 1
    make("a", hours_left=10, snap_hours_left=10, age_days=2)
    make("fijada", hours_left=10, snap_hours_left=10, pinned=True, age_days=3)
    monkeypatch.setattr(cleanup, "MAX_STORAGE_MB", 0.0001)
    rep = cleanup.run_cleanup()
    assert "a" in rep["cap_deleted"] and "fijada" not in rep["cap_deleted"]
