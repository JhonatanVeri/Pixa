# Guía de contribución

Reglas simples para trabajar en equipo en Pixa sin romper lo que está desplegado.
**`main` es lo que ven Render y Vercel**: todo lo que entra a `main` se publica.

## Flujo de trabajo

1. Actualiza tu copia: `git switch main && git pull`.
2. Crea una rama para **un solo cambio**: `git switch -c feat/nombre-corto`.
3. Haz commits pequeños (ver convención abajo) y súbelos: `git push -u origin feat/nombre-corto`.
4. Abre un **pull request** hacia `main` en GitHub. La plantilla te guía.
5. Espera que el **CI esté en verde** y que **otra persona del equipo** lo revise.
6. Haz *merge* (preferible *Squash and merge* si la rama tiene commits sueltos) y borra la rama.

No subas directo a `main`. Si algo falla en producción, corrige con una rama `fix/...` y un PR corto.

## Nombres de ramas

`tipo/descripcion-corta-en-minusculas`, con el mismo `tipo` de los commits.

| Rama | Para qué |
|---|---|
| `feat/historial-exportable` | Funcionalidad nueva |
| `fix/error-cors` | Corrección de un error |
| `docs/informe-resultados` | Documentación |
| `refactor/panel-parametros` | Reorganizar código sin cambiar el comportamiento |
| `test/convergencia` | Pruebas |
| `ci/actualizar-actions` | Flujos de GitHub Actions |
| `chore/dependencias` | Mantenimiento |

## Convención de commits

Seguimos [Conventional Commits](https://www.conventionalcommits.org/). El CI lo valida en los PR.

```
tipo(alcance opcional): descripción corta en presente (máx. 100 caracteres)

Cuerpo opcional: por qué se hizo el cambio.
```

Tipos: `feat`, `fix`, `refactor`, `style`, `test`, `docs`, `ci`, `chore`.
Alcances habituales: `ui`, `api`, `core`, `scripts`, `readme`, `brand`, `cleanup`.

Ejemplos:

```
feat(ui): modulo de usuario con foto de perfil local
fix(api): permitir el origen de Vercel en CORS
test(core): cubrir el criterio de parada de Gauss-Seidel
```

## Antes de abrir el PR

Desde la raíz del repo:

```bash
# Backend
cd backend && python -m ruff check app tests --select E9,F && python -m pytest -q

# Frontend
cd ../frontend && npm run build
```

Si cambiaste el algoritmo, corre también `python scripts/pruebas.py` y revisa que las métricas de `resultados/` no empeoren sin motivo.

## Revisión de código

Quien revisa comprueba:

- El cambio hace lo que dice el título y nada más.
- Las pruebas pasan y cubren lo nuevo.
- No hay claves, contraseñas ni archivos de `.env` en el diff.
- La interfaz sigue siendo usable con teclado y en modo claro y oscuro.
- El algoritmo sigue siendo **Gauss-Seidel propio**: no se usa `cv2.inpaint` ni interpolación de OpenCV para el resultado (solo como referencia).

## Seguridad

- **Nunca** subas ni pegues en un PR, issue o chat las claves de Neon, Cloudinary o Render. Van en variables de entorno (Render) y en *Secrets* de GitHub.
- Si una clave se expone, **rótala de inmediato** y actualiza Render y los Secrets.
