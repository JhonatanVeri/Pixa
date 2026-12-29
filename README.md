<p align="center"><img src="docs/brand/banner.png" alt="Pixa" width="100%"></p>

# Pixa

> Zoom sin pixelado con Gauss-Seidel

Proyecto Final · Algoritmos Numéricos para Ingeniería (167403) · Universidad de Pamplona · **Variación 4 (Grupo 4)**.

Amplía una foto 2× (experimental 3× y 4×) calculando los píxeles nuevos con un **Gauss-Seidel propio** (sin `cv2.inpaint` ni interpolación de OpenCV como resultado) y lo compara con vecino más cercano, bilineal y bicúbica.

## Arquitectura

![Arquitectura de alto nivel de Pixa](docs/arquitectura-alto-nivel.png)

<details>
<summary>Versión alternativa con flechas por flujo (generada con código)</summary>

![Arquitectura de alto nivel de Pixa, versión alternativa](docs/arquitectura.png)

Líneas continuas: peticiones y datos. Líneas punteadas: automatización (CI/CD, despliegue, limpieza). Se regenera con `python scripts/make_architecture.py`.

</details>

<details>
<summary>Versión en texto (Mermaid)</summary>

```mermaid
flowchart LR
    U["Usuario / Navegador<br/>(perfil y foto en localStorage)"]
    V["Vercel · CDN<br/>React 18 + Vite"]

    subgraph R["Render · FastAPI (Python 3.12, Uvicorn)"]
        direction TB
        API["API REST<br/>/api/zoom · /runs · /convergence<br/>/scales · /refine · /history · /health"]
        CORE["Núcleo numérico<br/>rejilla y máscara B · Gauss-Seidel (Numba)<br/>MSE · PSNR · SSIM · referencias OpenCV"]
        SVC["Servicios<br/>experimentos · historial (SQLAlchemy)<br/>almacenamiento · política de limpieza"]
        API --> CORE
        API --> SVC
    end

    N[("Neon<br/>PostgreSQL")]
    C[("Cloudinary<br/>fuente · resultado · capturas")]

    GH["GitHub · rama main"]
    CI["ci.yml<br/>ruff · pytest · build · commitlint"]
    CL["cleanup.yml<br/>autoborrado cada hora"]
    WU["warmup.yml<br/>ping antes de una demo"]

    U -->|HTTPS| V
    V -->|"API REST · CORS solo Vercel"| API
    SVC -->|"PostgreSQL · DATABASE_URL"| N
    SVC -->|"Archivos · CLOUDINARY_URL"| C
    C -. "HTTP 307: capturas al navegador" .-> U

    GH -. "push a main: despliegue" .-> V
    GH -. "push a main: despliegue" .-> R
    GH -. "pull requests" .-> CI
    CL -. borra .-> N
    CL -. borra .-> C
    WU -. ping .-> R
```

Líneas continuas: peticiones y datos. Líneas punteadas: automatización (CI/CD, limpieza, despliegue).

</details>

| Carpeta | Contenido |
|---|---|
| `backend/app/core` | Rejilla y máscara B, solver Gauss-Seidel, métricas (MSE, PSNR, SSIM), referencias OpenCV |
| `backend/app/services` | Ejecución de experimentos, historial (SQLAlchemy), almacenamiento (Cloudinary/local), limpieza |
| `backend/app/routes.py` | API REST (`/docs` muestra Swagger) |
| `frontend/` | Interfaz React: comparador, iteraciones, convergencia, escalas, refinamiento, historial, teoría |
| `scripts/cleanup.py` | Autoborrado (lo ejecuta GitHub Actions) |
| `.github/workflows` | `ci.yml`, `cleanup.yml`, `warmup.yml` |

## Modelo entidad-relación

```mermaid
erDiagram
    experiments {
        integer id PK
        varchar run_id
        datetime created_at
        varchar kind
        varchar image
        varchar mode
        integer src_w
        integer src_h
        integer out_w
        integer out_h
        integer scale
        varchar channel
        integer vecinos
        float eps_s
        integer max_iter
        integer iterations
        boolean converged
        float time_s
        float unknown_pct
        float mse
        float psnr
        float ssim
        float nearest_mse
        float nearest_psnr
        float bilinear_mse
        float bilinear_psnr
        text summary_json
        datetime expires_at
        datetime snaps_expires_at
        boolean snaps_deleted
        varchar status
        boolean pinned
    }
```

## Desarrollo local

```bash
# Backend (http://127.0.0.1:8000)
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload
# Frontend (http://localhost:5173, proxy a /api)
cd frontend && npm install && npm run dev
# Pruebas
cd backend && pip install -r requirements-dev.txt && python -m pytest -q
```

Sin `DATABASE_URL` ni `CLOUDINARY_URL` usa SQLite y disco local (`backend/data`). Ver `.env.example`; para usar un `backend/.env`, añade `--env-file .env` a `uvicorn`.

## Resultados y análisis

Pruebas en modo **evaluar**: cada foto se recorta a múltiplo de 12, se reduce a la mitad (quedándose con 1 píxel de cada 2×2), se reconstruye al doble y se compara con la original. Se reproduce con:

```bash
python scripts/pruebas.py                       # fotos de imagenes_prueba/
python scripts/pruebas.py mi_foto1.jpg mi_foto2.jpg
```

Genera en `resultados/`: `tabla.csv` y `tabla.md` (todas las corridas), `convergencia_<foto>.png` y `comparacion_<foto>.png`.

> Las cifras de abajo son de las dos fotos de ejemplo del repositorio. Hay que repetirlas con las fotos propias del equipo antes de la entrega.

### Calidad frente a los otros métodos (2×)

| Foto | Método | MSE | PSNR (dB) | SSIM |
|---|---|---:|---:|---:|
| astronauta | Pixelado (vecino más cercano) | 224.91 | 24.61 | 0.876 |
| astronauta | Bilineal (OpenCV) | 72.86 | 29.51 | 0.945 |
| astronauta | Bicúbica (OpenCV) | 64.45 | 30.04 | 0.951 |
| astronauta | **Gauss-Seidel, 4 vecinos** | **95.06** | **28.35** | **0.927** |
| astronauta | Gauss-Seidel, 8 vecinos | 116.39 | 27.47 | 0.911 |
| cafe | Pixelado (vecino más cercano) | 195.84 | 25.21 | 0.792 |
| cafe | Bilineal (OpenCV) | 74.64 | 29.40 | 0.892 |
| cafe | Bicúbica (OpenCV) | 72.69 | 29.52 | 0.896 |
| cafe | **Gauss-Seidel, 4 vecinos** | **85.20** | **28.83** | **0.879** |
| cafe | Gauss-Seidel, 8 vecinos | 95.59 | 28.33 | 0.867 |

(Gauss-Seidel con ε_s = 0.01 %. OpenCV se usa solo como referencia, alineado a la misma rejilla: el píxel pequeño (i, j) cae en (2i, 2j).)

### Efecto de la tolerancia ε_s (4 vecinos)

| Foto | ε_s | Iteraciones | Tiempo (s) | PSNR (dB) |
|---|---:|---:|---:|---:|
| astronauta | 1 % | 52 | 1.00 | 28.351 |
| astronauta | 0.1 % | 63 | 0.57 | 28.351 |
| astronauta | 0.01 % | 72 | 0.61 | 28.351 |
| cafe | 1 % | 13 | 0.05 | 28.827 |
| cafe | 0.1 % | 17 | 0.06 | 28.827 |
| cafe | 0.01 % | 21 | 0.08 | 28.827 |

Los tiempos dependen del equipo y de la carga del momento; el primero puede incluir además la preparación de Numba.

![Convergencia](resultados/convergencia_astronauta.png)
![Comparación](resultados/comparacion_astronauta.png)

### Qué se observa

1. **Mejora clara frente al pixelado.** Gauss-Seidel supera al vecino más cercano en 3.6 a 3.7 dB de PSNR, con mejor SSIM, en las dos fotos.
   La bilineal y la bicúbica quedan por encima de Gauss-Seidel (0.6 a 1.7 dB): ponderan según la distancia y están pensadas para ampliar.
2. **4 vecinos supera a 8.** Con 8, el promedio incluye las diagonales y suaviza más; en estas fotos eso aleja el resultado de la original (0.5 a 0.9 dB menos), aunque converge en menos iteraciones.
3. **La tolerancia cambia las iteraciones, no la imagen.** Bajar ε_s de 1 % a 0.01 % añade entre 8 y 20 iteraciones, pero el PSNR no cambia en tres decimales. El motivo está en la gráfica de la derecha: el cambio absoluto por vuelta ya es menor que 0.5 niveles de gris hacia la iteración 10 y menor que 0.001 hacia la 25. El criterio relativo ε_a tarda más porque en píxeles casi negros un cambio mínimo es un porcentaje enorme. Por eso la parada por ε_a es conservadora.
4. **Convergencia geométrica.** El cambio absoluto cae de forma casi lineal en escala logarítmica, como se espera de un método iterativo que converge. Con 8 vecinos cae más rápido.

### Limitaciones

- La imagen ampliada no puede superar **1.5 millones de píxeles**, para no agotar la memoria del servidor. Si se excede, usa una foto más pequeña o un factor menor.
- En bordes muy marcados queda un **punteado fino**: los píxeles originales se conservan exactos y los nuevos son un promedio de sus vecinos, así que alternan. Las métricas mejoran, pero a gran aumento el efecto se ve.
- Es un promedio de vecinos (Laplace discreto), no un modelo de bordes: no recupera detalle que la foto reducida no tiene.
- Las métricas dependen de cómo se reduce la foto (aquí, tomando 1 de cada 2 píxeles). Con otra reducción las cifras cambian.
- En el modo **ampliar** no hay original contra la cual medir, por lo que no se calculan MSE, PSNR ni SSIM.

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
[Conventional Commits](https://www.conventionalcommits.org/): `feat`, `fix`, `refactor`, `test`, `docs`, `ci`, `chore`. El CI lo valida en los PR. Flujo de ramas, revisión y pull requests en [CONTRIBUTING.md](CONTRIBUTING.md).

## Equipo
Jhonatan Vera · Suley Suárez ([@suleysuarez](https://github.com/suleysuarez)) · Oliver Balaguera ([@oliverBalaguera](https://github.com/oliverBalaguera))
