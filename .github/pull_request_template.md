## Evidencia rápida

<!-- Pega aquí la salida real de `python scripts/validar.py` y, si aplica, el resumen de las pruebas manuales (navegador, curl, Docker...). Sin datos personales reales ni secretos. -->

```text
$ python scripts/validar.py
(pegar aquí la salida)
```

Closes #

## Resumen del cambio

<!-- 2-3 líneas: qué hace esta PR y por qué. La rama base siempre es `dev`, nunca `main`. -->

## Tipo de cambio

- [ ] `feat`: nueva funcionalidad
- [ ] `fix`: corrección de un error
- [ ] `docs`: documentación, specs o ai-log
- [ ] `chore`: configuración, infraestructura o mantenimiento
- [ ] `test`: pruebas o validador

## Juego de pruebas / Validaciones realizadas

<!-- Marca solo lo que hayas ejecutado de verdad. Si algo no aplica, déjalo sin marcar y explica "No aplica: ..." en Notas. -->

### Comunes a toda PR

- [ ] `python scripts/validar.py` termina sin fallos y su salida está en "Evidencia rápida"
- [ ] La spec está actualizada (o no hacía falta) y sus criterios solo están `[x]` si se probaron
- [ ] `docs/ai-log.md` tiene una entrada nueva para esta tarea
- [ ] Sin secretos, `.env`, claves ni datos personales reales en el diff, la evidencia o las capturas
- [ ] `legacy/` no se ha modificado (el validador lo comprueba frente a `dev`)
- [ ] La rama base de esta PR es `dev` y los cambios corresponden solo a la issue enlazada

### Si la PR toca frontend (`web/`)

- [ ] `node --check web/js/app.js` sin errores
- [ ] Sin `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function`, `document.cookie`, `localStorage` ni `sessionStorage`
- [ ] Sin scripts inline, manejadores `on*`, `style` inline ni recursos externos (CDN, fuentes, imágenes)
- [ ] Probado en navegador: indicar páginas y casos abajo (vacío, inválido, válido, preselección, etc.)
- [ ] Lighthouse en las tres páginas (accesibilidad, buenas prácticas, SEO) si se tocó la web
- [ ] Imágenes nuevas optimizadas (WebP/PNG) y con `width`/`height` (si las hay)

### Si la PR toca Docker, Nginx o n8n (fases 2 y 3)

- [ ] `docker compose config` válido y `docker compose up -d` con los servicios sanos
- [ ] `curl -I`: CSP y cabeceras de seguridad presentes; sin `Access-Control-Allow-*`
- [ ] `OPTIONS`/GET/PUT/DELETE en `/api/...` → 405; ráfaga de peticiones → 429 con `Retry-After`
- [ ] Validación en servidor: datos inválidos o fuera de lista blanca → 400 `{ ok: false, mensaje }` sin efectos
- [ ] Honeypot `website` relleno: no se procesa y queda intento registrado
- [ ] `/.env`, `/.git/config`, `/legacy/...`, `/specs/...`, `/docs/...`, `/webhook/`, `/rest/`, `/n8n/` → 404/403
- [ ] `X-Api-Key` enviada por el cliente no llega a n8n; la secreta solo está en `.env`
- [ ] Workflows exportados a `n8n-workflows/` sin credenciales
- [ ] CV (F3): `.exe`, `.txt`, PDF falso sin firma, 6 MB y nombre con `../` → rechazo o saneado
- [ ] Nada subido se guarda dentro de `web/`

## Cómo se ha probado

<!-- Comandos, páginas, casos y resultados reales. Si algo no se ha podido probar, dilo aquí. -->

- Entorno (navegador / Docker / rama):
- Casos probados y resultado:
- Lo que no se ha podido probar:

## Notas para la revisión y riesgos

<!-- Lo que conviene mirar con calma, "No aplica" de la checklist, dudas abiertas, siguiente paso -->

## Revisión (autor)

- [ ] He leído el diff completo ("Files changed")
- [ ] He comprobado que la evidencia corresponde a lo que hace la PR
- [ ] Los cambios corresponden solo a la issue enlazada
