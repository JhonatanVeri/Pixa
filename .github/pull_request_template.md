## ¿Qué cambia y por qué?

<!-- Una o dos frases. El título del PR debe seguir Conventional Commits: tipo(alcance): descripción -->

## Tipo de cambio

- [ ] `feat` funcionalidad nueva
- [ ] `fix` corrección de un error
- [ ] `refactor` / `style` sin cambio de comportamiento
- [ ] `test` / `docs` / `ci` / `chore`

## Cómo se probó

<!-- Qué ejecutaste y qué viste. Si es de interfaz, pega una captura (modo claro y oscuro). -->

## Lista de comprobación

- [ ] `ruff` y `pytest` pasan en `backend/`
- [ ] `npm run build` pasa en `frontend/`
- [ ] No hay claves ni archivos `.env` en el diff
- [ ] Si toqué el algoritmo: corrí `python scripts/pruebas.py` y las métricas no empeoran sin motivo
- [ ] Si cambié algo que ve el usuario: se entiende con teclado y funciona en modo claro y oscuro
- [ ] Actualicé el README o la documentación si hacía falta

## Despliegue

- [ ] Necesita variables de entorno nuevas (Render o Vercel): <!-- cuáles -->
- [ ] Necesita un redeploy manual
