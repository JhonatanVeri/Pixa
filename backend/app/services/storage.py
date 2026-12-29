"""Almacenamiento de imagenes: Cloudinary en produccion, disco local en desarrollo.

Estructura de ``public_id``:  zoomgs/<entorno>/<run_id>/<nombre>
  nombre = source | gs | iter_<k>
El entorno (ZOOMGS_ENV = dev | prod) evita que la limpieza de produccion toque otros datos.
Este modulo no depende de OpenCV para poder usarse desde el script de limpieza.
"""
import os
import shutil
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

ENV = os.environ.get("ZOOMGS_ENV", "dev")
PREFIX = f"zoomgs/{ENV}"


CLOUD_TYPES = ("authenticated", "upload")  # "upload": lo subido antes, publico


def ext_for(name: str) -> str:
    return "jpg" if name.startswith("iter_") else "png"


class LocalStorage:
    """Guarda en backend/data/media (o ZOOMGS_MEDIA). Solo para desarrollo y pruebas."""
    cloud = False

    def __init__(self):
        self.root = Path(os.environ.get("ZOOMGS_MEDIA", Path(__file__).resolve().parents[2] / "data" / "media")) / ENV

    def _path(self, run_id, name):
        return self.root / run_id / f"{name}.{ext_for(name)}"

    def put(self, run_id: str, name: str, data: bytes) -> None:
        p = self._path(run_id, name)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def get(self, run_id: str, name: str) -> Optional[bytes]:
        p = self._path(run_id, name)
        return p.read_bytes() if p.exists() else None

    def delete_run(self, run_id: str) -> None:
        shutil.rmtree(self.root / run_id, ignore_errors=True)

    def delete_snapshots(self, run_id: str) -> None:
        for p in (self.root / run_id).glob("iter_*"):
            p.unlink(missing_ok=True)

    def sizes(self) -> Dict[str, int]:
        """Bytes que ocupa cada corrida."""
        return {r: sum(p.stat().st_size for p in (self.root / r).rglob("*") if p.is_file()) for r in self.list_run_ids()}

    def list_run_ids(self) -> List[str]:
        return [p.name for p in self.root.iterdir() if p.is_dir()] if self.root.exists() else []


class CloudinaryStorage:
    cloud = True

    def __init__(self):
        import cloudinary  # noqa: F401  (lee CLOUDINARY_URL del entorno)
        import cloudinary.api
        import cloudinary.uploader
        import cloudinary.utils

        self.cl = cloudinary
        self.uploader = cloudinary.uploader
        self.api = cloudinary.api

    def _pid(self, run_id, name):
        return f"{PREFIX}/{run_id}/{name}"

    def put(self, run_id: str, name: str, data: bytes) -> None:
        self.uploader.upload(
            data, public_id=self._pid(run_id, name), resource_type="image", type="authenticated",
            overwrite=True, invalidate=True, tags=["zoomgs", ENV, f"run:{run_id}"],
        )

    def url(self, run_id: str, name: str, type: str = "authenticated") -> str:
        """URL firmada. Solo la usa el servidor: al navegador nunca se le entrega."""
        return self.cl.utils.cloudinary_url(
            self._pid(run_id, name), type=type, sign_url=True, secure=True, format=ext_for(name),
        )[0]

    def get(self, run_id: str, name: str) -> Optional[bytes]:
        for type in CLOUD_TYPES:
            try:
                with urllib.request.urlopen(self.url(run_id, name, type), timeout=20) as r:
                    return r.read()
            except Exception:
                continue
        return None

    def _delete(self, prefix: str) -> None:
        for type in CLOUD_TYPES:
            self.api.delete_resources_by_prefix(prefix, type=type, invalidate=True)

    def delete_run(self, run_id: str) -> None:
        self._delete(f"{PREFIX}/{run_id}/")

    def delete_snapshots(self, run_id: str) -> None:
        self._delete(f"{PREFIX}/{run_id}/iter_")

    def sizes(self) -> Dict[str, int]:
        """Bytes que ocupa cada corrida, contando solo las carpetas de este proyecto y entorno."""
        sizes = {}
        for type in CLOUD_TYPES:
            cursor = None
            while True:
                res = self.api.resources(type=type, prefix=PREFIX + "/", max_results=500, next_cursor=cursor)
                for r in res.get("resources", []):
                    parts = r["public_id"].split("/")
                    if len(parts) >= 4:
                        sizes[parts[2]] = sizes.get(parts[2], 0) + int(r.get("bytes", 0))
                cursor = res.get("next_cursor")
                if not cursor:
                    break
        return sizes

    def list_run_ids(self) -> List[str]:
        return sorted(self.sizes())


_storage = None


def get_storage():
    global _storage
    if _storage is None:
        _storage = CloudinaryStorage() if os.environ.get("CLOUDINARY_URL") else LocalStorage()
    return _storage


def reset_storage():
    global _storage
    _storage = None
