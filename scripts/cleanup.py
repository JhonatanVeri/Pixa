"""Limpieza de imagenes y metadatos (la ejecuta GitHub Actions cada hora).

Uso:  python scripts/cleanup.py [--dry-run] [--orphans]
Requiere DATABASE_URL, CLOUDINARY_URL y ZOOMGS_ENV=prod en el entorno.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.cleanup import run_cleanup  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="solo informa, no borra")
    ap.add_argument("--orphans", action="store_true", help="tambien borra huerfanos del almacen")
    args = ap.parse_args()
    print(json.dumps(run_cleanup(dry_run=args.dry_run, orphans=args.orphans), indent=2, default=str))
