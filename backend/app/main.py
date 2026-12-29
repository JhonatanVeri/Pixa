"""Aplicacion FastAPI: zoom 2x sin pixelado con Gauss-Seidel.

Ejecutar desde backend/:  uvicorn app.main:app --reload
Si existe frontend/dist (npm run build) tambien se sirve la interfaz en "/".
"""
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .routes import router
from .services.limits import Busy

app = FastAPI(title="Pixa API", version="1.0.0",
              description="Variacion 4: ampliacion de imagenes sin pixelado resolviendo Gauss-Seidel")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"]
    + [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()],
    allow_origin_regex=os.environ.get("CORS_ORIGIN_REGEX") or None,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.exception_handler(Busy)
def busy(request, exc):
    return JSONResponse({"detail": "El servidor está ocupado. Intenta de nuevo en un minuto."}, status_code=429,
                        headers={"Retry-After": "60"})

DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
