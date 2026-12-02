<p align="center"><img src="docs/brand/banner.svg" alt="Gauss Lens" width="100%"></p>

# Gauss Lens

> Zoom sin pixelado con Gauss-Seidel

Proyecto Final · Algoritmos Numéricos para Ingeniería (167403) · Universidad de Pamplona · **Variación 4 (Grupo 4)**.

Amplía una foto 2× (experimental 3× y 4×) calculando los píxeles nuevos con un **Gauss-Seidel propio** (sin `cv2.inpaint` ni interpolación de OpenCV como resultado) y lo compara con vecino más cercano, bilineal y bicúbica.

## Arquitectura

```
Vercel (React + Vite) ──► Render (FastAPI) ──► Neon (PostgreSQL: historial y metadatos)
                                          └──► Cloudinary (fuente, resultado y capturas)
GitHub Actions: CI en cada PR · autoborrado cada hora
```

| Carpeta | Contenido |
|---|---|
| `backend/app/core` | Rejilla y máscara B, solver Gauss-Seidel, métricas (MSE, PSNR, SSIM), referencias OpenCV |
| `backend/app/services` | Ejecución de experimentos, historial (SQLAlchemy), almacenamiento (Cloudinary/local), limpieza |
| `backend/app/routes.py` | API REST (`/docs` muestra Swagger) |
| `frontend/` | Interfaz React: comparador, iteraciones, convergencia, escalas, refinamiento, historial, teoría |
| `scripts/cleanup.py` | Autoborrado (lo ejecuta GitHub Actions) |
| `.github/workflows` | `ci.yml`, `cleanup.yml`, `warmup.yml` |

## Desarrollo local

```bash
# Backend (http://127.0.0.1:8000)
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
# Frontend (http://localhost:5173, proxy a /api)
cd frontend && npm install && npm run dev
# Pruebas
cd backend && python -m pytest -q
```

Sin `DATABASE_URL` ni `CLOUDINARY_URL` usa SQLite y disco local (`backend/data`). Ver `.env.example`.

## Política de autoborrado

| Qué | Vida |
|---|---|
| Foto fuente y resultado Gauss-Seidel | 24 h (14 días si se **fija**, máx. 30 fijados) |
| Capturas de iteraciones (≤ 12 por corrida) | 2 h |
| Comparaciones (pixelado, bilineal…) | No se guardan: se regeneran desde la fuente |
| Filas de métricas (Neon) | 90 días; al vencer la imagen queda `status = expired` |
| Tope de almacenamiento | 500 MB: se borra primero lo más viejo no fijado |

`cleanup.yml` corre cada hora (y a diario limpia huérfanos). Primero borra en Cloudinary y luego marca la fila, así un fallo se completa en la siguiente ejecución. Admite `workflow_dispatch` con `dry_run`.
Las rutas llevan el entorno (`zoomgs/prod/<run_id>/…`), así que la limpieza de producción nunca toca desarrollo.

## Despliegue

1. **Neon:** crea el proyecto y copia la cadena *pooled* (`sslmode=require`).
2. **Cloudinary:** copia `CLOUDINARY_URL` del dashboard.
3. **Render:** *New → Blueprint* sobre este repo (`render.yaml`). Define `DATABASE_URL`, `CLOUDINARY_URL` y `CORS_ORIGINS`. Despliega solo cuando pasa el CI.
4. **Vercel:** importa la carpeta `frontend`, define `VITE_API_URL` con la URL de Render.
5. **GitHub → Settings → Secrets → Actions:** `DATABASE_URL` y `CLOUDINARY_URL`.

### Restricciones de los planes gratuitos
Render se duerme a los 15 min (usar `warmup.yml` antes de la demo) y tiene 512 MB de RAM y disco efímero; Neon se suspende por inactividad; Cloudinary no tiene caducidad automática (por eso existe el autoborrado); los cron de GitHub pueden retrasarse y se desactivan tras 60 días sin actividad en el repo.

## Usabilidad y accesibilidad
Tema **claro / oscuro / automático** (se guarda en el navegador y respeta `prefers-color-scheme`). Las 10 heurísticas de Nielsen, aplicadas:

| Heurística | Cómo se cumple |
|---|---|
| 1. Visibilidad del estado | Aviso de «Calculando…», aviso de servidor despertando tras 6 s, confirmación «Listo: N iteraciones en X s», hora de borrado de las imágenes |
| 2. Lenguaje del usuario | Etiquetas en español y textos de ayuda bajo cada parámetro (ε<sub>s</sub>, vecindad, modo) |
| 3. Control y libertad | Botón **Cancelar** durante el cálculo, **Restablecer** parámetros, desfijar resultados |
| 4. Consistencia | Mismos controles segmentados, botones y colores en todas las pestañas |
| 5. Prevención de errores | Se valida tipo y tamaño de la foto antes de enviar, el botón se desactiva sin foto, límites en los campos numéricos, aviso si la combinación es muy pesada, confirmación al borrar el historial |
| 6. Reconocer en vez de recordar | Resumen de los parámetros usados sobre cada resultado, ejemplos de fotos listos |
| 7. Flexibilidad | `Ctrl+Enter` ejecuta, flechas cambian de pestaña y mueven los deslizadores |
| 8. Diseño minimalista | Una pestaña por tarea, métricas destacadas y detalle bajo demanda |
| 9. Recuperación de errores | Mensajes claros con causa probable y botón **Reintentar** |
| 10. Ayuda y documentación | Pestaña **Teoría**, pie con atajos, este README |

Accesibilidad: enlace «Saltar al contenido», roles ARIA de pestañas, regiones `aria-live`, foco visible, contraste revisado en ambos temas y respeto de `prefers-reduced-motion`.

## Convención de commits
[Conventional Commits](https://www.conventionalcommits.org/): `feat`, `fix`, `refactor`, `test`, `docs`, `ci`, `chore`. El CI lo valida en los PR.

## Equipo
Jhonatan Vera · Suley Suárez ([@suleysuarez](https://github.com/suleysuarez)) · Oliver Balaguera ([@oliverBalaguera](https://github.com/oliverBalaguera))
