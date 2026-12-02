"""Historial de experimentos en SQLite + exportacion a CSV / Excel."""
import io
import os
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB_PATH = Path(os.environ.get("ZOOMGS_DB", Path(__file__).resolve().parents[2] / "data" / "history.db"))

COLUMNS = [
    "id", "created_at", "kind", "image", "mode", "src_w", "src_h", "out_w", "out_h", "scale", "channel",
    "vecinos", "eps_s", "max_iter", "iterations", "converged", "time_s", "unknown_pct",
    "mse", "psnr", "ssim", "nearest_mse", "nearest_psnr", "bilinear_mse", "bilinear_psnr", "run_id",
]


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """CREATE TABLE IF NOT EXISTS experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, kind TEXT, image TEXT, mode TEXT,
            src_w INT, src_h INT, out_w INT, out_h INT, scale INT, channel TEXT, vecinos INT,
            eps_s REAL, max_iter INT, iterations INT, converged INT, time_s REAL, unknown_pct REAL,
            mse REAL, psnr REAL, ssim REAL, nearest_mse REAL, nearest_psnr REAL,
            bilinear_mse REAL, bilinear_psnr REAL, run_id TEXT)"""
    )
    return con


def record(summary: dict) -> None:
    m = summary.get("metrics") or {}
    gs, ne, bi = m.get("gs", {}), m.get("nearest", {}), m.get("bilinear", {})
    p, i = summary["params"], summary["info"]
    row = (
        datetime.now().isoformat(timespec="seconds"),
        "refinamiento" if summary.get("parent_id") else "zoom",
        summary["name"], summary["mode"], i["src_size"][0], i["src_size"][1], i["out_size"][0], i["out_size"][1],
        p["scale"], p["channel"], p["vecinos"], p["eps_s"], p["max_iter"], summary["iterations"],
        int(summary["converged"]), summary["time"], i["unknown_pct"],
        gs.get("mse"), gs.get("psnr"), gs.get("ssim"), ne.get("mse"), ne.get("psnr"),
        bi.get("mse"), bi.get("psnr"), summary["id"],
    )
    with _conn() as con:
        con.execute(f"INSERT INTO experiments({','.join(COLUMNS[1:])}) VALUES ({','.join('?' * (len(COLUMNS) - 1))})", row)


def list_all() -> list:
    with _conn() as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM experiments ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def clear() -> None:
    with _conn() as con:
        con.execute("DELETE FROM experiments")


def export(fmt: str) -> tuple:
    df = pd.DataFrame(list_all(), columns=COLUMNS)
    if fmt == "xlsx":
        buf = io.BytesIO()
        df.to_excel(buf, index=False, sheet_name="experimentos")
        return buf.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "historial.xlsx"
    return df.to_csv(index=False).encode("utf-8-sig"), "text/csv", "historial.csv"
