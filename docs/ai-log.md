# AI log — registro de tareas realizadas

Este documento es el **registro cronológico de lo que se ha hecho de verdad** en el proyecto.
Sustituye a cualquier documento de progreso separado y se complementa con:

- **GitHub Projects / Issues**: qué queda por hacer y en qué orden (planificación).
- **`specs/`**: qué debe hacer el proyecto y cómo se comprueba (fuente de la verdad).
- **`README.md`**: estado de alto nivel, esquema de carpetas y hoja de ruta.

## Reglas de este registro

1. Una entrada por **tarea** (issue/PR), no por commit suelto. La entrada más reciente va
   **arriba**.
2. Cada entrada se añade en la misma rama y PR de la tarea, antes de pedir la revisión.
3. Solo se anota como hecho lo que se ha ejecutado o comprobado. Si algo no se ha probado, se
   escribe en **Pendiente**.
4. `T-XXX` es un identificador interno del ai-log; no tiene por qué coincidir con el número
   de issue de GitHub.
5. El formato y el flujo están explicados en [`AGENTS.md`](../AGENTS.md) y
   [`docs/flujo-de-trabajo.md`](flujo-de-trabajo.md).
6. Al mergear la PR, el estado de la entrada se actualiza en la siguiente PR que toque
   `docs/ai-log.md` (nunca directamente en `dev`): se anota el commit de squash, se quita de
   **Pendiente** lo ya hecho y se conserva el resto. No se abre una PR solo para actualizar el
   ai-log: los cambios pendientes se acumulan en la siguiente tarea real que lo toque. Las
   PRs de documentación no generan una PR posterior solo para anotar su propio merge.

---

## T-022 · Desactivar las PRs de versión de Dependabot al cerrar el proyecto formativo

- **Fecha**: 2027-01-01
- **Fase**: mantenimiento / cierre (proyecto formativo, sin publicación)
- **Issue**: #41 (etiquetas `documentation` y `prioridad-baja`)
- **Rama**: `chore/41-desactivar-dependabot` (creada desde `dev` en `8609e0e`)
- **PR**: #42 (base `dev`; abierta;
  https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/42)
- **Estado**: abierta y pendiente de revisión y Squash and merge por el autor. Después habrá
  que borrar la rama `chore/41-desactivar-dependabot`, cerrar la issue #41 a mano y abrir la
  PR `dev` → `main` para que el límite 0 llegue a `main`.

**Objetivo**: evitar que Dependabot siga abriendo PRs de versiones nuevas ahora que el
proyecto formativo está acabado, dejando una nota que explique la idea inicial y el motivo
de la desactivación, y actualizar la documentación para que no queden estados
contradictorios.

**Hecho**:
- PR #40 de Dependabot (`nginx:1.30.9-alpine` → `1.31.0-alpine`, rama
  `dependabot/docker/nginx/nginx-1.31.0-alpine`) probada en local: la imagen construía, el
  contenedor quedaba sano (`nginx/1.31.0`), el validador daba 8 OK / 0 avisos / 0 fallos y se
  mantenían CSP, cabeceras, `image/webp`, `text/javascript`, rutas bloqueadas 404 y
  `OPTIONS`/`GET /api/reserva` → 405. Trivy con la misma base de datos: la imagen nueva usa
  Alpine 3.23.4 y empeora de 19 hallazgos y 0 CRITICAL (Alpine 3.24.4) a 281 hallazgos
  (1 CRITICAL, 76 HIGH, 94 MEDIUM, 108 LOW, 2 UNKNOWN; 281 con solución), con
  `CVE-2026-111497` en `brotli-libs 1.2.0-r0` → `1.2.1-r0`. Se cerró sin mergear con un
  comentario explicativo
  (https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/40#issuecomment-8287110468)
  y se borró la rama remota. El entorno local se restauró en `dev` con
  `nginx:1.30.9-alpine` reconstruido y los tres servicios sanos en `127.0.0.1`.
- Issue #41 creada con el contexto, alcance y criterios de aceptación.
- `.github/dependabot.yml`: nota explicativa (la idea inicial era un seguimiento continuado,
  pero una vez acabado el proyecto formativo no aporta y una lista de PRs automáticas sin
  atender daría una imagen de dejadez; se conserva el archivo para poder reactivarlo) y
  `open-pull-requests-limit: 0` en los dos ecosistemas (`docker-compose` en `/` y `docker`
  en `/nginx`).
- Documentación actualizada: `README.md` (árbol, nota de versiones/Dependabot y nueva
  decisión con el cierre de la PR #40), `docs/informe-revision-final.md` (resumen,
  «Actualización posterior (1-ene-2027, issues #40 y #41)» en la sección 3, fila 21, riesgo
  de Dependabot, comprobación del YAML y conclusión), `specs/00-seguridad.md` (leyenda,
  filas 21 y 26, resumen de honestidad y secciones 5), `specs/02-reserva-cita.md` (fila 107 y
  nota de versiones), `specs/03-solicitud-empleo.md` (fila 123 y corrección de la fila 125:
  `gitleaks` ya se pasó en la revisión final de #10) y `specs/README.md` (filas 00 y bullet
  del informe final).
- PR #42 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y `Closes
  #41`, sin marcar la revisión del autor. El primer commit de la rama es `26e1d0d`.

**Archivos**: `.github/dependabot.yml`, `README.md`, `docs/informe-revision-final.md`,
`docs/ai-log.md`, `specs/00-seguridad.md`, `specs/02-reserva-cita.md`,
`specs/03-solicitud-empleo.md` y `specs/README.md`. Sin cambios en `web/`, `legacy/`,
`nginx/`, `docker-compose.yml` ni `n8n-workflows/`; `.env` no aparece en git.

**Comprobado** (en local, sin imprimir secretos):
- `.github/dependabot.yml`: YAML válido con PyYAML (`version: 2`; `docker-compose` en `/` y
  `docker` en `/nginx`; `open-pull-requests-limit: 0` en ambos).
- `python -X utf8 scripts/validar.py`: 8 OK, 0 avisos, 0 fallos (123 enlaces locales
  revisados, 36 archivos de texto revisados, `legacy/` sin cambios frente a `dev`,
  `node --check web/js/app.js` correcto).
- `git diff --check` sin errores; `git status --short` solo muestra los archivos previstos.
- Trivy: resultados de las dos imágenes con la misma base de datos (ver «Hecho»); la caché
  temporal en `F:` se borró al terminar.

**Decisiones**:
- Mantener `.github/dependabot.yml` con una nota y `open-pull-requests-limit: 0` en lugar de
  borrarlo, para conservar la intención y permitir reactivarlo si el proyecto se retoma.
- Cerrar la PR #40 sin mergear y mantener `nginx:1.30.9-alpine`, que tiene un escaneo mucho
  mejor que la versión propuesta. Cualquier actualización futura de imágenes será una tarea
  de mantenimiento aparte, con pruebas y Trivy.
- El cambio de Dependabot solo surte efecto en la rama por defecto (`main`): tras mergear la
  PR de #41 en `dev`, hace falta la PR `dev` → `main` y que el autor la mergee.
- No se publica la web: el proyecto formativo se queda en local.

**Pendiente**:
- Revisión y Squash and merge de la PR de #41 por el autor; después borrar la rama
  `chore/41-desactivar-dependabot`, cerrar la issue #41 a mano y abrir la PR `dev` → `main`
  para que el límite 0 llegue a `main` (el autor la revisa y mergea).
- Mantenimiento futuro de imágenes solo si se retoma el proyecto: actualizar `nginx`,
  Mailpit y n8n y repetir pruebas y Trivy; Dependabot se reactivaría cambiando
  `open-pull-requests-limit` a 5.
- Publicación en producción: no prevista; solo si el autor la pide en una issue nueva.

---

## T-021 · Revisión final de seguridad en local (sin publicación)

- **Fecha**: 2026-12-31 (revisión, documentación y `gitleaks`) y 2027-01-01 (escaneo de
  imágenes con Trivy)
- **Fase**: 3 (revisión final de seguridad en local y documentación)
- **Issue**: #10 (reescrita como «Revisión final de seguridad en local (sin publicación)»,
  etiqueta `prioridad-baja` mantenida)
- **Rama**: `chore/10-revision-final-seguridad`
- **PR**: #38 (base `dev`; squash `8609e0e`, `merged_at=2027-01-01T17:05:34Z`;
  https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/38)
- **Estado**: mergeada (squash `8609e0e`); rama `chore/10-revision-final-seguridad` borrada e
  issue #10 cerrada a mano (`closed_at=2027-01-01T17:07:36Z`). `main` se actualizó con la PR
  #39 `dev` → `main` (merge commit `ec80935`, `merged_at=2027-01-01T17:13:35Z`). Actualizado
  en T-022 según la regla 6.

**Objetivo**: revisar la seguridad del proyecto **en local** (sin publicar la web, por
decisión del autor: es una mutua ficticia y no hay proveedor), con `gitleaks` sobre el
historial, Dependabot, escaneo local de imágenes con Trivy, decisión sobre el residuo SQLite
de n8n, repaso de los 27 requisitos de `specs/00-seguridad.md` y actualización de la
documentación.

**Hecho**:
- Issue #10 reescrita vía API con el título y el cuerpo aprobados por el autor; el alcance
  anterior de «Publicación y producción» pasa a **no previsto / fuera de alcance** (proveedor,
  dominio, HTTPS/HSTS real, certificado, IP/VPN del editor de n8n, SMTP real y secretos de
  producción). La rama se creó desde `dev` en `f56d36a`.
- `gitleaks 8.30.1` (binario temporal fuera del repositorio, no versionado) sobre todo el
  historial con `--all` (24 commits): primera pasada con 4 hallazgos, todos `generic-api-key`
  en `.env.example` y falsos positivos (marcadores `cambia-por-...`); se añadió
  `.gitleaksignore` con sus 4 huellas y su justificación. Segunda pasada: `no leaks found`
  (0 hallazgos, exit 0). Comprobación independiente con Python (sin imprimir valores): los 4
  valores actuales de `.env` tienen 0 coincidencias en el árbol versionado y 0 en
  `git log --all -p --binary`.
- `.github/dependabot.yml` (nuevo): `docker-compose` en `/` y `docker` en `/nginx`, semanal,
  límite de 5 PRs abiertas, sin `github-actions` ni etiquetas; validado con PyYAML 6.0.3 y
  contrastado con la documentación oficial. Matiz honesto: Dependabot lee la configuración de
  la rama por defecto (`main`, 23 commits por detrás de `dev`), así que no actuará hasta que
  la PR `dev` → `main` lleve el archivo a `main`.
- `docker scout` v1.25.0 descartado porque exige iniciar sesión con Docker ID/PAT (no se usaron
  credenciales). Como alternativa se usó `trivy 0.77.0` (release oficial, binario temporal;
  caché y temporales en `F:` porque `C:` se quedó sin espacio; n8n necesitó `--timeout 40m`):
  - `safevita-nginx:local`: 19 hallazgos (9 HIGH, 7 MEDIUM, 3 LOW; 19 con solución; SO Alpine
    3.24.4, `busybox`/`busybox-binsh`/`ssl_client` 1.37.0-r31 y `zlib` 1.3.2-r1).
  - `axllent/mailpit:v1.35.1`: 12 (3 HIGH, 6 MEDIUM, 3 LOW; 12 con solución; SO Alpine 3.25.0,
    `busybox` 1.38.0-r9; binario Go 0).
  - `n8nio/n8n:3.7.6`: 50 (13 HIGH, 28 MEDIUM, 9 LOW; 49 con solución; 23 CVE únicos; 12 del
    SO Alpine 3.25.0 y 38 de dependencias Node.js empaquetadas en la imagen oficial; único
    HIGH sin versión corregida: `promzard` 3.0.1, `CVE-2026-127109`).
  - Total: 81 hallazgos (25 HIGH, 41 MEDIUM, 15 LOW), 80 con solución y 0 CRITICAL.
- Residuo SQLite de n8n (informe F3, sección 4.1): **aceptado y documentado** como limitación
  conocida de n8n 3.7.6 para este alcance (datos ficticios, solo local, sin filas vivas ni
  copia del CV); no se tocó la base real ni los CSV. Recomendación: compactar/`VACUUM` con n8n
  parado o recrear el volumen si se acepta perder los datos locales de prueba, y revisarlo si
  algún día se publica.
- `specs/00-seguridad.md`: leyenda con `Revisión local #10` y `No previsto`; filas 1, 3, 4, 9,
  11, 14, 15, 20, 21, 24, 25, 26 y 27; resumen, regla 9, sección 5 (nueva subsección de la
  revisión final y tabla de pruebas), sección 6 y sección 7 actualizadas.
- Estados desactualizados corregidos: `specs/README.md` (fila 02 —PR #20 mergeada, squash
  `1cf8754`, issue #6 cerrada—, filas 00, 01 y 03, y bullet del informe final),
  `specs/02-reserva-cita.md` (PR #20 mergeada; producción en condicional/no previsto),
  `specs/01-ui-ux.md` (criterios de F2/F3 marcados con evidencia; MIME comprobados con
  `curl -I`: `image/webp` y `text/javascript`, con CSP y sin HSTS) y
  `specs/03-solicitud-empleo.md` (cabecera, issues relacionadas, fuera de alcance y menciones
  de producción/SMTP real).
- `README.md` actualizado (árbol, tabla de rutas, versiones/Dependabot, nota del residuo
  SQLite, estado, hoja de ruta y decisiones sin publicación prevista);
  `docs/flujo-de-trabajo.md` (la tarea de cierre pasa a «Revisión final de seguridad en
  local»); nota histórica al inicio de `docs/informe-seguridad-fase-1.md`, `-2.md` y `-3.md`
  (contenido histórico intacto).
- `docs/informe-revision-final.md` (nuevo): resumen, decisión de no publicar, `gitleaks`,
  Dependabot, Trivy, decisión y recomendación sobre el SQLite, tabla de los 27 requisitos,
  documentación actualizada, riesgos abiertos/no previstos, cómo reproducir y conclusión.
- `docs/ai-log.md`: esta entrada T-021 y actualización de T-020 tras mergear la PR #37 (squash
  `f56d36a`, `merged_at=2026-12-31T16:09:13Z`, rama `docs/36-capturas-video-demo` borrada e
  issue #36 cerrada el 2026-12-31T16:13:16Z) según la regla 6.
- PR #38 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y
  `Closes #10`, sin marcar la revisión del autor.
- **Cierre (anotado en T-022 según la regla 6)**: PR #38 mergeada con squash `8609e0e`
  (`merged_at=2027-01-01T17:05:34Z`), rama borrada e issue #10 cerrada a mano
  (`closed_at=2027-01-01T17:07:36Z`); PR #39 `dev` → `main` mergeada con merge commit
  `ec80935` (`merged_at=2027-01-01T17:13:35Z`). Después, Dependabot abrió la PR #40, que se
  cerró sin mergear, y sus PRs de versión se desactivaron en la issue #41 (T-022).

**Archivos**: `.github/dependabot.yml` (nuevo), `.gitleaksignore` (nuevo),
`docs/informe-revision-final.md` (nuevo), `README.md`, `docs/ai-log.md`,
`docs/flujo-de-trabajo.md`, `docs/informe-seguridad-fase-1.md`,
`docs/informe-seguridad-fase-2.md`, `docs/informe-seguridad-fase-3.md`,
`specs/README.md`, `specs/00-seguridad.md`, `specs/01-ui-ux.md`,
`specs/02-reserva-cita.md`, `specs/03-solicitud-empleo.md`. `web/`, `legacy/`, `nginx/`,
`docker-compose.yml` y `n8n-workflows/` sin cambios; `.env` no aparece en git y los binarios
de `gitleaks`/`trivy` y sus informes JSON quedan fuera del repositorio.

**Comprobado** (en local, con datos ficticios y sin imprimir secretos):
- `python -X utf8 scripts/validar.py`: 8 OK, 0 avisos, 0 fallos (123 enlaces locales
  revisados, 36 archivos de texto sin secretos evidentes, `legacy/` sin cambios frente a
  `dev`, `node --check web/js/app.js` correcto).
- `gitleaks`: primera pasada 4 falsos positivos en `.env.example` (justificados en
  `.gitleaksignore`); segunda pasada `no leaks found` (0 hallazgos, 24 commits). Valores de
  `.env` frente al árbol y al historial: 0 coincidencias.
- Dependabot: YAML válido con PyYAML 6.0.3 (`version: 2`; `docker-compose` en `/` y `docker`
  en `/nginx`).
- Trivy: resultados de la sección «Hecho» (3 imágenes, 81 hallazgos, 0 CRITICAL; el primer
  intento de n8n agotó 15 min y se repitió con `--timeout 40m`).
- `curl -I http://127.0.0.1:8080/assets/centro-barcelona.webp`: 200, `Content-Type:
  image/webp`; `curl -I http://127.0.0.1:8080/js/app.js`: `Content-Type: text/javascript`;
  ambos con CSP, `X-Content-Type-Options: nosniff` y sin HSTS.
- `git diff --check` sin errores; `git status --short` solo muestra los archivos previstos de
  la issue #10; `web/`, `legacy/`, `nginx/`, `docker-compose.yml` y `n8n-workflows/` sin
  cambios.

**Decisiones**:
- No se publica la web: la revisión se cierra en local y todo lo que depende de producción
  real queda «no previsto / fuera de alcance». Si algún día se decide publicar, se abrirá una
  issue nueva con ese alcance.
- No se actualizan las imágenes en #10 para no cambiar el stack ya probado en las fases 2 y 3;
  los hallazgos de Trivy se documentan y se recomienda una tarea de mantenimiento (o revisar
  las PRs de Dependabot) para actualizar imágenes, reconstruir y repetir las pruebas.
- El residuo SQLite de n8n se acepta y documenta como limitación conocida de n8n 3.7.6 para
  este alcance, con recomendación de mantenimiento; no se hace `VACUUM` de la base real ni se
  tocan los CSV.
- Dependabot para `docker-compose` y `docker` (lo más conveniente para un repositorio público
  sin workflows); sin Docker Scout por exigir credenciales.
- `main` se actualizará con `dev` mediante una PR `dev` → `main` cuando el autor mergee la PR
  de #10 (no se mergea sin el autor). La PR de #10 se abrirá hacia `dev` con la plantilla y
  sin marcar la revisión del autor.

**Pendiente**:
- Mantenimiento de imágenes: actualizar `nginx`, Mailpit y n8n (incluida la dependencia
  `promzard` 3.0.1 sin versión corregida) y repetir las pruebas de las fases 2 y 3. Las PRs
  de versión de Dependabot se desactivaron en la issue #41 tras cerrar la PR #40 sin mergear
  (ver T-022).
- Publicación en producción: no prevista; solo si el autor la pide en una issue nueva (con
  proveedor, HTTPS/HSTS real, IP/VPN, SMTP real, secretos de producción y revisión del
  residuo SQLite).
- Opción B de la demo («un comando»): fase 4, solo si el autor la pide en otra issue.

---

## T-019 · Demo de la fase 3 (opción A): guion, guía de capturas y script de apoyo

- **Fecha**: 2026-12-31
- **Fase**: 3 (documentación)
- **Issue**: #34
- **Rama**: `docs/34-demo`
- **PR**: #35 (base `dev`; squash `68029f0`, `merged_at=2026-12-31T13:13:06Z`;
  https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/35)
- **Estado**: mergeada (actualizado en T-020 según la regla 6); rama `docs/34-demo` borrada;
  issue #34 cerrada. Las capturas y el vídeo se completaron en T-020 (issue #36).

**Objetivo**: preparar la demo de la fase 3 (opción A) como issue de documentación aparte:
guion de 2–4 minutos, datos ficticios fijos, guía muy detallada de capturas y de vídeo,
carpeta `docs/demo/` para capturas ligeras y script de apoyo `scripts/demo_empleo.py`, sin
tocar `web/`, `legacy/`, Nginx, Compose ni workflows, y sin simular una demo en el frontend.

**Hecho**:
- `docs/demo.md`: qué enseña y qué no la demo; preparación (checklist, escritorio, navegador,
  terminal, qué no enseñar); datos ficticios fijos para la escena de éxito (Ana) y de error
  forzado 415 (Elena); resultados esperados (alerta de éxito sin código, `EMP-XXXXXX` en
  red/Mailpit/CSV, correos, CSV enmascarado, logs, 1 CSP, 0 CORS, sin `X-Api-Key`); guion
  minuto a minuto de 3:15 y versión corta de 2:00; guía paso a paso de capturas en Windows con
  Recortes (14 capturas previstas, reglas de tamaño y formato); guía del vídeo
  (Game Bar/PowerPoint/OBS, enlace externo, fuera del repo); texto de narración; comandos
  `curl` de seguridad opcionales; limpieza y checklist. Enlaza
  [`docs/informe-seguridad-fase-3.md`](informe-seguridad-fase-3.md), que ya está en `dev` tras
  mergear la PR #33.
- `docs/demo/README.md` (nuevo): propósito de la carpeta, estado (0 capturas y vídeo
  pendiente), reglas de datos ficticios, formato y peso (≤250 KB por captura y ≤3 MB en
  total), tabla de las 14 capturas previstas con estado `Pendiente`, apartado de vídeo con
  marcador de enlace y comando de comprobación de pesos. Sin imágenes falsas ni pesadas.
- `scripts/demo_empleo.py` (nuevo): `preparar` crea en `demo-local/` (ignorado por git) un PDF
  válido de 872 bytes con la marca `MARCA-FICTICIA-DEMO-SAFEVITA-2026`
  (`cv-ana-ficticio.pdf`) y un `.exe` inerte de 27 bytes con cabecera `MZ` y texto ficticio
  (`cv-malicioso.exe`); `limpiar` vacía Mailpit (`DELETE /api/v1/messages`), borra
  `empleo.csv` de prueba y `/tmp/n8nDataTableUploads` de n8n; no toca `reservas.csv`, no hace
  `VACUUM` de la base real ni borra `demo-local/`. Solo biblioteca estándar; no lee ni imprime
  `.env` ni claves.
- `.gitignore`: añadido `demo-local/`.
- `README.md`: demo en la lista de documentación del Estado, `docs/demo.md`,
  `docs/demo/README.md` y `scripts/demo_empleo.py` en el árbol, filas de `docs/` y `scripts/`
  de la tabla y sección «Demo de la fase 3 (opcional)» con `preparar` y `limpiar`.
- `specs/README.md`: bullet de `docs/demo.md` y `docs/demo/` en «Informes y seguimiento».
- `docs/ai-log.md`: esta entrada T-019 y actualización de T-018 tras el merge de la PR #33
  (squash `a848eac`), según la regla 6; T-017 ya se actualizó en la PR #33.
- Rama `docs/34-demo` rebasada sobre `dev` tras mergear la PR #33 (`a848eac`); conflicto de
  `specs/README.md` resuelto conservando los bullets de F2, F3 y demo. `README.md` y
  `docs/ai-log.md` se fusionaron solos.
- `specs/README.md`, `specs/03-solicitud-empleo.md` y `README.md`: actualizadas las
  referencias a la issue #9 como PR #33 mergeada (antes «pendiente de revisión»).
- PR #35 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y del
  script y `Closes #34`.
- Actualización tras merge (regla 6, en T-020): PR #35 mergeada con squash `68029f0`
  (`merged_at=2026-12-31T13:13:06Z`); rama `docs/34-demo` borrada en remoto; issue #34
  cerrada. Las capturas y el vídeo se completaron en la issue #36 (T-020).

**Archivos**: `.gitignore`, `scripts/demo_empleo.py` (nuevo), `docs/demo.md` (nuevo),
`docs/demo/README.md` (nuevo), `README.md`, `specs/README.md`,
`specs/03-solicitud-empleo.md`, `docs/ai-log.md`. `web/` y `legacy/` sin cambios; sin cambios
en `nginx/`, `docker-compose.yml` ni `n8n-workflows/`.

**Comprobado** (en local, sin imprimir secretos):
- `python -X utf8 scripts/demo_empleo.py preparar` → `demo-local/cv-ana-ficticio.pdf`
  (872 bytes, `%PDF-1.4`, `startxref` válido, marca ficticia presente) y
  `demo-local/cv-malicioso.exe` (27 bytes, `MZ` + texto ficticio). `git status` no muestra
  `demo-local/` (ignorado).
- `python -X utf8 scripts/demo_empleo.py limpiar` → exit 0; Mailpit vaciado (0 mensajes),
  `empleo.csv` de prueba eliminado y `/tmp/n8nDataTableUploads` eliminado; `reservas.csv` y
  la base de datos de n8n sin tocar (sin `VACUUM`); `demo-local/` conservado.
- `git rebase origin/dev` tras mergear la PR #33 (`a848eac`): los dos commits de la demo
  reaplicados sobre `dev`; conflicto en `specs/README.md` resuelto conservando los bullets de
  F2, F3 y demo; `README.md` y `docs/ai-log.md` se fusionaron solos.
- `python -X utf8 scripts/validar.py` (tras el rebase) → 8 OK, 0 avisos, 0 fallos (87 enlaces
  locales revisados, 34 archivos de texto sin secretos evidentes, `legacy/` sin cambios frente
  a `dev`, `node --check web/js/app.js` correcto).
- `git diff --check` sin errores; `git status --short` solo muestra los archivos previstos de
  esta tarea y no muestra `demo-local/`.

**Decisiones**:
- La demo es la opción A (guion + capturas/vídeo que graba el autor); no se simula en el
  frontend ni se publica demo pública. La opción B («un comando») es fase 4 y queda para otra
  issue si el autor la pide.
- La rama `docs/34-demo` se creó desde `dev` (`5d2ceba`) y se rebasó sobre `dev` tras mergear
  la PR #33 (squash `a848eac`); el conflicto de `specs/README.md` se resolvió conservando los
  bullets de los informes F2 y F3 y el de la demo. `docs/demo.md` ya enlaza
  [`docs/informe-seguridad-fase-3.md`](informe-seguridad-fase-3.md), que está en `dev`.
- Las capturas y el vídeo los graba el autor en su máquina con el entorno real; el agente
  solo prepara guion, documentación, script de apoyo y guía. El vídeo no se versiona: enlace
  externo. *(Decisión superada en T-020: el autor aprobó adjuntar el vídeo en `docs/demo/`,
  ≤4 MB y sin alojamiento externo; las capturas reales las grabó el autor y el agente montó el
  vídeo con voz sintética es-ES y rótulos.)*
- Los resultados esperados de la demo se tomaron del E2E real de la issue #9 (Chromium 152,
  `web/` sin cambios): la alerta de éxito muestra «Candidatura recibida» y el texto de acuse,
  sin el código `EMP-XXXXXX`.
- `T-018` se actualiza aquí tras el merge de la PR #33 (squash `a848eac`, rama
  `test/9-pruebas-fase-3` borrada, issue #9 cerrada y tarjeta en «Hecho»), cumpliendo la regla
  6 del ai-log; T-017 ya se actualizó en la PR #33.

**Pendiente**:
- Issue #10: producción y revisión final de seguridad.
- Opción B de la demo («un comando»): fase 4, solo si el autor la pide en otra issue.

---

## T-020 · Capturas reales y vídeo adjunto de la demo de la fase 3 (opción A)

- **Fecha**: 2026-12-31
- **Fase**: 3 (documentación y demo)
- **Issue**: #36
- **Rama**: `docs/36-capturas-video-demo`
- **PR**: #37 (base `dev`; squash `f56d36a`, `merged_at=2026-12-31T16:09:13Z`;
  https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/37)
- **Estado**: mergeada (squash `f56d36a`); rama `docs/36-capturas-video-demo` borrada en
  remoto automáticamente e issue #36 cerrada con comentario (2026-12-31T16:13:16Z).
  Actualizado en T-021 según la regla 6.

**Objetivo**: añadir a `docs/demo/` las 15 capturas reales seleccionadas del autor y el vídeo
montado de la demo de la fase 3 (opción A), y actualizar la documentación para reflejar que el
vídeo se adjunta al repositorio sin alojamiento externo, por decisión del autor. La issue #34
y la PR #35 ya estaban mergeadas (squash `68029f0`) con el guion, la guía y el script de apoyo.

**Hecho**:
- 15 capturas reales copiadas a `docs/demo/` con numeración secuencial `01`–`15` (portada,
  servicios, validar, limpiar, «Trabaja con nosotros», formulario de Ana, CV adjunto, éxito,
  bandeja Mailpit, aviso a RRHH, acuse, workflow de empleo y las tres capturas del error de
  Elena). Las demás capturas originales del autor no se versionan.
- Optimización de las dos capturas que superaban 250 KB: `01-portada.png` (original
  `2-Portada-1.png`, 696.060 B → 187.557 B) y `05-trabaja-con-nosotros.png` (original
  `3-Trabaja con nosotros-1.png`, 260.016 B → 67.383 B), ambas guardadas como PNG de 256
  colores; el resto son copias exactas. Total de capturas: 15 archivos, 1.186.063 bytes
  (1,19 MB); la mayor es `15-error-415.png` con 245.249 B (≤250 KB por captura y ≤3 MB en
  total).
- Vídeo copiado a `docs/demo/demo-fase-3-safevita.mp4`: 2.893.624 bytes (2,76 MiB / 2,89 MB),
  3:05.00, 1920×1080, 15 fps, H.264 High (`yuv420p`) y AAC mono a 44,1 kHz; SHA-256
  `36DFDE3EB257C029C1D95805FFF89295E8E5DAE7341E256266BD04D6FE128711`. Montaje de 17
  diapositivas con las 15 capturas reales y dos paneles con salida real del entorno local
  (fila enmascarada de `empleo.csv` con `EMP-ATYQX7` y logs del rechazo 415 con
  `archivo_firma`), voz sintética Microsoft Helena es-ES y rótulos; sin narración humana. No
  es una grabación de pantalla ni una demo simulada. El autor lo vio y lo aceptó («fantástico»;
  voz mejorable pero válida).
- `docs/demo.md`: estado y enlaces actualizados; regla del vídeo dentro del repositorio
  (≤4 MB) separada de las capturas (≤250 KB / ≤3 MB); error forzado documentado con
  `cv-falso.pdf` (copia de `cv-malicioso.exe` con extensión `.pdf`, cabecera MZ, 27 bytes) y
  `415 archivo_firma`, que es lo que muestran las capturas y el vídeo (se conserva la
  alternativa antigua de la consola solo como prueba de `archivo_extension`); sección 4 con el
  guion real de las 17 diapositivas y sus tiempos; tabla 5.4 con las 15 capturas incluidas,
  pesos, nombres y las 12 capturas no incluidas con su motivo; sección 5.5 con el montaje
  adjunto y cómo sustituirlo; revisión, checklist y «qué no hacer» actualizados.
- `docs/demo/README.md`: reescrito con estado real, reglas de capturas y vídeo, tabla de las
  15 capturas incluidas (origen, peso, optimización), capturas no incluidas, ficha del vídeo
  (formato, SHA-256, contenido, revisión), decisión del autor sin alojamiento externo y
  comando de comprobación de pesos con los valores esperados.
- `README.md`: estado, árbol de carpetas, tabla de rutas, sección «Demo de la fase 3
  (opcional)», hoja de ruta y decisiones actualizados (15 capturas, vídeo adjunto de 3:05,
  `cv-falso.pdf` y sin alojamiento externo).
- `specs/README.md`: bullet de la demo actualizado con las capturas y el vídeo adjunto.
- `docs/ai-log.md`: esta entrada T-020 y actualización de T-019 tras su merge (squash
  `68029f0`, `merged_at=2026-12-31T13:13:06Z`, rama `docs/34-demo` borrada, issue #34 cerrada)
  según la regla 6.

**Archivos**: `docs/demo/` (15 PNG nuevos y `demo-fase-3-safevita.mp4` nuevo),
`docs/demo/README.md`, `docs/demo.md`, `README.md`, `specs/README.md`, `docs/ai-log.md`.
`web/`, `legacy/`, `nginx/`, `docker-compose.yml` y `n8n-workflows/` sin cambios;
`demo-local/` no aparece en git.

**Comprobado** (en local, con datos ficticios y sin imprimir secretos):
- Pesos con `Get-ChildItem`/`Measure-Object` y Pillow: 15 PNG abiertos y legibles; máximo
  245.249 B (`15-error-415.png`), total 1.186.063 B; vídeo 2.893.624 B (≤4.000.000 B) y
  SHA-256 del archivo copiado coincide con el generado. Dimensiones originales entre 570×152
  y 1279×860; las dos optimizadas conservan 991×900 y 930×746.
- Vídeo comprobado con `ffmpeg`: duración 00:03:05.00, vídeo H.264 High 1920×1080 a 15 fps y
  audio AAC mono 44,1 kHz, sin errores de reproducción; se revisaron las 17 diapositivas y
  fotogramas extraídos en los segundos 5, 30, 60, 90, 120, 150, 180 y 183,5. El autor vio el
  vídeo completo y lo aceptó.
- `python -X utf8 scripts/validar.py`: 8 OK, 0 avisos, 0 fallos (94 enlaces locales
  revisados, 34 archivos de texto sin secretos evidentes, `legacy/` sin cambios frente a
  `dev`, `node --check web/js/app.js` correcto).
- `git diff --check` sin errores; `git status --short` solo muestra los archivos previstos de
  la issue #36 y no muestra `demo-local/`, `.env` ni secretos.
- Revisión visual de las capturas incluidas y de los paneles del vídeo: solo datos ficticios
  de Ana y Elena, código `EMP-ATYQX7`, sin `.env`, claves, correos personales ni
  notificaciones.

**Decisiones**:
- El vídeo se adjunta al repositorio en `docs/demo/demo-fase-3-safevita.mp4` (≤4 MB), sin
  servidores externos, por indicación expresa del autor; sustituye la regla de la issue #34
  que lo dejaba fuera. Las capturas mantienen su límite propio (≤250 KB cada una; ≤3 MB en
  total) y el vídeo se mide aparte (≤4 MB).
- Es un montaje de diapositivas con capturas reales, voz sintética es-ES y rótulos, no una
  grabación de pantalla con ratón; el autor aceptó la voz sintética como mejorable pero
  válida. Los paneles de `empleo.csv` y de logs del 415 usan salida real del entorno local
  porque las capturas `7-*` de terminal no mostraban el rechazo; no se inventaron imágenes.
- Las capturas se renombraron de forma secuencial `01`–`15` y se actualizaron todas las
  referencias; las originales del autor no se tocan y las no incluidas quedan documentadas con
  su motivo.
- El error forzado real de esta demo se hizo con `cv-falso.pdf` (extensión `.pdf`, cabecera
  MZ) y produjo `415` con `campos:["archivo_firma"]`; se documenta así en `docs/demo.md` en
  lugar de `archivo_extension`. El script `demo_empleo.py` no cambia en esta issue: sigue
  creando `cv-malicioso.exe` y la copia a `cv-falso.pdf` se hace con `Copy-Item` (documentado).
- T-019 se actualiza aquí tras el merge de la PR #35 (squash `68029f0`, rama `docs/34-demo`
  borrada, issue #34 cerrada), cumpliendo la regla 6 del ai-log.

**Pendiente**:
- Issue #10: revisión final de seguridad en local (en curso en T-021).
- Opción B de la demo («un comando»): fase 4, solo si el autor la pide en otra issue.

**Actualización tras merge (regla 6, en T-021)**: PR #37 mergeada con squash `f56d36a`
(`merged_at=2026-12-31T16:09:13Z`); la rama remota `docs/36-capturas-video-demo` ya no existe
(GitHub la borró al mergear) e issue #36 cerrada con comentario
(`issues/36#issuecomment-8259772434`, `state_reason=completed`, 2026-12-31T16:13:16Z).

---

## T-017 · Backend de solicitud de empleo: Nginx/Compose, workflow n8n y pruebas 6.1–6.3

- **Fecha**: 2026-12-30
- **Fase**: 3
- **Issue**: #8
- **Rama**: `feat/8-empleo-workflow`
- **PR**: #32 (base `dev`; squash `5d2ceba`, `merged_at=2026-12-30T20:16:13Z`)
- **Estado**: mergeada (actualizado en T-018 según la regla 6); rama `feat/8-empleo-workflow`
  borrada; issue #8 cerrada

**Objetivo**: implementar el backend de `POST /api/empleo` según la spec 03 aprobada:
Nginx/Compose con `API_KEY_EMPLEO`, workflow n8n de empleo exportado sin secretos,
credenciales, validación de campos y CV, correos, CSV enmascarado y pruebas de servidor de
los criterios 6.1, 6.2 y 6.3, sin tocar `web/` ni `legacy/`.

**Hecho**:
- Infraestructura: `API_KEY_EMPLEO` en `.env.example` y `docker-compose.yml` (solo Nginx la
  recibe; `NGINX_ENVSUBST_FILTER` cubre `API_KEY_RESERVA|API_KEY_EMPLEO`); `location =
  /api/empleo` en `nginx/templates/default.conf.template` con zona propia `api_empleo`
  (5r/m, burst 3, `nodelay`, `limit_conn` 10), `client_max_body_size 6m`,
  `client_body_buffer_size 6m`, solo `POST` multipart con boundary, `X-Api-Key` inyectada,
  `Cookie` vacía, CORS cerrado, CSP de n8n oculta, timeouts 5s/60s/60s, `error_page`
  normalizados (405/413/415/429, `400 422` → 400 del contrato, `401 403 404 500 502 503 504`
  → 502) y log `safevita` sin query string, User-Agent ni cuerpos; rutas `/api/...`
  desconocidas → 404 JSON; el resto de 404 no sirve cabeceras CORS.
- Workflow `Mutua SafeVita - Solicitud de empleo` (15 nodos) en
  `n8n-workflows/solicitud-empleo.json`: export limpio (42.074 bytes, `active: false`,
  `settings.executionOrder: v1`, sin credenciales, sin `webhookId`, sin secretos; `jsCode`
  idéntico a los nodos desplegados). Nodos: `Webhook empleo` →
  `Validar solicitud de empleo` → `¿Es honeypot?` / `Responder honeypot`; `¿Es válida?` /
  `Responder error`; `Crypto aleatorio` → `Leer CSV empleo` → `Preparar candidatura` →
  `Enviar aviso RRHH` → `Enviar acuse` → `Preparar escritura CSV` → `Escribir CSV` →
  `Responder OK`; errores controlados → `Responder 502`. El CV viaja como `cvBase64` en el
  JSON de la ejecución y `Preparar candidatura` reconstruye el binario con
  `this.helpers.prepareBinaryData(...)` como `CV-<32 hex>.<ext>`.
- Validación: honeypot `website`; unicidad y tamaño del CV (0 → 400, >5.242.880 → 413);
  campos de texto, listas blancas de 14 puestos, franjas, `privacidad=acepto`, `hora`
  opcional, `perfil_url` con parser propio (sin `new URL`), `mensaje`; nombre original con
  defensa en profundidad; extensión/MIME/firma/DOCX (ZIP64 rechazado, entradas
  `[Content_Types].xml` y `word/document.xml` en el directorio central) → 415 acumulando
  fallos aplicables; extensión no permitida → 415 `archivo_extension`.
- Correos: remitente `rrhh@mutuasafevita.es` con `Reply-To` de RRHH y `emailFormat: both`;
  aviso interno primero con el CV adjunto y acuse después sin adjunto; HTML con `& < > " '`
  escapados, URL como texto, asuntos sin datos del candidato; textos de vacíos.
- CSV `/home/node/.n8n/safevita/empleo.csv`: 11 columnas, máscaras de email, teléfono,
  mensaje y URL, `recibido_en` en `Europe/Madrid`, código `EMP-XXXXXX` con alfabeto sin
  ambiguos y muestreo por rechazo único frente al CSV.
- Credenciales locales: Header Auth `SafeVita - Empleo X-Api-Key` (asignada a
  `Webhook empleo`) y SMTP `SafeVita - Mailpit local` reutilizada en los dos nodos de
  correo; workflow local publicado y activo. `API_KEY_EMPLEO` rotada en la prueba de
  rotación (nueva clave en `.env`, credencial de n8n y Nginx; la antigua ya no vale).
- Documentación: `specs/03-solicitud-empleo.md` actualizada con los hechos comprobados
  (retención real del CV en `storage`/`/tmp` temporal, `hora` opcional, comportamiento real
  del nombre del archivo, `webhookId`, respuestas y logs, importación limpia) y criterios
  6.1, 6.2 y 6.3 marcados `[x]`; `README.md` (estado, árbol, cómo levantar, sección nueva
  «Workflow de empleo en n8n», hoja de ruta y decisiones); `specs/README.md` fila de la spec
  03; T-016 actualizada tras el merge de su PR (regla 6 del ai-log).
- PR #32 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y de las
  pruebas y `Closes #8` (las PRs a `dev` no cierran la issue solas); mergeada después con
  squash `5d2ceba` (ver Estado).

**Archivos**: `.env.example`, `docker-compose.yml`, `nginx/templates/default.conf.template`,
`n8n-workflows/solicitud-empleo.json`, `specs/03-solicitud-empleo.md`, `README.md`,
`specs/README.md`, `docs/ai-log.md`. `web/` y `legacy/` sin cambios.

**Comprobado** (todo en local, con datos ficticios y sin imprimir secretos):
- `pruebas_http_empleo.py` (6.1): 114 comprobaciones, 0 fallos (`docker compose config`,
  `.env.example`, `envsubst`, `nginx -t`, métodos, `Content-Type`, 6 MiB, ráfaga y 429 con
  `Retry-After`, `X-Api-Key: falsa`, CORS, CSP única, rutas internas, cabeceras, honeypot).
- `pruebas_validacion_empleo.py` (6.2): 329 comprobaciones, 0 fallos (campos, listas,
  privacidad, `perfil_url`, mensaje y XSS, honeypot, archivo ausente/doble/0 bytes,
  extensiones/MIME/firma/DOCX, 5 MiB exactos, 5,5 MiB → 413 de n8n, >6 MiB → 413 de Nginx,
  nombres originales reales, marcador único ausente de `n8n_data`, `storage` y `/tmp`,
  `n8nEventLog.log` sin marca ni PII).
- `pruebas_exito_empleo.py` (6.3): 165 comprobaciones, 0 fallos (éxito, 2 correos y adjunto
  exacto, escapado HTML, CSV y persistencia tras `down`/`up -d`, logs sin datos, Mailpit
  parado → 502, CSV en solo lectura → 502 y correos ya enviados, n8n parado → 502 y
  recuperación, `execution_entity`/`execution_data` `(0,0)`, sin `CV-*` ni original en
  contenedores, `/var/cache/nginx` vacío, regresión de `/api/reserva`).
- `probar_import_limpio.py`: 30 comprobaciones, 0 fallos (importación del JSON en un volumen
  nuevo con `n8nio/n8n:3.7.6`: `Successfully imported 1 workflow`, 15 nodos, `jsCode`
  intacto, inactivo, sin credenciales ni `webhookId`).
- `probar_readme_import.py`: 15 comprobaciones, 0 fallos (el one-liner del README añade un
  `webhookId` UUID válido a la copia temporal sin tocar el JSON versionado; la copia importa
  en un volumen limpio, conserva el `webhookId` y sigue inactiva; `publish:workflow` sin
  credenciales falla con la validación esperada de los tres nodos que las necesitan).
- `pruebas_rotacion_empleo.py`: 32 comprobaciones, 0 fallos (clave antigua directa → 403,
  sin clave → 403, clave nueva directa con formulario inválido → 400, nueva por Nginx con
  `X-Api-Key: falsa` → 200 `EMP-XXXXXX`, CSV 4→5, +2 correos, adjunto exacto, BD `(0,0)`,
  `storage` vacío, logs sin claves).
- Sonda ad-hoc de multipart mal formado (fuera de la suite): directo a n8n con clave válida,
  cuerpo vacío o `--X--` → 400 del workflow; truncado o basura sin boundary real → 400
  `The submitted form data could not be parsed.` de n8n; por Nginx los dos → 400 JSON del
  contrato.
- `vm_nodos.js` (harness local de los nodos Code): 251 comprobaciones, 0 fallos.
- `python -X utf8 scripts/validar.py`: 8 OK, 0 avisos, 0 fallos (salida en la PR);
  `git diff --check` sin errores.
- Limpieza final del entorno tras las pruebas (18 comprobaciones, 0 fallos): Mailpit
  vaciado, `empleo.csv` de prueba eliminado (se recrea con cabecera en la primera solicitud
  válida), `reservas.csv` restaurado byte a byte desde la copia previa a 6.3 conservando
  dueño y permisos (`node:node 644`, 28 líneas), `/tmp` de n8n vacío, `storage` sin archivos
  (solo directorios vacíos de n8n), BD `(0,0)`, sin `CV-*` ni temporales de credenciales,
  servicios sanos, `GET /` 200, `GET /api/empleo` 405 y webhooks de empleo y reserva
  registrados (directo sin clave → 403).
- No se ha probado en navegador real ni se ha ejecutado el informe de seguridad de la fase
  3 (issue #9); no se ha tocado `web/`.

**Decisiones**:
- Nginx/Compose y el workflow se implementan juntos en la #8, como manda la spec 03, aunque
  el cuerpo antiguo de la issue decía «Fuera de alcance: Nginx e infraestructura»; queda
  anotado en la PR.
- El CV no se archiva: n8n 3.7.6 lo escribe de forma temporal en su `storage` y en `/tmp`
  mientras dura la petición y lo borra al terminar; la spec 03 se actualizó para explicarlo
  tal cual y se comprueba `storage` vacío y ausencia de la marca en disco.
- `webhookId` necesario para registrar el webhook en n8n 3.7.6; no se versiona en el JSON
  (se añade un UUID antes de publicar; documentado en el README).
- `hora` opcional si va vacía u omitida (contradicción de la spec corregida); extensión no
  permitida → 415 `archivo_extension`; con extensión válida se acumulan los fallos de MIME,
  firma y DOCX.
- Nombre original: n8n 3.7.6 sanea el `filename` antes del workflow (`../cv.pdf`,
  `..\cv.pdf`, `carpeta/cv.pdf` → `cv.pdf`, aceptado; el aviso muestra `cv.pdf` y el adjunto
  es `CV-<32 hex>.pdf`); el validador mantiene defensa en profundidad (`..`, control,
  U+FFFD, >255 → 400 `archivo_nombre`). El nombre nunca se usa como ruta ni adjunto.
- `API_KEY_EMPLEO` rotada durante la prueba de rotación; el `.env` local, la credencial de
  n8n y Nginx usan la clave nueva (no impresa). La clave antigua ya no vale.
- `Leer CSV empleo` descarta los binarios previos: el CV se conserva como `cvBase64` en el
  JSON de la ejecución (no guardada) y se reconstruye en `Preparar candidatura`.

**Pendiente**:
- Issue #10: producción y revisión final de seguridad (incluye el residuo SQLite detectado
  en la issue #9, ver T-018).

---

## T-018 · Pruebas de la fase 3, E2E real en navegador, informe de seguridad y tabla de 27 puntos

- **Fecha**: 2026-12-30
- **Fase**: 3
- **Issue**: #9
- **Rama**: `test/9-pruebas-fase-3`
- **PR**: #33 (base `dev`; squash `a848eac`; https://github.com/PDguezPgr/proyecto-mutua-safevita-sdd/pull/33)
- **Estado**: mergeada (actualizado en T-019 según la regla 6); rama `test/9-pruebas-fase-3`
  borrada; issue #9 cerrada; tarjeta en «Hecho»

**Objetivo**: cerrar la fase 3 según la spec 03 (criterios 6.4): repetir con datos ficticios
las pruebas de servidor de la fase 3, hacer la prueba de extremo a extremo en navegador real
de éxito y de error forzado, revisar secretos, limpiar el entorno, crear
`docs/informe-seguridad-fase-3.md` y actualizar `specs/00-seguridad.md` y el resto de
documentación solo con lo probado, sin tocar `web/` ni `legacy/`.

**Hecho**:
- Se reutilizaron las suites temporales de la #8 (en `%TEMP%`, fuera del repositorio) para
  repetir las seis baterías de servidor de la fase 3 (detalle en el informe F3, sección 2):
  `pruebas_http_empleo.py` (114/0), `pruebas_validacion_empleo.py` (329/0),
  `pruebas_exito_empleo.py` (165/0), `probar_import_limpio.py` (30/0),
  `probar_readme_import.py` (15/0) y `pruebas_rotacion_empleo.py` (32/0).
- E2E real de éxito con un navegador Chromium 152 real automatizado sobre
  `http://127.0.0.1:8080/solicitudTrabajo.html` (frontend real, sin modificar `web/`):
  formulario relleno con datos ficticios, PDF ficticio de 146 bytes inyectado en el `input`
  con `DataTransfer`/`File`, envío con clic real; `POST /api/empleo` → 200 en 580,3 ms
  (`EMP-BFEWDG`), alerta de éxito accesible con foco, formulario limpio, 2 correos en Mailpit
  (aviso a RRHH con adjunto `CV-5efe81ddec03633893ea5f00ad74ba21.pdf`, 146 bytes y marca;
  acuse sin adjunto), fila enmascarada en `empleo.csv`, 1 CSP, 0 CORS, sin `X-Api-Key`,
  consola vacía; BD `(0,0)`, `storage` vacío, sin marca del PDF en disco; verificado con
  `verificar_e2e_empleo.py`: 52 PASS / 0 FAIL / 5 HALLAZGO.
- E2E real de error forzado (415): tras recargar, formulario con otros datos ficticios,
  `window.validarEmpleo = () => []` sobrescrito solo en el DOM de la pestaña y
  `cv-malicioso.exe` (26 bytes) adjuntado con `DataTransfer`/`File`; `POST /api/empleo` →
  415 en 271,1 ms con `{"ok":false,"mensaje":"El formato de la solicitud no es válido."}`,
  `#empleo-error` visible con `role="alert"`, foco y texto del contrato más el correo de
  contacto, `#empleo-exito` oculta, formulario conservando todo lo escrito y el archivo,
  1 CSP, 0 CORS, sin `X-Api-Key`, 1 mensaje de consola esperado (415); sin correo a la
  candidata del error, sin fila nueva, sin `CV-*`/`*malicioso*`, `storage` vacío, BD `(0,0)`,
  `[empleo] WARN solicitud rechazada {"peticion":"c90085c5","http":415,"campos":["archivo_extension"]}`
  y access log de Nginx `"POST /api/empleo HTTP/1.1" 415 66`; verificado con
  `verificar_e2e_error.py`: 44 PASS / 0 FAIL.
- **Hallazgo real de la #9 (documentado y abierto, no oculto)**: tras el éxito, los campos de
  texto del formulario (email, nombre/apellidos, teléfono, perfil, mensaje y nombre original
  del CV) aparecen en páginas libres y en el WAL de `database.sqlite` de n8n aunque
  `execution_entity`/`execution_data` estén en `(0,0)` y `EXECUTIONS_DATA_PRUNE=false`;
  la marca/binario del PDF no aparece, 0 coincidencias en filas vivas (211 tablas),
  `freelist_count=1804`, `page_count=3065`, `page_size=4096`, y `VACUUM` en una copia lo deja
  en 0. No es fallo del contrato 6.3 (no hay copia del CV ni filas vivas), pero es un riesgo
  para producción (#10); no se hizo `VACUUM` en la BD real. Reflejado en el informe F3
  (sección 4.1), en las filas 3 y 27 de la tabla de 27 puntos, en `specs/03-solicitud-empleo.md`
  (sección 4.7), en `README.md` y en los riesgos.
- Rotación de `API_KEY_EMPLEO` repetida el 30-dic-2026 (32/0): clave antigua directa → 403,
  sin clave → 403, nueva directa con email inválido → 400, nueva por Nginx con
  `X-Api-Key: falsa` → 200 `EMP-RNTG29`, CSV 4→5, +2 correos, adjunto exacto, BD `(0,0)`,
  `storage` vacío, sin `CV-*`, logs sin claves; `.env`, credencial de n8n y Nginx quedaron con
  la clave nueva (no impresa). Se anotó la candidatura válida ajena `EMP-DNTJPT` que apareció
  en Mailpit/CSV sin generarla ningún script (solo email enmascarado en la documentación) y se
  limpió con el resto.
- `docs/informe-seguridad-fase-3.md` creado: resumen honesto; tabla de estado de los 27
  requisitos; tabla de las 6 baterías con fechas, resultados y duraciones (incluye la
  interrupción por infraestructura del primer intento de 6.3 y su repetición completa);
  aclaraciones de resultados; E2E de éxito y error forzado; fallos (ninguno nuevo de contrato)
  y hallazgo SQLite; rotación; 13 riesgos abiertos; cómo reproducir.
- `specs/00-seguridad.md` actualizada solo con lo probado: leyenda con `Hecho F3`/`Parcial F3`
  (ya no queda `Pendiente F3`), sección 2 con `empleo.csv` y el matiz del SQLite, filas de la
  tabla de 27 puntos puestas al día (1, 2, 3, 4, 6–9, 11–14, 16, 18, 20–27; las no aplicables
  sin cambios), bloque de honestidad con F3, párrafo de la fase 3 en la sección 5, frase de la
  fila de archivos de F2 actualizada y nota de rotación con `API_KEY_EMPLEO` en la sección 6.
  Se mantienen como parciales/pendientes de producción (#10) los puntos 1, 4, 21, 24, 26 y
  parte de 3, 8 y 20.
- `specs/03-solicitud-empleo.md`: cabecera y bloques de estado actualizados (#8 PR #32
  mergeada y #9 hecha en local pendiente de revisión), tabla de seguridad (fila #25 con la
  rotación repetida y #27 con el informe), nota del hallazgo SQLite en la retención del CV,
  criterios 6.4 marcados `[x]` con párrafo de resultado real y enlace al informe F3.
- `README.md`, `specs/README.md` y `docs/ai-log.md` actualizados (estado, árbol, rotación,
  retención del CV, notas y limitaciones de empleo, hoja de ruta, decisiones, índice de
  specs e informes; T-017 actualizada tras el merge de su PR y T-018 nueva).
- PR #33 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y de las
  pruebas y `Closes #9`.

**Archivos**: `docs/informe-seguridad-fase-3.md` (nuevo), `specs/00-seguridad.md`,
`specs/03-solicitud-empleo.md`, `README.md`, `specs/README.md`, `docs/ai-log.md`. `web/` y
`legacy/` sin cambios; sin cambios en `nginx/`, `docker-compose.yml` ni
`n8n-workflows/solicitud-empleo.json`.

**Comprobado** (todo en local, con datos ficticios y sin imprimir secretos; detalle en el
informe F3, secciones 2 y 3):
- Suites de servidor: 114/0 (`pruebas_http_empleo.py`, 30,9 s), 329/0
  (`pruebas_validacion_empleo.py`, 397,6 s; 165 peticiones por Nginx y 41 reinicios de Nginx
  por cupo), 165/0 (`pruebas_exito_empleo.py`, 358,0 s), 30/0 (`probar_import_limpio.py`,
  185,9 s), 15/0 (`probar_readme_import.py`, 224,0 s) y 32/0 (`pruebas_rotacion_empleo.py`,
  107,8 s). Total: **685 comprobaciones, 0 fallos**. Primer intento de 6.3 interrumpido por
  infraestructura (un `grep` dentro de n8n agotó el tiempo límite y el daemon de Docker dejó
  de responder; se relanzó Docker Desktop y la suite completa pasó); no fue fallo de código.
- E2E real de éxito: 52 PASS / 0 FAIL / 5 HALLAZGO (residuo SQLite); `EMP-BFEWDG`; Mailpit
  2 correos; CSV de 1 fila enmascarada; BD `(0,0)`; `storage` vacío; `/tmp` de n8n solo con
  el directorio vacío `n8nDataTableUploads`; sin marca del PDF en `/home/node/.n8n`, `/tmp`,
  `/var/cache/nginx` ni `n8nEventLog.log` (82.381 bytes); `GET /` 200 y webhook directo 403.
- E2E real de error forzado: 44 PASS / 0 FAIL; 415 en 271,1 ms; alerta accesible y
  formulario conservado; sin correo a la candidata del error; sin fila nueva ni archivos
  `CV-*`/`*malicioso*`; `storage` vacío; BD `(0,0)`; logs de n8n y Nginx con el rechazo 415
  sin PII ni secretos.
- Hallazgo SQLite analizado en copia con `analizar_residuo_db.py`: bytes crudos tras WAL
  (email ×16, nombre del CV ×7, teléfono ×18, perfil ×13, mensaje ×1, apellidos ×16, marca
  del PDF ×0, `luis.ficticio@ejemplo.com` ×0), 0 coincidencias en filas vivas,
  `freelist_count=1804`, `page_count=3065`, `page_size=4096`, `VACUUM` en la copia → todo 0;
  copias locales borradas.
- Revisión de secretos (`revisar_secretos_9.py`): 8/0; los valores actuales de
  `API_KEY_EMPLEO`, `API_KEY_RESERVA`, `N8N_ENCRYPTION_KEY` y
  `N8N_USER_MANAGEMENT_JWT_SECRET` no están en el árbol versionado ni en el historial
  (`git log --all -S`, sin `legacy/`); `.env` no versionado e ignorado; `solicitud-empleo.json`
  sin `credentials`/`webhookId` ni valores de `.env`; sin CSV versionados; `web/` sin
  CSV/PDF/DOC/DOCX.
- Limpieza final (`limpieza_final_9.py`): 20/0; Mailpit vaciado (0 mensajes), `empleo.csv`
  eliminado, `reservas.csv` restaurado byte a byte desde la copia previa a 6.3 (3.987 bytes,
  28 líneas, `node:node 644`), `/tmp/n8nDataTableUploads` borrado, `/tmp` de n8n vacío,
  `storage` sin archivos, BD `(0,0)`, sin `CV-*`/`*malicioso*`/temporales, solo
  `reservas.csv` en `safevita/`, copias locales de BD borradas, tres servicios `running` +
  `healthy`, `GET /` 200 con CSP, `GET /api/empleo` 405 y webhooks directos sin clave 403.
- `python -X utf8 scripts/validar.py` sin fallos (salida en la PR) y `git diff --check` sin
  errores; `git status` solo con los archivos de documentación de esta tarea.

**Decisiones**:
- No se hace `VACUUM` en la base real de n8n: el hallazgo se documenta como limitación
  abierta y se traslada a producción (#10) junto con el acceso al volumen y los backups.
- La candidatura ajena `EMP-DNTJPT` se documenta como ajena (solo email enmascarado) y no se
  cuenta en los resultados; se limpia con el resto de datos ficticios.
- El E2E real se hizo con un Chromium 152 real automatizado (no Edge); se corrige en el
  informe F3 para no atribuirlo a Edge. Para forzar el 415 se manipuló solo el DOM de la
  pestaña (`window.validarEmpleo = () => []` y `DataTransfer`/`File`), sin tocar `web/`.
- `T-017` se actualiza aquí tras el merge de la PR #32, cumpliendo la regla 6 del ai-log.

**Pendiente**:
- Issue #10: producción y revisión final de seguridad, incluidos el residuo SQLite de n8n,
  HTTPS/HSTS, editor tras IP/VPN, SMTP real, Dependabot/escaneo y `gitleaks`.
- Demo de la fase 3 (opción A: guion y guía de capturas): issue #34, PR #35 abierta (ver
  T-019).

---

## T-016 · Redactar la spec 03 de solicitud de empleo con CV

- **Fecha**: 2026-12-29
- **Fase**: 3
- **Issue**: #7
- **Rama**: `docs/7-spec-03-empleo`
- **PR**: #31 (base `dev`; squash `d500159`)
- **Estado**: mergeada; rama borrada; issue #7 cerrada; la spec 03 queda aprobada
  (actualizado en T-017). Tras el merge no hizo falta PR de sincronización: las
  actualizaciones de T-015, T-014 y T-013 iban incluidas en esta misma PR (regla 6 del
  ai-log)

**Objetivo**: definir antes de programar el flujo de solicitud de empleo con CV (spec 03):
contrato multipart de `POST /api/empleo`, validación de campos y CV, manejo seguro del
archivo, respuestas, correos, registro, criterios de aceptación y pruebas, sin tocar código,
configuración, `web/` ni `legacy/`.

**Hecho**:
- `specs/03-solicitud-empleo.md`: nueva spec con objetivo, alcance, requisitos funcionales y
  no funcionales, tabla de seguridad (requisitos 6, 7, 8, 12, 13, 16, 18, 23, 27 y heredados
  de F2), diseño de Nginx/Compose (variable `API_KEY_EMPLEO`, `client_max_body_size 6m` y
  `client_body_buffer_size 6m` solo en `/api/empleo`, límite de peticiones propio, CORS
  cerrado y CSP de n8n oculta), listas blancas de 14 puestos, validación de campos y CV
  (extensión, MIME, firma mágica, entradas mínimas del DOCX, 5 MiB y nombre), política del
  archivo y retención (solo en memoria, adjunto `CV-<32 hex>.<ext>` únicamente en el aviso a
  RRHH, registro enmascarado en `empleo.csv`), contrato multipart, tabla de respuestas,
  criterios de aceptación (todos `[ ]`) y fuera de alcance.
- `specs/README.md`: fila de la spec 03 con enlace y estado («Propuesta para revisión (fase
  3); implementación pendiente (issues #8 y #9)»).
- `README.md`: `03-solicitud-empleo.md` añadida al árbol de `specs/` y hoja de ruta de la
  fase 3 actualizada con el mismo estado.
- `docs/ai-log.md`: nueva entrada T-016; actualización de T-015 (PR #30 mergeada y squash
  `d6129e9`, rama borrada, issue #29 cerrada y tarjeta confirmada), T-014 (issue #27 cerrada
  y tarjeta confirmada) y T-013 (tarjeta de #25 confirmada).
- PR #31 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y
  `Closes #7` (las PRs a `dev` no cierran la issue solas).

**Archivos**: `specs/03-solicitud-empleo.md`, `specs/README.md`, `README.md`,
`docs/ai-log.md`.

**Comprobado**:
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos (48 enlaces locales
  revisados, 29 archivos de texto sin secretos evidentes, `legacy/` sin cambios frente a
  `dev`, `node --check web/js/app.js` correcto).
- `git diff --check` sin errores.
- Solo cambian los cuatro archivos de documentación; `web/`, `legacy/`, configuración y
  código sin cambios.

**Decisiones** (propuestas para aprobación del autor; se implementarán en #8/#9 si se
aprueban):
- El CV se procesa solo en memoria y nunca se archiva en el servidor; se adjunta únicamente
  al aviso interno de RRHH (nunca al acuse), con nombre generado `CV-<32 hex>.<ext>`. El
  nombre original solo se valida y nunca se usa como ruta; si trae `../`, separadores o
  caracteres de control, se rechaza con 400.
- Registro enmascarado en `/home/node/.n8n/safevita/empleo.csv` dentro de `n8n_data`, fuera
  de `web/`, sin nombre, apellidos, población, nombre original del CV ni contenido; email,
  teléfono, mensaje y URL enmascarados.
- Nueva variable `API_KEY_EMPLEO` en `.env`/`.env.example` y Compose; Nginx la inyecta como
  `X-Api-Key` y sobrescribe la del cliente; `NGINX_ENVSUBST_FILTER` cubre ambas claves.
- `/api/empleo`: solo POST, `multipart/form-data` con boundary, `client_max_body_size 6m` y
  `client_body_buffer_size 6m` solo ahí, límite de peticiones propio 5r/m burst 3 y
  `limit_conn` 10, 429 con `Retry-After: 60`, sin CORS, CSP de n8n oculta y errores del proxy
  a 502 genérico.
- En multipart `privacidad` debe llegar exactamente como `acepto` (valor del checkbox; no
  hay booleanos en multipart); cualquier otro valor, ausente, `true` o repetido → 400.
- Orden de validación: honeypot → presencia/unicidad del archivo → tamaño (0 → 400; > 5 MiB
  → 413) → campos de texto y nombre original (400) → extensión/MIME/firma/DOCX (415).
- DOCX: además de `PK\x03\x04`, se comprueba sin descomprimir que el ZIP contiene
  `[Content_Types].xml` y `word/document.xml`; no es antivirus ni validación completa OOXML.
- Código de referencia `EMP-XXXXXX` (mismo alfabeto sin ambigüedad que `SV-XXXXXX`), incluido
  en la respuesta JSON, en los dos correos y en el CSV; el frontend actual no muestra
  `codigo` en empleo y no se toca.
- Correos: aviso a `rrhh@mutuasafevita.es` primero (con el CV adjunto) y después acuse al
  candidato (sin adjunto); sin transacción, con fallos documentados y respuesta 502.
- Workflow exportado `n8n-workflows/solicitud-empleo.json` sin credenciales y sin
  ejecuciones guardadas; se verificará que no queda copia del CV en `n8n_data` ni en `web/`.
- Implementación pendiente: issue #8 (Nginx/Compose y workflow, o issue propia para Nginx si
  el autor lo prefiere) e issue #9 (pruebas F3 e informe).

**Pendiente**:
- Hecho tras el merge (anotado en T-017): PR #31 mergeada, rama borrada, issue #7 cerrada y
  spec 03 aprobada.
- Implementar Nginx/Compose y el workflow de empleo en la issue #8; ejecutar las pruebas de
  fase 3 y escribir el informe en la issue #9.
- Issue #10: publicación y revisión final de seguridad (producción).

---

## T-015 · Corregir la regla 6 del ai-log y dejar constancia del bucle de PRs de sincronización

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #29
- **Rama**: `docs/29-corregir-regla-6`
- **PR**: #30 (base `dev`; squash `d6129e9`)
- **Estado**: mergeada; rama borrada; issue #29 cerrada; tarjeta confirmada (actualizado en
  T-016)

**Objetivo**: actualizar T-014 tras el merge de la PR #28 (issue #27), corregir la regla 6 del
ai-log para evitar el bucle de PRs de sincronización y dejar constancia de la causa, sin tocar
código ni configuración.

**Hecho**:
- T-014 (issue #27): PR #28 mergeada con squash `d4cd8d9`; rama `docs/27-actualizar-ai-log`
  borrada en GitHub y en local; eliminados de `Pendiente` la revisión/merge de la PR y el
  borrado de la rama; se conservan el cierre de la issue #27, la confirmación de la tarjeta
  de #25, producción (issue #10) y la fase 3.
- `docs/ai-log.md`: nueva regla 6. La actualización posterior al merge se anota en la
  siguiente PR que toque el ai-log (nunca directamente en `dev`); no se abre una PR solo para
  actualizar el ai-log y las PRs de documentación no generan otra PR posterior solo para
  anotar su propio merge.
- `docs/flujo-de-trabajo.md`: paso 8 alineado con la nueva regla 6.
- Constancia en esta entrada (T-015) de que las PRs #22, #24, #26 y #28 fueron PRs de
  sincronización encadenadas por la aplicación incorrecta de la antigua regla 6: cada una
  añadía una entrada nueva que a su vez parecía requerir otra PR.
- PR #30 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y
  `Closes #29`.
- Actualización (T-016): PR #30 mergeada con squash `d6129e9`; rama
  `docs/29-corregir-regla-6` borrada en GitHub y en local; issue #29 cerrada (`completed`);
  tarjeta en `Hecho` confirmada por el autor; issue #27 cerrada y tarjeta de la issue #25
  confirmada por el autor.

**Archivos**: `docs/ai-log.md`, `docs/flujo-de-trabajo.md`.

**Comprobado**:
- PR #28 en GitHub: `merged=true`, squash `d4cd8d9c8508044a7abfc4c903043225ac9f2cea`
  (`docs: actualizar estado de T-013 tras el merge de la PR #26 (#27) (#28)`), base `dev`;
  rama `docs/27-actualizar-ai-log` borrada (`git ls-remote --heads origin` solo muestra `dev`
  y `main`); rama local borrada.
- Issue #27 en GitHub: abierta (se cierra a mano); tarjeta sin confirmar.
- Issues #25, #23 y #21: cerradas (`completed`). Tarjetas de #23 y #21 confirmadas en `Hecho`
  por el autor; la de #25, sin confirmar (el token actual no accede al Project).
- Local: `dev` en `d4cd8d9`, al día con `origin/dev`.
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; `git diff --check` sin
  errores.
- Solo cambian `docs/ai-log.md` y `docs/flujo-de-trabajo.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- Reconocer el error de proceso: la regla 6 se pensó para PRs de tarea, pero aplicada a las
  PRs de documentación generaba una cadena infinita de PRs de sincronización
  (#22 → #24 → #26 → #28); se corrige la regla en vez de abrir otra PR de actualización.
- La PR #28 se mergeó mientras se preparaba la corrección (con la redacción inicial, solo de
  sincronización); la corrección se hace en esta PR nueva (#30, issue #29) para no tocar
  `dev` directamente.
- No reescribir el historial de `dev` ni borrar issues cerradas o PRs mergeadas: GitHub no
  permite borrar PRs mergeadas, reescribir `dev` rompería la trazabilidad y además se perdió
  una rama por un cruce de tiempos; quedan como constancia, explicada aquí.
- No tocar specs, `README.md`, código ni configuración: el merge no cambia comportamiento ni
  el estado de la fase (siguen pendientes la issue #10 de producción y la fase 3).

**Pendiente**:
- Issue #10: publicación y revisión final de seguridad (producción).
- Fase 3: issues #7 (spec), #8 (workflow de empleo) y #9 (pruebas e informe).

---

## T-014 · Actualizar el ai-log tras el merge de la PR #26

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #27
- **Rama**: `docs/27-actualizar-ai-log`
- **PR**: #28 (base `dev`; squash `d4cd8d9`)
- **Estado**: mergeada; rama borrada; issue #27 cerrada; tarjeta confirmada (actualizado en
  T-016)

**Objetivo**: cumplir la regla 6 del ai-log: dejar T-013 coherente con la realidad tras el
merge de la PR #26 (issue #25) —anotar el commit de squash y quitar de `Pendiente` lo ya
hecho— sin tocar código ni configuración.

**Hecho**:
- T-013 (issue #25): PR #26 mergeada con squash `4b03d51`; rama `docs/25-actualizar-ai-log`
  borrada en GitHub y en local; issue #25 cerrada (`completed`); eliminados de `Pendiente` la
  revisión/merge de la PR, el borrado de la rama y el cierre de la issue; se conservan la
  confirmación de la tarjeta de #25 en el Project (el token actual no accede), producción
  (issue #10) y la fase 3.
- Nueva entrada T-014 para registrar esta tarea.
- PR #28 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y `Closes #27`
  (las PRs a `dev` no cierran la issue solas).
- Actualización (T-016): issue #27 cerrada (`completed`) y tarjeta en `Hecho` confirmada por
  el autor.

**Archivos**: `docs/ai-log.md`.

**Comprobado**:
- PR #26 en GitHub: `merged=true`, squash `4b03d51e64b8ca5627a1a437f7ae2199d44da0af`
  (`docs: actualizar estado de T-012 tras el merge de la PR #24 (#25) (#26)`), base `dev`;
  rama `docs/25-actualizar-ai-log` borrada (`git ls-remote --heads origin` solo muestra `dev`
  y `main`); rama local borrada.
- PR #28 en GitHub: `merged=true`, squash `d4cd8d9c8508044a7abfc4c903043225ac9f2cea`
  (`docs: actualizar estado de T-013 tras el merge de la PR #26 (#27) (#28)`), base `dev`;
  rama `docs/27-actualizar-ai-log` borrada; rama local borrada.
- Issue #25 en GitHub: `state=closed`, `state_reason=completed`. Tarjeta en el Project sin
  confirmar (el token actual no accede).
- Local: `dev` en `4b03d51` al abrir la PR #28 y en `d4cd8d9` tras su merge, al día con
  `origin/dev`.
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; `git diff --check` sin
  errores.
- Solo cambia `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- Hacer la actualización en una nueva PR de documentación posterior (regla 6), con nueva
  issue y rama, sin trabajar directamente en `dev`.
- Crear la issue #27 para esta tarea, siguiendo la convención de una issue = una rama = una PR.
- La PR #28 se mergeó con la redacción inicial (solo sincronización) antes de que se pudiera
  incorporar la corrección de la regla 6; esa corrección y la constancia de la cadena están
  en T-015.
- No tocar specs, `README.md`, código ni configuración: el merge no cambia comportamiento ni
  el estado de la fase (siguen pendientes la issue #10 de producción y la fase 3).

**Pendiente**:
- Issue #10: publicación y revisión final de seguridad (producción).
- Fase 3: issues #7 (spec), #8 (workflow de empleo) y #9 (pruebas e informe).

---

## T-013 · Actualizar el ai-log tras el merge de la PR #24

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #25
- **Rama**: `docs/25-actualizar-ai-log`
- **PR**: #26 (base `dev`; squash `4b03d51`)
- **Estado**: mergeada; rama borrada; issue #25 cerrada; tarjeta en `Hecho` confirmada
  (actualizado en T-014 y T-016)

**Objetivo**: cumplir la regla 6 del ai-log: dejar T-012 y T-011 coherentes con la realidad
tras el merge de la PR #24 (issue #23) —anotar el commit de squash, quitar de `Pendiente` lo
ya hecho y reflejar el cierre de las issues #23 y #21 y sus tarjetas en `Hecho`— sin tocar
código ni configuración.

**Hecho**:
- T-012 (issue #23): PR #24 mergeada con squash `7c05824`; rama `docs/23-actualizar-ai-log`
  borrada en GitHub y en local; eliminados de `Pendiente` la revisión/merge de la PR, el
  borrado de la rama, el cierre de la issue #23 y el de la issue #21; se conservan producción
  (issue #10) y la fase 3.
- T-011 (issue #21): issue #21 cerrada (`completed`) y tarjeta en `Hecho` confirmada por el
  autor; retirados de `Pendiente` el cierre manual y la tarjeta.
- Nueva entrada T-013 para registrar esta tarea.
- PR #26 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y `Closes #25`
  (las PRs a `dev` no cierran la issue solas).
- Actualización (T-016): tarjeta de la issue #25 en `Hecho` confirmada por el autor (retirada
  de `Pendiente`).

**Archivos**: `docs/ai-log.md`.

**Comprobado**:
- PR #24 en GitHub: `merged=true`, squash `7c0582447fcdbd182708ec2f849a8d08b514b2ad`
  (`docs: actualizar estado de T-011 tras el merge de la PR #22 (#23) (#24)`), base `dev`;
  rama `docs/23-actualizar-ai-log` borrada (`git ls-remote --heads origin` solo muestra `dev`
  y `main`); rama local borrada.
- Issues #23 y #21 en GitHub: `state=closed`, `state_reason=completed`. Tarjetas en `Hecho`
  confirmadas por el autor (el token actual no accede al Project).
- Local: `dev` en `7c05824`, al día con `origin/dev`.
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; `git diff --check` sin
  errores.
- Solo cambia `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- Hacer la actualización en una nueva PR de documentación posterior (regla 6), con nueva
  issue y rama, sin trabajar directamente en `dev`.
- Crear la issue #25 para esta tarea, siguiendo la convención de una issue = una rama = una PR.
- No tocar specs, `README.md`, código ni configuración: el merge no cambia comportamiento ni
  el estado de la fase (siguen pendientes la issue #10 de producción y la fase 3).

**Pendiente**:
- Issue #10: publicación y revisión final de seguridad (producción).
- Fase 3: issues #7 (spec), #8 (workflow de empleo) y #9 (pruebas e informe).

---

## T-012 · Actualizar el ai-log tras el merge de la PR #22

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #23
- **Rama**: `docs/23-actualizar-ai-log`
- **PR**: #24 (base `dev`; squash `7c05824`)
- **Estado**: mergeada; rama borrada; issue #23 cerrada y tarjeta en `Hecho` confirmada por el autor (actualizado en T-013)

**Objetivo**: cumplir la regla 6 del ai-log: dejar T-011 coherente con la realidad tras el
merge de la PR #22 (issue #21) —anotar el commit de squash, quitar de `Pendiente` lo ya hecho
y retirar la confirmación pendiente de las tarjetas de #5 y #18, confirmadas en `Hecho` por
el autor— sin tocar código ni configuración.

**Hecho**:
- T-011 (issue #21): PR #22 mergeada con squash `3f94ea3`; rama `docs/21-actualizar-ai-log`
  borrada en GitHub y en local; eliminados de `Pendiente` la revisión/merge de la PR, el
  borrado de la rama y la confirmación de las tarjetas de #5 y #18; el cierre manual de la
  issue #21 se completó después (T-013); se conservan producción (issue #10) y la fase 3.
- T-008 (issue #5) y T-009 (issue #18): retirada la confirmación pendiente de sus tarjetas
  en el Project, confirmadas en `Hecho` por el autor; ambas entradas quedan con
  `Pendiente: ninguno.`
- Nueva entrada T-012 para registrar esta tarea.
- PR #24 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y `Closes #23`
  (las PRs a `dev` no cierran la issue solas).

**Archivos**: `docs/ai-log.md`.

**Comprobado**:
- PR #22 en GitHub: `merged=true`, squash `3f94ea34dbbd65b3eea67237f4750986aee9f438`
  (`docs: actualizar estado de T-010 tras el merge de la PR #20 (#21) (#22)`), base `dev`;
  rama `docs/21-actualizar-ai-log` borrada (`git ls-remote --heads origin` solo muestra `dev`
  y `main`).
- Autor: confirma que las tarjetas de las issues #5 y #18 también están en `Hecho` en el
  Project (el token actual no accede al Project).
- Issue #21 en GitHub: abierta al crear esta PR (se cierra a mano); cerrada después
  (`completed`) con tarjeta en `Hecho` confirmada por el autor (T-013).
- Local: `dev` en `3f94ea3`, al día con `origin/dev`.
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; `git diff --check` sin
  errores.
- Solo cambia `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- La PR #22 se mergeó antes de que se pudiera incorporar la confirmación del autor sobre las
  tarjetas de #5 y #18; al estar ya mergeada y borrada su rama, hacer la actualización en una
  nueva PR de documentación posterior (regla 6), con nueva issue y rama.
- Crear la issue #23 para esta tarea, siguiendo la convención de una issue = una rama = una PR.
- No tocar specs, `README.md`, código ni configuración: el merge no cambia comportamiento ni
  el estado de la fase (siguen pendientes la issue #10 de producción y la fase 3).

**Pendiente**:
- Issue #10: publicación y revisión final de seguridad (producción).
- Fase 3: issues #7 (spec), #8 (workflow de empleo) y #9 (pruebas e informe).

---

## T-011 · Actualizar el ai-log tras el merge de la PR #20

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #21
- **Rama**: `docs/21-actualizar-ai-log`
- **PR**: #22 (base `dev`; squash `3f94ea3`)
- **Estado**: mergeada; rama borrada; issue #21 cerrada y tarjeta en `Hecho` confirmada por el autor (actualizado en T-013)

**Objetivo**: cumplir la regla 6 del ai-log: dejar T-010 (y las referencias a la issue #6 en
T-008 y T-009) coherentes con la realidad tras el merge de la PR #20 (issue #6) —anotar el
commit de squash y retirar de `Pendiente` lo ya hecho— sin tocar código ni configuración.

**Hecho**:
- T-010 (issue #6): PR #20 mergeada con squash `1cf8754`; rama `test/6-pruebas-fase-2`
  borrada en GitHub y en local; issue #6 cerrada (`completed`); tarjeta en `Hecho` confirmada
  por el autor. Eliminados de `Pendiente` la revisión/merge de la PR, el borrado de la rama,
  el cierre de la issue y la actualización del propio T-010; se conservan `gitleaks`,
  producción (issue #10), el residual de n8n y la fase 3.
- T-008 (issue #5) y T-009 (issue #18): retirada de `Pendiente` la issue #6 (ya hecha en
  T-010); la confirmación pendiente de sus tarjetas en el Project se retiró en T-012.
- Nueva entrada T-011 para registrar esta tarea.
- PR #22 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y `Closes #21`
  (las PRs a `dev` no cierran la issue solas).

**Archivos**: `docs/ai-log.md`.

**Comprobado**:
- PR #20 en GitHub: `merged=true`, squash `1cf8754b5b68d89c5a1f2f0d676e1c87675d360c`
  (`test: pruebas de la fase 2 e informe de seguridad (#6) (#20)`), base `dev`; rama remota
  `test/6-pruebas-fase-2` borrada (`git fetch --prune` → `[deleted] origin/test/6-pruebas-fase-2`;
  `git ls-remote --heads origin` solo muestra `dev` y `main`).
- Issue #6 en GitHub: `state=closed`, `state_reason=completed`. Tarjeta en `Hecho` confirmada
  por el autor. Las tarjetas de las issues #5 y #18 no se pueden comprobar con el token actual
  (no accede al Project); el autor confirma después que también están en `Hecho` (T-012).
- Local: `dev` en `1cf8754`, al día con `origin/dev`; rama local `test/6-pruebas-fase-2`
  borrada.
- `python -X utf8 scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; `git diff --check` sin
  errores.
- Solo cambia `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- Hacer la actualización en una PR de documentación aparte (regla 6) y no trabajar
  directamente en `dev`.
- Crear la issue #21 para esta tarea, siguiendo la convención de una issue = una rama = una PR.
- No tocar specs, `README.md`, código ni configuración: el merge no cambia comportamiento ni
  el estado de la fase (siguen pendientes la issue #10 de producción y la fase 3).

**Pendiente**:
- Issue #10: publicación y revisión final de seguridad (producción).
- Fase 3: issues #7 (spec), #8 (workflow de empleo) y #9 (pruebas e informe).

---

## T-010 · Pruebas de la fase 2 e informe de seguridad

- **Fecha**: 2026-12-29
- **Fase**: 2
- **Issue**: #6
- **Rama**: `test/6-pruebas-fase-2`
- **PR**: #20 (base `dev`; squash `1cf8754`)
- **Estado**: mergeada; rama borrada; issue #6 cerrada y tarjeta en `Hecho` confirmada por el autor (actualizado en T-011)

**Objetivo**: probar de verdad la fase 2 (pruebas negativas y de éxito, cabeceras, CORS,
límite de peticiones, métodos, honeypot, validación, rutas internas, secretos en git, XSS,
fallos controlados, éxito con Mailpit, frontend real por Nginx y rotación de
`API_KEY_RESERVA`), corregir los fallos que aparezcan, dejar constancia en
`docs/informe-seguridad-fase-2.md` y actualizar la tabla de los 27 requisitos, las specs, el
README y este registro. CV y `/api/empleo` (fase 3) quedan fuera de alcance. Se incluye
además la corrección del estado de T-009 (y de la línea de T-008 sobre la issue #5),
confirmada por el autor.

**Hecho**:
- `docs/informe-seguridad-fase-2.md` (nuevo): resumen, tabla de los 27 requisitos, baterías
  con resultados reales, prueba de extremo a extremo en navegador, 3 fallos encontrados y
  corregidos, rotación de `API_KEY_RESERVA`, riesgos y pendientes, y cómo reproducir.
- `nginx/templates/default.conf.template`: en `location = /api/reserva` se añaden
  `proxy_hide_header Content-Security-Policy` y `proxy_hide_header` para las 6 cabeceras
  `Access-Control-Allow-*` (`-Origin`, `-Credentials`, `-Headers`, `-Methods`,
  `-Expose-Headers`, `-Max-Age`) que n8n añadía en las respuestas 200. Nginx reconstruido con
  `docker compose up -d --build nginx`.
- `docker-compose.yml`: `EXECUTIONS_DATA_PRUNE: "false"` (con comentario) y eliminadas
  `EXECUTIONS_DATA_MAX_AGE` y `EXECUTIONS_DATA_MAX_COUNT` (dejan de aplicar). n8n recreado.
- `specs/00-seguridad.md`: leyenda, tabla de los 27 con estados reales al terminar F2, nota
  de honestidad, sección «Fase 2 (ya ejecutada)» y nota del procedimiento de rotación en la
  sección 6.
- `specs/02-reserva-cita.md`: estado; variables de n8n (4.1) con fila nueva de
  `EXECUTIONS_DATA_PRUNE` y #8; cabeceras de n8n ocultas (4.2); ejecuciones en n8n 3.7.6
  (4.6); #25 probado; criterios 6.4 marcados `[x]` con notas de lo probado.
- `README.md`: estado, árbol con el informe F2, nota de rotación de `API_KEY_RESERVA`, nota
  de cabeceras ocultas, punto 6 (ejecuciones y poda), limitaciones, hoja de ruta y
  decisiones.
- `docs/ai-log.md`: nueva entrada T-010; T-009 actualizada (PR #19 mergeada con squash
  `c51c313`, rama borrada, issues #18 y #5 cerradas) y T-008 (la issue #5 ya está cerrada).
- PR #20 abierta hacia `dev` con la plantilla de PR, la evidencia del validador, el resumen
  de las baterías y `Closes #6` (las PRs a `dev` no cierran la issue solas).

**Archivos**: `docker-compose.yml`, `nginx/templates/default.conf.template`,
`docs/informe-seguridad-fase-2.md` (nuevo), `specs/00-seguridad.md`,
`specs/02-reserva-cita.md`, `README.md`, `docs/ai-log.md`.

**Comprobado** (Docker Desktop; `web/` y `legacy/` sin cambios; datos ficticios; sin imprimir
secretos; scripts de prueba temporales fuera del repositorio):
- Batería HTTP por Nginx (28-dic-2026) → **76 comprobaciones, 0 fallos**: MIME y cabeceras de
  seguridad en HTML, CSS, JS e imágenes; sin HSTS en local; sin CORS en web, API, errores,
  honeypot ni `OPTIONS`; `GET`/`OPTIONS`/`PUT`/`DELETE`/`PATCH` en `/api/reserva` → 405 JSON
  con `Allow: POST`; 28 rutas internas → 404; `/api/otra`, `/api/reserva/` y `/api/empleo` →
  404 JSON; JSON inválido/vacío/`null`/array/primitivos → 400 JSON exacto; `text/plain` y
  formulario → 415; cuerpo de 17.008 B → 413; `X-Api-Key: falsa` + `{}` → 400; honeypot →
  200 genérico sin CORS, sin fila, sin correos y sin PII en logs; ráfaga de 6 POST → 4 pasan y
  2 reciben 429 con `Retry-After: 60`; `GET /` sigue 200.
- Validación directa a n8n (28-dic-2026) → **109 comprobaciones, 0 fallos**: sin clave o con
  clave falsa → 403; JSON mal formado directo → 422 propio de n8n (documentado); unos 90
  casos inválidos de todos los campos → 400 JSON exacto sin correos ni filas. En la primera
  pasada un email con `\n` final se aceptó porque el servidor aplica `trim` (correcto según
  la spec) y creó `SV-FQXZY9`; se cambió el caso a un salto de línea interno (que sí se
  rechaza) y la batería se repitió con 109/0.
- Éxito y XSS por Nginx (28-dic-2026) → **46 comprobaciones, 0 fallos**: reserva válida con
  `X-Api-Key: falsa`, campo desconocido y franjas desordenadas; fila CSV de 10 columnas con
  email y teléfono enmascarados, `especialidad`/`medico` como slug y mensaje
  `[omitido: N caracteres]`; 2 correos con From/Reply-To/asuntos/texto y HTML; XSS
  `<script>alert(1)</script>` → HTML escapado (`&lt;script&gt;`, `&amp;`, `&quot;`,
  `&#39;`) y CSV con `[omitido: N caracteres]`; `mensaje` omitido, `null` y fecha de hoy →
  200; logs de n8n y Nginx sin PII ni clave.
- Fallos controlados (29-dic-2026) → **16 comprobaciones, 0 fallos**: Mailpit parado → 502
  JSON exacto con cabeceras, CSP única y sin CORS, CSV 26→26 y, al reiniciar Mailpit,
  34→34 correos; CSV en solo lectura → 502 exacto, CSV sin cambios (26 líneas) y Mailpit
  34→36 (los 2 correos ya habían salido); n8n parado → 502 exacto, `GET /` sigue 200, CSV 26 y
  Mailpit 36; logs nuevos sin PII ni clave; ejecuciones `(0,0) → (0,0)`.
- Rotación de `API_KEY_RESERVA` (29-dic-2026) → **17 comprobaciones, 0 fallos**: credencial
  Header Auth exportada descifrada a `/tmp/cred_header.json` dentro de n8n, `data.value`
  cambiado por stdin, importada y temporales borrados (sin imprimir valores); `.env`
  actualizado; n8n reiniciado y Nginx recreado (`--force-recreate`); `nginx -t` OK; clave
  antigua directa → 403; sin clave → 403; reserva por Nginx con la clave nueva → 200
  (`SV-379TXS`), CSP única y sin CORS; CSV 26→27, Mailpit 36→38, ejecuciones `(0,0) → (0,0)`.
- Comprobaciones estáticas y de secretos (29-dic-2026) → **24 comprobaciones, 0 fallos**:
  `.env` no versionado y sí ignorado; sin CSV/BD/logs versionados; `legacy/` sin cambios frente
  a `dev`; `git log --all -p` y árbol de trabajo sin los valores actuales de
  `N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET` ni `API_KEY_RESERVA`; sin patrones
  evidentes de claves; `web/` (29 archivos) sin claves, cabeceras secretas ni URLs de n8n,
  solo `/api/reserva` y `/api/empleo`; `n8n-workflows/reserva-cita.json` sin credenciales,
  `webhookId` ni secretos y **coincide con el workflow activo** (15 nodos); logs actuales sin
  secretos ni PII; imagen Nginx sin la clave actual, conserva `${API_KEY_RESERVA}`, 0 CSV y
  30 archivos html; CSV con cabecera de 10 columnas y 27 líneas. `gitleaks` no está instalado:
  se usó búsqueda propia y `git log -p`.
- Acceso directo a n8n: `/rest/workflows`, `/rest/credentials` y `/rest/login` → 401; editor
  `/` → 200; puertos 8080, 5678 y 8025 publicados solo en `127.0.0.1`.
- Extremo a extremo en Edge real (28-dic-2026) → **OK**: éxito `SV-PNSDGS` (`#reserva-exito`
  con `role="status"`, foco y código visible, formulario limpio, CSV 25→26, Mailpit 30→32,
  CSP única, sin CORS, sin `X-Api-Key` en las cabeceras del navegador y consola vacía); error
  forzado con una opción falsa añadida solo en el DOM (`#reserva-error` con `role="alert"`,
  foco, texto exacto sin detalles internos, éxito oculto, formulario conservado; CSV y Mailpit
  26/32 sin cambios).
- Validador: `python -X utf8 scripts/validar.py` → **8 OK, 0 avisos, 0 fallos**;
  `git diff --check` sin errores; `docker compose config --quiet` rc=0.
- GitHub: PR #19 mergeada con squash `c51c313`; ramas remotas solo `dev` y `main`; issues
  #18 y #5 cerradas (`completed`); #6 abierta.

**Decisiones**:
- Incluir en la PR de #6 las correcciones de los tres fallos detectados (Nginx y Compose),
  explicándolo en la PR.
- `EXECUTIONS_DATA_PRUNE=false` en lugar de poda activa: con la poda activada, n8n 3.7.6 hace
  soft-delete de las ejecuciones no guardadas y retiene `execution_data` (PII) hasta la poda
  periódica; con `false` se borra físicamente al terminar. Contrapartida documentada: las
  ejecuciones manuales del editor sí se guardan y ya no se podan solas.
- Rotación hecha por CLI de n8n (export/import de la credencial cifrada, archivos temporales
  borrados, sin imprimir valores), `.env` actualizado, n8n reiniciado y Nginx recreado.
- Email con salto de línea final: se normaliza con `trim` y se acepta (correcto según la
  spec); el salto interno se rechaza.
- En el CSV, `especialidad` y `medico` se guardan como slug (contrato de la spec); el escape
  HTML del apóstrofo (`O&#39;Connor`) se comprobó en el aviso interno.
- Incluir en la PR de #6 la corrección del estado de T-009 (y de la línea de T-008 sobre la
  issue #5), confirmada por el autor.
- No tocar `n8n-workflows/reserva-cita.json`: verificado idéntico al workflow activo.
- CV y `/api/empleo` (fase 3) fuera de alcance.

**Pendiente**:
- `gitleaks` no está instalado: pasarlo antes de publicar.
- Producción (issue #10): HTTPS/HSTS, `N8N_SECURE_COOKIE=true`, editor tras IP/VPN, SMTP
  real, contraseña del editor, Dependabot/escaneo de imágenes y prueba en más navegadores.
- Residual de n8n: fila temporal en la base interna mientras la reserva está en curso;
  ejecuciones manuales del editor que se guardan y no se podan solas.
- Fase 3: CV, `/api/empleo` y validación de archivos en servidor.

---

## T-009 · Actualizar el ai-log tras el merge de la PR #17

- **Fecha**: 2026-12-28
- **Fase**: 2
- **Issue**: #18
- **Rama**: `docs/18-actualizar-ai-log`
- **PR**: #19 (base `dev`; squash `c51c313`)
- **Estado**: mergeada; rama borrada; issues #18 y #5 cerradas y tarjetas en `Hecho` confirmadas por el autor (actualizado en T-012)

**Objetivo**: cumplir la regla 6 del ai-log: dejar T-008 y T-007 coherentes con la realidad
tras los merges de las PR #17 (issue #5) y #16 (issue #15), anotar los commits de squash y
retirar de `Pendiente` lo ya hecho, sin tocar código ni configuración.

**Hecho**:
- T-008 (issue #5): PR #17 mergeada con squash `8e2f50d`; rama `feat/5-workflow-reserva`
  borrada en GitHub y en local; eliminados de `Pendiente` la revisión/merge de la PR y la
  actualización de T-007/T-008; se mantienen el cierre manual de la issue #5 y la issue #6.
- T-007 (issue #15): PR #16 mergeada con squash `d0b8bea`; issue #15 cerrada y rama
  `docs/15-actualizar-ai-log` borrada; eliminados de `Pendiente` la revisión/merge de la PR y
  la issue #5 (ya hecha); se mantiene la issue #6.
- Nueva entrada T-009 para registrar esta tarea.
- PR #19 abierta hacia `dev` con la plantilla de PR, la evidencia del validador y
  `Closes #18`.

**Archivos**: `docs/ai-log.md`.

**Comprobado**:
- PR #17 en GitHub: `merged=true`, merge commit `8e2f50d`
  (`feat: workflow n8n de reserva de cita, export e importación (#5) (#17)`); rama remota
  `feat/5-workflow-reserva` borrada (`git ls-remote origin refs/heads/feat/5-workflow-reserva`
  sin salida).
- `dev` actualizado con `git switch dev` + `git pull --ff-only` hasta `8e2f50d`;
  `git diff --stat dev feat/5-workflow-reserva` vacío antes de borrar la rama local;
  `git branch -D feat/5-workflow-reserva` → borrada.
- PR #16 en GitHub: `merged=true`, merge commit `d0b8bea`; issue #15 cerrada
  (`state_reason=completed`); rama remota `docs/15-actualizar-ai-log` borrada
  (`git ls-remote origin refs/heads/docs/15-actualizar-ai-log` sin salida).
- `python scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; salida en la Evidencia rápida de la
  PR.
- Solo cambia `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Decisiones**:
- Hacer la actualización en una PR de documentación aparte (regla 6) y no trabajar
  directamente en `dev`.
- Actualizar también T-007 porque seguía como "PR abierta" aunque la PR #16 ya estaba mergeada
  y la issue #15 cerrada.
- No tocar specs ni `README.md`: los merges no cambian comportamiento ni el estado de la fase
  (sigue pendiente la issue #6).

**Pendiente**: ninguno.

---

## T-008 · Workflow n8n de reserva de cita

- **Fecha**: 2026-12-28
- **Fase**: 2
- **Issue**: #5
- **Rama**: `feat/5-workflow-reserva`
- **PR**: #17 (base `dev`; squash `8e2f50d`)
- **Estado**: mergeada; rama borrada; issue #5 cerrada y tarjeta en `Hecho` confirmada por el autor (actualizado en T-012)

**Objetivo**: implementar en n8n el backend de `POST /api/reserva` (validación, código de
referencia, acuse al paciente, aviso interno y registro enmascarado), exportar el workflow sin
credenciales y documentar cómo importarlo; incluir en la PR el script de prueba manual en Bash
acordado con el autor (`scripts/prueba_reserva.sh`).

**Hecho**:
- Workflow `Mutua SafeVita - Reserva de cita` (15 nodos) creado y publicado en n8n 3.7.6 con
  credenciales Header Auth (`SafeVita - Reserva X-Api-Key`) y SMTP (`SafeVita - Mailpit local`):
  - `Webhook reserva` (POST `reserva`, Header Auth, `responseNode`) → `Validar solicitud`
    (Code; listas blancas de la spec 4.3, fechas en `Europe/Madrid`, honeypot y `privacidad`)
    → `¿Es válida?` / `¿Es honeypot?`.
  - Rama válida: `Crypto aleatorio` → `Leer CSV` → `Preparar reserva` → `Enviar acuse` →
    `Enviar aviso interno` → `Preparar escritura CSV` → `Escribir CSV` → `Responder OK`.
  - Honeypot: `Responder honeypot` (200 genérico sin código, sin correos ni CSV; `WARN intento
    honeypot`). Inválida: `Responder 400` (`WARN solicitud rechazada` con solo `peticion` y
    `campos`). Errores (`onError: continueErrorOutput`): `Responder 502` genérico.
  - CSV `/home/node/.n8n/safevita/reservas.csv` con cabecera y 10 columnas, email/teléfono/
    mensaje enmascarados y sin nombre ni apellidos; se crea con cabecera si no existe.
  - Correos con texto y HTML, From/Reply-To de la spec, asuntos con `—`, HTML escapado y avisos
    de "no es cita confirmada" y mutua ficticia.
- `docker-compose.yml`: `CODE_ENABLE_STDOUT=true`, `N8N_BLOCK_FILE_ACCESS_TO_N8N_FILES=false`,
  `N8N_RESTRICT_FILE_ACCESS_TO=/home/node/.n8n/safevita` y `EXECUTIONS_DATA_SAVE_ON_ERROR=none`
  (ver Decisiones).
- `nginx/templates/default.conf.template`: `location @datos_invalidos` y
  `error_page 400 422 = @datos_invalidos;` en `/api/reserva` para que el 422 de n8n por JSON
  mal formado (y su 400) salga como el 400 JSON del contrato.
- `n8n-workflows/reserva-cita.json`: export saneado (15 nodos, sin `credentials` ni
  `webhookId`, sin valores de `.env`, contraseñas ni ids de credenciales); retirado `.gitkeep`.
- `scripts/prueba_reserva.sh`: prueba manual en Git Bash con modos `test` (por defecto),
  `produccion`, `web` o URL directa; lee `API_KEY_RESERVA` de `.env` sin imprimirla y envía
  datos ficticios con fecha +2 días.
- `README.md`: estado, árbol, sección de importación del workflow y reasignación de
  credenciales, variables nuevas y ruta del CSV, limitaciones conocidas, uso del script y
  decisión del CSV dentro de `n8n_data`.
- `specs/00-seguridad.md`: sección 2 y requisito 3 actualizados tras la decisión del autor:
  el CSV de reservas vive en el volumen privado `n8n_data`, fuera de `web/`, sin URL pública
  y con datos enmascarados; la fase del requisito pasa a `F2 (CSV), F3 si aplica`.
- `specs/02-reserva-cita.md`: estado; 4.1 (variables nuevas y decisión del CSV en `n8n_data`),
  4.2 y 5.2 (400/422), 4.4 (logs `console.log` INFO/WARN y generación del código), 4.5
  (fallos), 4.6 (nodos, credenciales, export y ejecuciones) y criterios 6.1, 6.2 y 6.3
  marcados solo lo probado.

**Archivos**: `docker-compose.yml`, `nginx/templates/default.conf.template`,
`n8n-workflows/reserva-cita.json`, `scripts/prueba_reserva.sh`, `README.md`,
`specs/00-seguridad.md`, `specs/02-reserva-cita.md`, `docs/ai-log.md`; eliminado
`n8n-workflows/.gitkeep`.

**Comprobado** (Docker Desktop; `web/` y `legacy/` sin cambios; datos ficticios):
- Batería de 90 comprobaciones sobre el workflow activo → 90 OK, 0 fallos: válida por Nginx
  (HTTP 200, `Content-Type` JSON UTF-8, `SV-XXXXXX`, fecha de hoy aceptada, franjas
  `tarde,manana` normalizadas a `manana|tarde`), fila CSV enmascarada sin nombre ni apellidos,
  2 correos en Mailpit con From/Reply-To/asuntos/texto+HTML y escape (`&#39;`, `&lt;script&gt;`,
  `&quot;`, `&amp;`), campo desconocido ignorado, 33 casos inválidos directos + `null`/array/
  vacío → 400 exacto sin correos ni filas, JSON mal formado directo → 422 (documentado),
  sin `X-Api-Key` o con una falsa directo → 403, por Nginx malformado/texto plano/`{}` → 400
  exacto, honeypot → 200 genérico sin correos ni CSV y `WARN` solo con `peticion`, mensaje
  vacío/omitido → 200, logs nuevos sin PII ni secretos.
- Fallo de SMTP (Mailpit parado) → 502 JSON exacto, 0 correos, CSV sin cambios, logs sin PII.
- Fallo de escritura del CSV (permisos 444/555) → 502 JSON exacto, 2 correos ya enviados, CSV
  sin cambios. Se detectó que n8n guardaba la ejecución 101 con nombre y email en
  `execution_data`; con `EXECUTIONS_DATA_SAVE_ON_ERROR=none` se repitió y no se guardó ninguna
  ejecución nueva. La ejecución 101 anterior (datos ficticios) se poda en 24 h.
- Persistencia: `docker compose down` + `up -d` conserva las 14 filas del CSV y los 8 mensajes
  de Mailpit; workflow activo tras el reinicio (REST con login nuevo y un 200 posterior).
- Creación del CSV: apartado el CSV y lanzada una reserva por Nginx → se crea con cabecera y
  1 fila enmascarada (`SV-NA2JTM`); original restaurado (16 líneas).
- `X-Api-Key: falsa` con cuerpo válido por Nginx → 200 (`SV-4MR4TF`), +1 fila CSV, +2 correos.
- Importación en instalación limpia (`docker run --rm ... n8nio/n8n:3.7.6` + `n8n
  import:workflow --input=...`) → `Successfully imported 1 workflow` (`Mutua SafeVita - Reserva
  de cita`).
- `scripts/prueba_reserva.sh`: `bash -n` OK; modos `test` (sin escuchar → 404 con pista), `web`
  → 200 `SV-B5DT4Z`, `produccion` → 200 `SV-ARUXRB`.
- `python scripts/validar.py` → 8 OK, 0 avisos, 0 fallos; salida en la Evidencia rápida de la PR.
- Comprobaciones de Nginx/Docker para la checklist de la PR: `docker compose config --quiet`
  OK; `curl.exe -I http://127.0.0.1:8080/` con CSP y las 7 cabeceras de seguridad locales
  (HSTS no se envía en local por diseño); OPTIONS/GET/PUT/DELETE en `/api/reserva` → 405 con
  `Allow: POST`; ráfaga de POST → 429 con `Retry-After: 60`; `/.env`, `/.git/config`,
  `/legacy/...`, `/specs/...`, `/docs/...`, `/webhook/reserva`, `/rest/login`, `/n8n/` y
  `/n8n-workflows/reserva-cita.json` → 404; `git diff dev...HEAD -- web/` vacío y ningún
  archivo de datos en `web/` ni bajo el html del contenedor Nginx.
- Tras alinear `specs/00-seguridad.md` con la decisión del autor, `python scripts/validar.py`
  → 8 OK, 0 avisos, 0 fallos.

**Decisiones**:
- Añadir `EXECUTIONS_DATA_SAVE_ON_ERROR=none`: sin ello, un error manejado por la rama 502
  guardaba la ejecución con PII en la base interna de n8n (la spec solo hablaba de no guardar
  éxitos y podar errores).
- Convertir el 422 de n8n en Nginx (`error_page 400 422`) para cumplir el contrato 400 del
  JSON mal formado sin tocar el workflow; el 422 solo queda en el acceso directo al puerto 5678.
- Mantener el CSV dentro de `n8n_data` y alinear `specs/00-seguridad.md` (sección 2 y
  requisito 3) con esa decisión del autor (PR #17): ya no hay discrepancia. El requisito 3
  mantiene el tipo `No aplica` (no hay base de datos tradicional) y amplía su fase a
  `F2 (CSV), F3 si aplica`.
- Incluir `scripts/prueba_reserva.sh` en esta PR (petición expresa del autor) y documentarlo
  en el README.
- No tocar T-007 (PR #16 mergeada) en esta rama: su estado se actualizará en la PR de
  documentación posterior (regla 6).

**Pendiente**: ninguno.

---

## T-007 · Actualizar el ai-log tras los merges y corregir el flujo de PRs a dev

- **Fecha**: 2026-12-26
- **Fase**: 2
- **Issue**: #15
- **Rama**: `docs/15-actualizar-ai-log`
- **PR**: #16 (base `dev`; squash `d0b8bea`)
- **Estado**: mergeada; issue #15 cerrada y rama borrada

**Objetivo**: dejar el ai-log coherente con el estado real tras mergear las PR #12, #13 y #14,
corregir en el flujo de trabajo lo que no coincidía con la práctica (autocierre de issues en
PRs a `dev` y borrado de ramas tras squash) y fijar una regla para actualizar el estado de las
entradas después del merge.

**Hecho**:
- `docs/ai-log.md`:
  - Nueva regla 6: al mergear una PR, el estado de su entrada se actualiza en una PR de
    documentación posterior, sin trabajar directamente en `dev`.
  - T-006 (issue #4): PR #14 mergeada con squash `65563dc`; issue cerrada y rama borrada;
    eliminados de `Pendiente` la revisión/merge de la PR y la corrección de
    `docs/flujo-de-trabajo.md`.
  - T-005 (issue #3): PR #13 mergeada con squash `055729f`; issue cerrada y rama borrada;
    eliminados de `Pendiente` la revisión/merge de la PR y la issue #4 (ya hecha).
  - T-004 (issue #2): PR #12 mergeada con squash `8b443e6`; estado de implementación
    actualizado (issues #3 y #4 hechas; pendientes #5 y #6); eliminados de `Pendiente` la
    revisión/merge y la corrección del flujo (hecha en esta tarea).
- `docs/flujo-de-trabajo.md`:
  - En el flujo de la tarea: `Closes #N` enlaza la issue, pero en PRs hacia `dev` (que no es
    la rama por defecto) la issue **no** se cierra sola; se cierra a mano como *Completed*
    después del merge.
  - En el paso de merge: misma aclaración y recordatorio de mover la tarjeta a `Hecho`.
  - En ramas y limpieza local: tras *Squash and merge* la rama no queda como ancestro de
    `dev`, así que `git branch -d` puede fallar; se comprueba que el contenido está en `dev`
    (`git diff --stat dev rama` sin salida) y se borra con `git branch -D`.
  - Se añade que la entrada del `ai-log` se actualiza tras el merge en una PR de
    documentación posterior.

**Archivos**: `docs/ai-log.md`, `docs/flujo-de-trabajo.md`.

**Comprobado**:
- `git diff --stat dev chore/4-nginx-seguridad` → vacío; `git branch -D` tras el squash de
  la PR #14 (la rama no era ancestro de `dev`).
- `python scripts/validar.py` → 8 OK, 0 avisos, 0 fallos (salida en la Evidencia rápida de la
  PR).
- `web/` y `legacy/` sin cambios; sin secretos.

**Decisiones**:
- Actualizar también T-004 aunque la issue #15 se abrió pensando en T-005/T-006: tenía el
  mismo estado desfasado y la corrección era la misma.
- Hacerlo en una PR de documentación aparte y no en la issue #5, para que la PR del workflow
  n8n quede centrada en el código y la configuración.

**Pendiente**:
- Issue #6: pruebas globales e informe de seguridad de la fase 2.

---

## T-006 · Nginx: servir web/ y cabeceras de seguridad

- **Fecha**: 2026-12-26
- **Fase**: 2
- **Issue**: #4
- **Rama**: `chore/4-nginx-seguridad`
- **PR**: #14 (base `dev`; squash `65563dc`)
- **Estado**: mergeada; issue #4 cerrada y rama borrada

**Objetivo**: configurar Nginx como única puerta de entrada: servir solo `web/` con los tipos
MIME correctos, aplicar CSP y cabeceras de seguridad, bloquear rutas internas, hacer de proxy
de `POST /api/reserva` hacia n8n inyectando `X-Api-Key` desde `.env`, limitar tamaño y
peticiones y dejar logs sin datos sensibles.

**Hecho**:
- `nginx/templates/default.conf.template`: configuración completa de Nginx como plantilla.
  - Estático: `root /usr/share/nginx/html`, `try_files`, `autoindex off`, bloqueo de dotfiles
    y `*.md`, y `location ~* \.js$` para servir `.js` como `text/javascript` (la imagen base
    lo sirve como `application/javascript`).
  - Cabeceras: `include` de `security-headers.conf` en el `server` y en las `location` que
    añaden cabecera propia (405 y 429).
  - Bloqueos: `/webhook/`, `/rest/`, `/n8n/`, `/metrics` y `/healthz` → 404.
  - `location = /api/reserva`: solo `POST` (405 JSON + `Allow: POST`), solo
    `application/json` (415 JSON), `client_max_body_size 16k` (413 JSON), `limit_req` 5r/m
    con `burst=3 nodelay` y `limit_conn` 10 (429 JSON + `Retry-After: 60`), proxy a
    `http://n8n:5678/webhook/reserva` con `X-Api-Key` inyectada, `Cookie` vaciada,
    `X-Forwarded-For` sobrescrita, timeouts 5s/20s/20s y `proxy_intercept_errors` para
    convertir errores de n8n (401, 403, 404, 500, 502, 503, 504) en 502 JSON.
  - `location ^~ /api/`: cualquier otra ruta `/api/...` → 404 JSON (incluye `/api/empleo`
    hasta que la spec 03 defina su proxy y su clave).
  - Logs: `log_format safevita` sin query string ni User-Agent; `access_log` con ese formato
    y `error_log` a nivel `warn`.
- `nginx/security-headers.conf`: CSP estricta de la spec 00, `X-Content-Type-Options`,
  `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP y CORP, con `always`.
  HSTS no se envía en local.
- `nginx/Dockerfile`: copia `web/`, `nginx/templates/` y `nginx/security-headers.conf`;
  eliminado el `nginx/default.conf` de la #3.
- `docker-compose.yml`: el servicio `nginx` recibe `API_KEY_RESERVA` desde `.env` (obligatoria)
  y `NGINX_ENVSUBST_FILTER=API_KEY_RESERVA`; la plantilla se procesa al arrancar con
  `envsubst` y genera `/etc/nginx/conf.d/default.conf`.
- `.env.example`: comentario de `API_KEY_RESERVA` actualizado (caracteres seguros y uso desde
  la #4).
- `specs/02-reserva-cita.md`: estado, secciones 4.1/4.2 (plantilla, `envsubst`, MIME de `.js`,
  404 interceptado, `/api/empleo` en la #4) y criterios 6.2 marcados solo los probados.
- `README.md`: estado, árbol de `nginx/`, sección de Docker (reconstrucción y cambio de
  `API_KEY_RESERVA`) y hoja de ruta.

**Archivos**: `nginx/templates/default.conf.template`, `nginx/security-headers.conf`,
`nginx/Dockerfile`, `docker-compose.yml`, `.env.example`, `specs/02-reserva-cita.md`,
`README.md`, `docs/ai-log.md`; eliminado `nginx/default.conf`.

**Comprobado** (Docker Desktop 29.8.2, Docker Compose v5.5.1, `web/` sin modificar):
- `docker compose config --quiet` → código 0; `docker compose up -d --build nginx` → los tres
  servicios `running` y `healthy`; `nginx -t` → sintaxis correcta; logs sin avisos ni errores
  (solo las entradas `[error]` esperadas de las pruebas de 413 y 429).
- Plantilla: el `default.conf` generado tiene `proxy_set_header X-Api-Key "<valor>"` con una
  clave de 48 caracteres y 0 apariciones del marcador `API_KEY_RESERVA`. La imagen solo
  contiene el marcador en la plantilla; la clave real no aparece en `/etc/nginx` ni en
  `/usr/share/nginx/html` (comprobado pasando la clave por stdin, sin imprimirla).
- `curl -I http://127.0.0.1:8080/` → 200, `Server: nginx` sin versión, `Content-Type:
  text/html; charset=utf-8`, CSP, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, COOP y CORP.
- MIME: HTML `text/html; charset=utf-8`, CSS `text/css`, JS `text/javascript`, WebP
  `image/webp`, PNG `image/png`.
- Rutas bloqueadas → 404: `/.env`, `/.git/config`, `/legacy/indexMutuaB.html`,
  `/specs/00-seguridad.md`, `/docs/ai-log.md`, `/README.md`, `/nginx/default.conf`,
  `/docker-compose.yml`, `/webhook/reserva`, `/rest/`, `/n8n/`, `/metrics`, `/healthz`.
- Con `Origin: https://ejemplo.com` en `GET /`, `OPTIONS /api/reserva`, `POST /api/reserva` y
  `GET /api/reserva` no aparece ninguna cabecera `Access-Control-Allow-*`.
- `OPTIONS`, `GET`, `PUT` y `DELETE` a `/api/reserva` → 405 JSON
  `{"ok":false,"mensaje":"Método no permitido."}` con `Allow: POST`, `Content-Type:
  application/json; charset=utf-8` y cabeceras de seguridad.
- `POST` con `Content-Type: text/plain` → 415 JSON; `POST` JSON de 20 017 bytes → 413 JSON;
  `POST` JSON válido (sin workflow aún: n8n responde 404) → 502 JSON
  `{"ok":false,"mensaje":"No hemos podido tramitar tu solicitud. Inténtalo de nuevo más tarde."}`.
- `/api/otra`, `/api/reserva/` y `/api/empleo` → 404 JSON
  `{"ok":false,"mensaje":"Recurso no encontrado."}`.
- Ráfaga tras reiniciar Nginx: 6 `POST` JSON seguidos → 4 × 502 y 2 × 429; la siguiente → 429
  con `Retry-After: 60`, cuerpo JSON y cabeceras de seguridad; `GET /` durante el límite → 200.
- `POST` con `X-Api-Key: falsa` del cliente → 502 (no 403); la comprobación completa de que
  n8n recibe la clave correcta queda para la #5.
- Logs: `127.0.0.1 - [fecha] "GET /index.html HTTP/1.1" 200 22715` y
  `172.22.0.1 - [fecha] "POST /api/reserva HTTP/1.1" 502 95`; no aparecen `secreto123` (query
  string), `AgenteSecreto` (User-Agent) ni el cuerpo de prueba.
- Navegador (herramientas de navegador): `index.html`, `reservaOnline.html` y
  `solicitudTrabajo.html` cargan con la CSP activa y consola vacía; el diálogo de contacto
  abre (576×347) sin errores de consola; estilos aplicados y formularios con 13 y 27 campos.
  Un `fetch` manual a `/api/reserva` desde la página devuelve el 502 JSON esperado (sin
  workflow) y solo genera el error de red normal en consola, no una violación de CSP.
- `python scripts/validar.py` → 8 OK, 0 avisos, 0 fallos.

**Decisiones**:
- **Plantilla + `envsubst` con filtro**: `nginx/templates/default.conf.template` se procesa al
  arrancar con `NGINX_ENVSUBST_FILTER=API_KEY_RESERVA`; la clave se pasa como variable de
  entorno del contenedor desde `.env` y nunca se copia en la imagen. Compose la exige con
  `${API_KEY_RESERVA:?...}`.
- **`error_page` en la `location`**: en Nginx, declarar `error_page` dentro de una `location`
  anula los heredados del `server`. Por eso `/api/reserva` repite los `error_page` de 405, 413,
  415 y 429 además de los errores del proxy (se detectó al probar: al principio salían HTML).
- **404 del proxy interceptado**: se añadió 404 a los errores de n8n que se convierten en 502
  JSON para no mostrar su página de error si el webhook no existe (en la #4 aún no hay
  workflow). Actualizado en la spec 4.2.
- **`.js` como `text/javascript`**: la imagen `nginx:1.30.9-alpine` lo sirve como
  `application/javascript`; se corrige con una `location ~* \.js$`. `charset_types` se deja
  solo con `application/json` para evitar el aviso `duplicate MIME type "text/html"`.
- **`/api/empleo`**: en la #4 devuelve 404 JSON (cae en `location ^~ /api/`); su proxy, su
  clave y el límite de 6 MB se definirán en la spec 03, como dice la spec 02 (4.2). El
  criterio de la issue #4 sobre los 6 MB queda pendiente para esa spec.
- **`X-Forwarded-For`**: se sobrescribe con `$remote_addr` para no confiar en cabeceras del
  cliente. `Cookie` se vacía antes de reenviar a n8n.
- No se cambia `web/` ni `legacy/`; no se envía HSTS en local.

**Pendiente**:
- Issue #5: workflow de n8n, credenciales, CSV en `n8n_data` y correos; allí se completará la
  comprobación de que n8n ve la `X-Api-Key` correcta y se marcará el criterio pendiente de 6.2.
- Issue #6: pruebas globales e informe de seguridad de la fase 2.
- Spec 03 (fase 3): proxy de `/api/empleo`, su clave y el límite de 6 MB.

---

## T-005 · Docker Compose base (Nginx + n8n + Mailpit)

- **Fecha**: 2026-12-24
- **Fase**: 2
- **Issue**: #3
- **Rama**: `chore/3-docker-compose-base`
- **PR**: #13 (base `dev`; squash `055729f`)
- **Estado**: mergeada; issue #3 cerrada y rama borrada

**Objetivo**: levantar en local la infraestructura de la fase 2 con Docker Compose
(`nginx`, `n8n` y `mailpit`), con versiones fijadas, puertos solo en `127.0.0.1`, secretos
fuera de git, volúmenes persistentes y healthchecks, más una configuración mínima de Nginx que
sirva `web/`.

**Hecho**:
- `docker-compose.yml`: servicios `nginx`, `n8n` y `mailpit`; red dedicada `safevita`; volúmenes
  `n8n_data` (`/home/node/.n8n`) y `mailpit_data` (`/data`, `MP_DATABASE=/data/mailpit.db`);
  healthchecks (nginx `GET /` y mailpit `GET /livez` con el `wget` de la imagen; n8n
  `GET /healthz` con `node` y `fetch`) y `depends_on` sano: Mailpit → n8n → nginx.
- Puertos publicados solo en `127.0.0.1`: web `${WEB_PORT:-8080}`, editor de n8n
  `${N8N_ADMIN_PORT:-5678}` y UI de Mailpit `${MAILPIT_UI_PORT:-8025}`; el SMTP (1025) no se
  publica y queda dentro de la red interna.
- Versiones fijadas (sin `latest`): `nginx:1.30.9-alpine` como base de `nginx/Dockerfile`,
  `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`.
- Variables de n8n acordes a la spec 00/02: `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`,
  `N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`,
  `N8N_HIRING_BANNER_ENABLED=false`, `N8N_LOG_LEVEL=info`, `N8N_SECURE_COOKIE=false` (local),
  `GENERIC_TIMEZONE`/`TZ=Europe/Madrid`, `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`,
  `EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE=24`, `EXECUTIONS_DATA_MAX_COUNT=50`,
  y los secretos `N8N_ENCRYPTION_KEY` y `N8N_USER_MANAGEMENT_JWT_SECRET` desde `.env`.
- `.env.example` versionado con las 6 variables documentadas (`WEB_PORT`, `N8N_ADMIN_PORT`,
  `MAILPIT_UI_PORT`, `N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET`,
  `API_KEY_RESERVA`); `.env` local creado a partir de él con tres secretos aleatorios
  (`secrets.token_urlsafe(36)`), ignorado por git y nunca impreso ni commiteado.
- `nginx/default.conf`: configuración mínima que sirve `web/`, `server_tokens off`,
  `autoindex off`, bloqueo de dotfiles y `*.md`, y `try_files`. Las cabeceras/CSP, límites,
  proxy de `/api/reserva` con `X-Api-Key` y bloqueos completos son de la issue #4.
- `nginx/Dockerfile`, `nginx/.gitkeep` eliminado y `.dockerignore`: imagen local
  `safevita-nginx:local` con `COPY web/` y `COPY nginx/default.conf` (ver Decisiones).
- `README.md`: estado de la fase 2, árbol de carpetas actualizado, sección "Cómo levantar el
  entorno con Docker" (arranque, URLs, parada, logs, reconstrucción) y hoja de ruta.
- `specs/02-reserva-cita.md`: estado de la spec, alcance y sección 4.1/4.2 adaptados a la
  imagen construida con `Dockerfile`; criterios de la sección 6.1 marcados solo los probados.

**Archivos**: `docker-compose.yml`, `.env.example`, `.dockerignore`, `nginx/Dockerfile`,
`nginx/default.conf`, `specs/02-reserva-cita.md`, `README.md`, `docs/ai-log.md`.

**Comprobado** (Docker Desktop 29.8.2, Docker Compose v5.5.1, `web/` sin modificar):
- `docker compose config --quiet` → código 0, sin variables sin definir; servicios `mailpit`,
  `n8n`, `nginx`.
- `docker compose up -d --build` → los tres servicios `running` y `healthy`.
- Puertos en escucha: 8080, 5678 y 8025 solo en `127.0.0.1`; 1025 sin publicar. Prueba desde
  la IP de la red local (`http://172.31.96.1:8080/`): conexión rechazada.
- `curl -I http://127.0.0.1:8080/` → `200 OK`, `Server: nginx` sin versión; título de
  `web/index.html`; `reservaOnline.html` y `solicitudTrabajo.html` → 200.
- Tipos MIME: `.css` → `text/css`, `.js` → `application/javascript`, `.webp` → `image/webp`,
  `.png` → `image/png` (el `charset=utf-8` en HTML/JS y `text/javascript` se ajustan en la #4).
- Rutas privadas → 404: `/.env`, `/.git/config`, `/legacy/indexMutuaB.html`,
  `/specs/00-seguridad.md`, `/README.md`, `/nginx/default.conf`, `/docker-compose.yml`.
- Correo de prueba enviado por SMTP desde el contenedor de n8n a `mailpit:1025` (script Node
  puntual sin datos reales) y capturado en Mailpit: API `/api/v1/messages` → `total=1`,
  asunto "Prueba de Mailpit (issue #3)", de `citas@mutuasafevita.es` a
  `recepcion@mutuasafevita.es`. Mensaje borrado después por la API (`total=0`).
- Persistencia: archivo de prueba en `/home/node/.n8n/safevita/prueba-persistencia.txt`;
  `docker compose down` + `docker compose up -d` (sin `-v`); los tres vuelven a `healthy`, el
  archivo sigue con su contenido y Mailpit conserva el correo (`total=1`). Artefactos de
  prueba borrados después.
- Endpoints: nginx `/` → 200, n8n `/healthz` → 200, Mailpit `/` → 200.
- Logs: n8n 3.7.6 arranca, aplica migraciones y muestra el editor en `http://localhost:5678`;
  único aviso relevante: el task runner interno de Python no arranca porque la imagen no trae
  Python (no se usa en este proyecto). Sin datos personales en los logs revisados.
- `git check-ignore -v .env` → `.gitignore:2`; `git status` no muestra `.env`; solo aparece
  `.env.example`. `python scripts/validar.py` → 8 OK, 0 avisos, 0 fallos.

**Decisiones**:
- **Imagen local de Nginx con `Dockerfile` en vez de *bind mounts***. El proyecto está en `F:`,
  una unidad extraíble FAT32; Docker Desktop en Windows no la comparte y los montajes desde
  `F:` llegan vacíos al contenedor (comprobado con `ls` dentro del contenedor y comparando con
  un montaje desde `C:`). Se construye `safevita-nginx:local` con `COPY` de `web/` y de
  `nginx/default.conf`; `.dockerignore` limita el contexto a `web/` y `nginx/`. Tras cambiar
  `web/` o `nginx/` hay que reconstruir (`docker compose up -d --build nginx`). La spec 02 se
  actualiza en esta misma rama. El *bind mount* de archivo suelto falló primero; el de carpeta
  también, por la misma causa de la unidad `F:`.
- En la #4 la `X-Api-Key` se inyectará al arrancar Nginx con plantilla + `envsubst` desde una
  variable de entorno del contenedor, nunca copiada en la imagen.
- `safevita-nginx:local` es un nombre local (sin versión): la versión fijada es la imagen base
  `nginx:1.30.9-alpine` del `Dockerfile`.
- No se cambia `web/` en esta tarea; el frontend se sirve tal cual.

**Pendiente**:
- Issue #5: workflow de n8n, credenciales, CSV en `n8n_data` y correos; allí se marcará el
  criterio pendiente de 6.1 sobre `reservas.csv`.
- Issue #6: pruebas globales e informe de seguridad de la fase 2.
- En n8n 3.7.6 aparece un aviso de deprecación del modo interno de task runners; no afecta a
  este proyecto (no se usan nodos Python). Se revisará si una versión futura lo exige.

---

## T-004 · Spec 02 — reserva de cita

- **Fecha**: 2026-12-23
- **Fase**: 2
- **Issue**: #2
- **Rama**: `docs/2-spec-reserva-cita`
- **PR**: #12 (base `dev`; squash `8b443e6`)
- **Estado**: mergeada; implementación en curso (issues #3 y #4 hechas; pendientes #5 y #6)

**Objetivo**: escribir antes de programar la spec de la fase 2 (reserva de cita): Docker
Compose con Nginx + n8n + Mailpit, contrato real de `POST /api/reserva`, validaciones en
servidor, respuestas HTTP, correos, registro enmascarado y criterios de aceptación.

**Hecho**:
- `specs/02-reserva-cita.md`: spec completa con objetivo, alcance (incluido y fuera de
  alcance), requisitos funcionales y tabla de cumplimiento de los requisitos de
  `00-seguridad.md` aplicables a la fase 2.
- Diseño de la infraestructura: servicios `nginx`, `n8n` y `mailpit` con imágenes fijadas por
  versión, puertos publicados solo en `127.0.0.1`, red interna de Compose, healthchecks,
  variables de `.env` (`.env.example` versionado) y variables fijas de n8n.
- Diseño de Nginx: solo `web/` montado en lectura, CSP y cabeceras de seguridad, bloqueo de
  dotfiles y `*.md`, `/api/reserva` solo `POST` con `Content-Type` JSON, límites
  `limit_req`/`limit_conn`, body 16 kB, `X-Api-Key` inyectada y sobrescrita desde `.env`,
  errores del proxy convertidos en 502 JSON, sin CORS, logs sin query string ni cuerpos.
- Listas blancas extraídas del formulario real `web/reservaOnline.html`: 21 especialidades,
  50 médicos con su especialidad y 2 franjas (`manana`, `tarde`). En la sección 4.3 se
  explica en lenguaje llano qué es una lista blanca y por qué hace falta (a petición del
  autor tras la revisión de la PR).
- Reglas de validación de servidor para cada campo (nombres, teléfono, email,
  beneficiario, especialidad/médico y sus nombres canónicos, fecha en `Europe/Madrid`,
  franjas, mensaje, privacidad y honeypot `website`).
- Contrato de datos revisado contra `datosReserva()` de `web/js/app.js` (JSON, sin cookies,
  mismos nombres de campo y comportamiento esperado de `app.js` con las respuestas, incluido
  el honeypot sin código).
- Tabla de respuestas HTTP (200 éxito y honeypot, 400, 404, 405, 413, 415, 429, 502) con
  mensajes en español sin detalles internos.
- Correos (acuse al paciente y aviso interno a recepción) con Mailpit en local, aviso de que
  es un acuse y no una cita confirmada, y escapado de HTML.
- Workflow de n8n previsto (Webhook con Header Auth, Code de validación, CSV, dos correos,
  Respond to Webhook), credenciales cifradas fuera del repo y enmascarado de datos para el
  CSV (`/home/node/.n8n/safevita/reservas.csv`) y logs.
- Criterios de aceptación separados por issue (#3 Compose, #4 Nginx, #5 n8n y correos,
  #6 pruebas globales e informe), todos sin marcar (`[ ]`) a la espera de implementar.
- `specs/README.md` y `README.md` actualizados: enlace a la spec 02 y estado "propuesta".

**Archivos**: `specs/02-reserva-cita.md`, `specs/README.md`, `README.md`,
`docs/ai-log.md`.

**Comprobado**:
- Contraste del contrato de la sección 5 y de las listas blancas de la sección 4.3 con
  `web/js/app.js` y `web/reservaOnline.html` (lectura directa, sin modificar `web/`).
- `python scripts/validar.py` en el estado de la rama: sin fallos ni avisos (salida pegada en
  la Evidencia rápida de la PR).
- `git status` y `git diff --stat`: solo cambian ficheros de `specs/`, `README.md` y
  `docs/ai-log.md`; `web/` y `legacy/` sin cambios.

**Pendiente**:
- Implementar las issues #5 (workflow y correos) y #6 (pruebas globales e informe de
  seguridad de la fase 2); las #3 y #4 ya están hechas. Los criterios de aceptación solo se
  marcan cuando se prueban de verdad.
- Si al implementar n8n aparece una limitación de la versión fijada (por ejemplo, nodos o
  variables con otro nombre), se anotará en la spec y en el informe F2 en la misma rama.

---

## T-003 · Flujo de trabajo, ai-log y guía para agentes

- **Fecha**: 2026-12-23
- **Fase**: 0 / transversal
- **Issue**: #1
- **Rama**: `docs/flujo-trabajo-y-agentes`
- **PR**: #11 (base `dev`) — mergeada por el autor (`eb7955d`); rama borrada e issue #1 cerrada
- **Estado**: completada

**Objetivo**: dejar preparado el modo de trabajo del repositorio en GitHub para un proyecto
personal con un solo autor y agentes de IA: esquema de carpetas documentado, registro de
tareas, ramas `main`/`dev`, una rama y una PR por tarea, GitHub Projects con subtareas y
normas para agentes.

**Hecho**:
- `README.md`: sección "Esquema de carpetas" con el árbol completo y la descripción de cada
  carpeta/archivo, resumen del flujo de trabajo y enlaces a la documentación de proceso.
- `docs/ai-log.md`: este registro, con las tareas anteriores (Fase 0 y Fase 1) importadas.
- `docs/flujo-de-trabajo.md`: ramas, issues/subtareas, configuración de GitHub Projects,
  flujo de una PR (revisión, squash, borrado de rama), puesta en marcha con Git Bash y
  aclaración sobre `.env`/entorno virtual de Python.
- `AGENTS.md`: instrucciones para agentes (lectura previa, flujo interno de una tarea,
  reglas de seguridad, convenciones, formato del ai-log, pruebas, qué no hacer y definición
  de "terminado").
- `.github/ISSUE_TEMPLATE/`: plantillas `tarea.md`, `bug.md` y `config.yml`.
- `.github/pull_request_template.md`: plantilla de PR mejorada a partir de la del autor:
  "Evidencia rápida" (salida real de pruebas), cierre de issue, resumen, tipo de cambio,
  juego de pruebas por áreas (comunes, frontend, Docker/Nginx/n8n), cómo se ha probado,
  notas/riesgos y revisión del autor. Solo se marca lo que se prueba de verdad.
- `scripts/validar.py`: validador automático previo a cada PR (solo Python estándar):
  patrones prohibidos en `web/`, recursos externos, referencias locales HTML/CSS, enlaces
  markdown, secretos evidentes, `.env` ignorado/no versionado, `legacy/` sin cambios frente
  a `dev` y sintaxis de `web/js/app.js` con `node --check`.
- `.gitattributes`: normalización de finales de línea (LF; scripts de Windows en CRLF).
- `.gitignore`: añadidos `.venv/`, `venv/`, `__pycache__/`, `*.pyc` y `node_modules/`.
- Repositorio git inicializado en local: commit inicial en `main` con el estado previo
  (Fases 0 y 1), rama `dev` en el mismo commit y rama de esta tarea
  `docs/flujo-trabajo-y-agentes`.

**Archivos**: `README.md`, `AGENTS.md`, `.gitattributes`, `.gitignore`,
`docs/ai-log.md`, `docs/flujo-de-trabajo.md`, `docs/informe-seguridad-fase-1.md`,
`.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/{tarea.md,bug.md,config.yml}`,
`scripts/validar.py`, `specs/README.md`.

**Comprobado**:
- `git status` y `git log --oneline --decorate --all` antes y después de los commits.
- Revisión automática de enlaces markdown locales entre README, specs y docs: 0 rotos.
- Comprobación de que no se ha añadido ningún secreto ni `.env` y de que `legacy/` no se ha
  modificado en esta tarea.
- Los ficheros `.github/` y `docs/` no se sirven desde `web/` (siguen fuera de la carpeta
  publicada).
- `python scripts/validar.py` en el estado actual: 8 OK, 0 avisos, 0 fallos (117 referencias
  locales, 25 enlaces markdown, 5 archivos web y 21 de texto revisados).
- Prueba negativa del validador en una copia temporal: detecta `innerHTML`, recurso externo,
  referencia local rota, enlace markdown roto y token falso, y devuelve código de salida 1.
- El seguimiento de tareas se hace con **GitHub Projects** (planificación) + **PRs** +
  **`docs/ai-log.md`** (registro). No se usa seguimiento "Daily" por ser un proyecto personal.
- Las tareas grandes se parten con listas `- [ ]` o con sub-issues (hijas) cuando el trabajo
  se puede completar por separado.
- `main` solo se actualiza al final (o en un hito acordado) con una PR desde `dev`; todas las
  tareas entran en `dev` por PR. Excepción de arranque: el estado anterior a git se importa
  en el primer commit de `main`.
- No hace falta `.env` ni entorno virtual todavía: el `.env` (secretos, solo para Docker
  Compose) llegará en la fase 2 y el `venv` solo si se instalan paquetes de Python.
- En la unidad `F:` git exige `safe.directory` (ya añadido en esta máquina).
- Configuración de GitHub decidida con el autor: **Fase = Milestone** del repositorio y
  **Prioridad = etiquetas con color** (`prioridad-alta` rojo `#B60205`, `prioridad-media`
  naranja `#D97706`, `prioridad-baja` azul `#1D76DB`), sin campos personalizados en el
  Project. El tipo de tarea puede ir en etiquetas o en el prefijo del título.
- El Project `Mutua SafeVita SDD` ya existe en GitHub (lo creó el autor); las etiquetas de
  prioridad y los hitos están pendientes de crear desde la web (el asistente no tiene `gh`
  ni sesión de GitHub en esta máquina).

**Pendiente**:
- Hitos (`Fase 2 — Reserva`, `Fase 3 — Empleo`, `Producción`), etiquetas de prioridad e
  issues #1–#10: creados y añadidos al Project (confirmado por el autor; falta configurar
  las reglas de rama si se quieren). Auto-add to project configurado por el autor.
- Valorar más adelante un workflow de GitHub Actions que ejecute `scripts/validar.py` en
  cada PR.

---

## T-002 · Fase 1 — Frontend nuevo (HTML, CSS propio y JavaScript)

- **Fecha**: 2026-12-23 (sesión previa a la inicialización de git; registrado al crear el ai-log)
- **Fase**: 1
- **Issue / PR**: no existían (trabajo anterior al uso de git)
- **Rama**: — (se importó en el commit inicial)
- **Estado**: completada; quedan pendientes los criterios que dependen de las fases 2 y 3

**Objetivo**: rehacer las tres páginas de la web con HTML semántico, CSS propio sin Bootstrap,
JavaScript sin librerías, accesibilidad, validación en cliente y envío preparado para n8n.

**Hecho**:
- `web/index.html`, `web/reservaOnline.html`, `web/solicitudTrabajo.html`: contenido migrado y
  corregido (sin tarjeta ni contraseña; sin carrusel; política de privacidad como demo).
- `web/css/styles.css`: CSS propio con variables, paleta azul petróleo/verde agua, responsive
  (900 px y 620 px) y `prefers-reduced-motion`.
- `web/js/app.js`: menú móvil, desplegables, `<dialog>` de contacto, validación en español de
  ambos formularios, preselección por `?especialidad=`, envío a `/api/reserva` (JSON) y
  `/api/empleo` (multipart).
- `web/assets/`: 24 imágenes renombradas y optimizadas (WebP/PNG); de ~13 MB a 0,55 MB.
- `specs/00-seguridad.md`: clasificación de los 27 requisitos (17 aplican, 4 adaptados, 6 no
  aplican hoy) y reglas permanentes.
- `specs/01-ui-ux.md`: spec del frontend con paleta, campos, contrato con n8n y criterios de
  aceptación (marcados solo los probados).
- `docs/informe-seguridad-fase-1.md`: comprobaciones, fallos corregidos, riesgos abiertos y
  compromisos de las siguientes fases.
- README raíz, `specs/README.md` y `legacy/v1-bootstrap/README.md` actualizados.

**Archivos**: `web/**`, `specs/00-seguridad.md`, `specs/01-ui-ux.md`, `specs/README.md`,
`docs/informe-seguridad-fase-1.md`, `README.md`, `legacy/v1-bootstrap/README.md`.

**Comprobado**:
- Lighthouse en las tres páginas (servidor estático local): Accesibilidad 100, Buenas
  prácticas 100, SEO 100.
- Reserva: envío vacío (9 errores, foco en Nombre), teléfono inválido, fecha pasada, envío
  válido sin backend (alerta de error visible), preselección de Cardiología y slug inexistente.
- Empleo: envío vacío (8 errores), CV `.txt` rechazado, PDF de 5,5 MB rechazado, URL
  `javascript:` rechazada, envío válido sin backend (alerta de error visible).
- Revisión estática: 0 `innerHTML`/`eval`/scripts inline/manejadores inline/estilos inline,
  0 recursos externos cargados, 0 secretos, 59 referencias locales sin roturas, 17 enlaces
  `target="_blank"` con `rel="noopener noreferrer"` por página.
- Servidor local limitado a `web/`: `/.gitignore`, `/legacy/...`, `/specs/...`, `/docs/...`
  devuelven 404; POST a `/api/reserva` devuelve 501 (no hay backend todavía).
- Fallos encontrados y corregidos: botón "Menú" visible en escritorio; `style` inline en
  empleo; `pattern` del teléfono inválido en Chromium (paréntesis sin escapar); mensaje pobre
  para fecha pasada; Cardiología duplicada y valores repetidos en el `select` original.

**Decisiones**:
- CSS propio sin Bootstrap; sin CDN, sin cookies, sin analítica.
- El navegador solo habla con `/api/...` del mismo origen; los secretos y n8n no se exponen.
- La validación en cliente es comodidad; la validación real se hará en n8n (fases 2 y 3).
- Se mantiene el contenido original salvo errores evidentes; se avisó de que las "pruebas
  cardiológicas" originales son en realidad de imagen y se dejaron tal cual.

**Pendiente**:
- Envío real con éxito contra los webhooks de n8n (fases 2 y 3).
- CSP, cabeceras, rate limit y validación en servidor (fase 2).
- Pruebas en Firefox/Safari, lector de pantalla, móvil físico y vista a 390 px.
- Confirmar tipo MIME `image/webp` en Nginx al migrar del servidor de Python.
- Inicializar git y subir el proyecto a GitHub (se hace en T-003).

---

## T-001 · Fase 0 — Estructura del proyecto y versión original archivada

- **Fecha**: sesión previa a la inicialización de git (registrado el 2026-12-23; fecha original no anotada)
- **Fase**: 0
- **Issue / PR**: no existían
- **Rama**: — (se importó en el commit inicial)
- **Estado**: completada

**Objetivo**: crear la base del proyecto SDD y conservar la versión original de Bootstrap sin
tocar como referencia.

**Hecho**:
- Estructura de carpetas: `specs/`, `web/{css,js,assets}/`, `nginx/`, `n8n-workflows/`,
  `legacy/v1-bootstrap/`.
- `README.md` inicial, `.gitignore` y `specs/README.md` con las reglas SDD.
- `specs/000-plantilla-spec.md`.
- Copia sin modificar de los 4 archivos originales en `legacy/v1-bootstrap/` y README con la
  auditoría de problemas conocidos (campos con `name` repetido, botón de envío oculto en el
  desplegable, falta de `enctype`, radios sin `value`, enlaces sin `https://`, etc.).
- Análisis de las imágenes originales: 13 MB, algunas en formato incorrecto respecto a su
  extensión (`VistaGralSafeVita.png` era WebP).

**Archivos**: `legacy/v1-bootstrap/**`, `specs/README.md`, `specs/000-plantilla-spec.md`,
`README.md`, `.gitignore` y la estructura de carpetas.

**Comprobado**: los archivos originales se copiaron sin modificar; el README de `legacy/`
enumera los problemas detectados. La optimización de imágenes y el frontend se hicieron en T-002.

**Decisiones**: CSS propio sin Bootstrap; quitar tarjeta y contraseña del formulario de
reserva; arquitectura Nginx + n8n + Mailpit sin base de datos; SDD (spec antes que código).

**Pendiente**: cubierto por T-002 y T-003.
