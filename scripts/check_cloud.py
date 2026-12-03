"""Comprueba la conexion a Neon (PostgreSQL) y a Cloudinary sin imprimir secretos.

Uso (PowerShell, desde la raiz del repo):
    $env:DATABASE_URL  = Read-Host "DATABASE_URL"      # Read-Host no queda en el historial
    $env:CLOUDINARY_URL = Read-Host "CLOUDINARY_URL"
    python scripts/check_cloud.py

Crea las tablas en la base de datos (si no existen) y sube/descarga/borra una imagen minima de prueba.
"""
import os
import struct
import sys
import uuid
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))


def tiny_png() -> bytes:
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"\x00\xff\x00\x00"  # 1 pixel rojo
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def check_db() -> bool:
    from sqlalchemy import text

    from app.services import history

    url = os.environ.get("DATABASE_URL", "")
    if not url:
        print("[BD]  DATABASE_URL no esta definida (se usaria SQLite local).")
        return False
    try:
        with history.engine().connect() as con:
            version = con.execute(text("select version()")).scalar_one()
        print(f"[BD]  OK  -> {history.engine().dialect.name} | {str(version)[:60]}")
        print("[BD]  Tablas creadas/verificadas: experiments")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"[BD]  ERROR -> {type(e).__name__}: {str(e).splitlines()[0][:160]}")
        print("      Revisa: cadena 'pooled', ?sslmode=require y que el usuario/clave sean los de Neon.")
        return False


def check_cloudinary() -> bool:
    if not os.environ.get("CLOUDINARY_URL"):
        print("[IMG] CLOUDINARY_URL no esta definida (se usaria disco local).")
        return False
    try:
        import cloudinary.api
        import cloudinary.uploader

        cloudinary.api.ping()
        pid = f"zoomgs/check/{uuid.uuid4().hex[:8]}"
        cloudinary.uploader.upload(tiny_png(), public_id=pid, overwrite=True, invalidate=True)
        cloud = cloudinary.config().cloud_name
        url = f"https://res.cloudinary.com/{cloud}/image/upload/{pid}.png"
        from urllib.request import urlopen

        with urlopen(url, timeout=20) as r:
            size = len(r.read())
        cloudinary.api.delete_resources([pid], invalidate=True)
        usage = cloudinary.api.usage().get("storage", {})
        print(f"[IMG] OK  -> cloud '{cloud}': subida, descarga ({size} bytes) y borrado correctos")
        print(f"[IMG] Almacenamiento usado segun la API: {usage.get('usage', '?')} bytes")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"[IMG] ERROR -> {type(e).__name__}: {str(e).splitlines()[0][:160]}")
        print("      Revisa: formato cloudinary://API_KEY:API_SECRET@CLOUD_NAME y que no tenga espacios.")
        return False


if __name__ == "__main__":
    ok = [check_db(), check_cloudinary()]
    sys.exit(0 if all(ok) else 1)
