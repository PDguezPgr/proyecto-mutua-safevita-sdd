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

---

## T-004 · Spec 02 — reserva de cita

- **Fecha**: 2026-12-23
- **Fase**: 2
- **Issue**: #2
- **Rama**: `docs/2-spec-reserva-cita`
- **PR**: #12 (base `dev`)
- **Estado**: PR abierta; pendiente revisión y merge del autor; implementación pendiente (issues #3–#6)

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
- Revisión y aprobación de la spec por el autor (se aprueba al mergear la PR).
- Implementar las issues #3 (Docker Compose), #4 (Nginx), #5 (workflow y correos) y #6
  (pruebas globales e informe de seguridad de la fase 2). Los criterios de aceptación solo
  se marcarán cuando se prueben de verdad.
- Corregir en `docs/flujo-de-trabajo.md` (en otra tarea, para no mezclar cambios) la
  afirmación de que una PR a `dev` cierra la issue automáticamente: al no ser `dev` la rama
  por defecto, hay que cerrarla a mano.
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
