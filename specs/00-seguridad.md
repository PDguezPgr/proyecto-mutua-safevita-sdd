# Spec 00 — Seguridad y clasificación de los 27 requisitos

- **Estado**: aprobada (reglas permanentes del proyecto)
- **Fase**: transversal; se completa en las fases 2 y 3 y en la revisión final en local (issue #10); no hay despliegue en producción previsto
- **Depende de**: nada. Es la base que condiciona las specs 01, 02 y 03.

## 1. Objetivo

Dejar por escrito qué de la lista de 27 requisitos de seguridad aportada por el autor
aplica de verdad a esta arquitectura, qué no aplica y por qué, y cómo se va a cumplir
cada uno. El objetivo es honesto: **no aparentar una seguridad que el proyecto no
tiene todavía**. Esta web es un proyecto de aprendizaje, sirve páginas estáticas y
habla con webhooks de n8n; no tiene login de usuarios, ni base de datos, ni pagos.

La regla de oro: si una medida no está implementada y probada en la fase en curso,
figura como **pendiente** en la tabla y en el informe.

## 2. Arquitectura de referencia

```
Navegador  ──►  Nginx (HTTP en local; HTTPS solo si algún día se publica)  ──►  n8n (solo red interna)
   │              ├── sirve web/ (HTML, CSS, JS, assets)      │
   │              ├── POST /api/reserva  ──►  webhook n8n ─────┤──►  correo (Mailpit en local; SMTP real solo si se publica)
   │              └── POST /api/empleo   ──►  webhook n8n ─────┤──►  registro (hoja/CSV si hace falta)
   │                                                          └──►  nada más expuesto
   └── mismo origen: el navegador nunca ve la URL ni las claves de n8n
```

- **Sin base de datos tradicional**. Los CSV de reservas (fase 2) y de candidaturas (fase 3)
  viven en el volumen privado `n8n_data` (`/home/node/.n8n/safevita/reservas.csv` y
  `/home/node/.n8n/safevita/empleo.csv`), fuera de `web/`, sin URL pública y con los datos
  enmascarados (specs 02 y 03). El `database.sqlite` interno de n8n no guarda filas vivas de
  las ejecuciones (`execution_entity`/`execution_data` en `(0,0)`), pero en la fase 3 se
  comprobó que los campos de texto del formulario pueden quedar en sus páginas libres y en el
  WAL (ver fila 3 e informe F3, sección 4.1).
- **Sin login de usuarios** ni contraseñas propias. El único panel autenticado es el
  editor de n8n, que es herramienta de administración.
- **Sin cookies propias** en la web. Sin analítica, sin fuentes ni CDN externos.

## 3. Clasificación de los 27 requisitos

Leyenda de la columna **Estado**: `Hecho F1` / `Hecho F2` / `Hecho F3` (existe y se ha
probado en esa fase, en local), `Parcial F1` / `Parcial F2` / `Parcial F3` (hay una parte
hecha o probada y el resto está fuera de alcance o no previsto), `Revisión local #10` (la
revisión final de seguridad en local de la issue #10 lo cerró o lo dejó documentado),
`No previsto` (depende de un despliegue en producción que no está previsto) o `No aplica
hoy`. Tras la fase 3 ya no queda ningún `Pendiente F3`: la revisión final en local (issue
#10) pasó `gitleaks`, configuró Dependabot (sus PRs de versión se desactivaron al cerrar el
proyecto en la issue #41, tras cerrar sin mergear la PR #40), ejecutó el escaneo local de
imágenes con Trivy, decidió sobre el residuo SQLite y escribió el informe final; lo que
depende de publicar en producción real (HTTPS/HSTS, IP/VPN del editor, SMTP real) figura como **no previsto**, no
como hecho. La columna **Tipo**: `Aplica`, `Adaptado` (existe el riesgo pero se resuelve de
otra forma) o `No aplica`.

| # | Requisito | Tipo | ¿Cómo se cumple / por qué no aplica? | Fase | Estado |
|---|---|---|---|---|---|
| 1 | Autenticación sólida | Adaptado | No hay login de usuarios. La única autenticación es el editor de n8n: en local escucha solo en `127.0.0.1:5678`, Nginx no publica `/rest/`, `/n8n/` ni `/webhook/` (404 probado en F2 y repetido en F3 con `/rest/login`, `/n8n/`, `/webhook/empleo` y `/webhook/reserva`) y la API REST directa sin sesión responde 401. `N8N_USER_MANAGEMENT_JWT_SECRET` propio. Si algún día se publica: contraseña larga, propietario único, `N8N_SECURE_COOKIE=true` y editor tras IP permitida/VPN (no previsto). | F2, F3 (local) | Parcial F2/F3 (local probado; producción no prevista) |
| 2 | Claves API fuera del navegador | Aplica | `web/` (29 archivos revisados, sin cambios en F3) no contiene ninguna clave, token, cabecera `X-Api-Key` ni URL de n8n; solo llama a `/api/reserva` y `/api/empleo` del mismo origen. En el E2E real de F3 el navegador no envió `X-Api-Key` y la respuesta no la incluía. Los secretos viven en `.env` (ignorado por git) y en credenciales cifradas de n8n; la imagen Nginx no contiene la clave. Historial y árbol de trabajo sin los valores actuales de `.env` (revisado en F2 y F3). | F1 (revisado), F2, F3 | Hecho F3 (local) |
| 3 | Proteger la base de datos | No aplica | No hay base de datos tradicional. Los CSV `reservas.csv` (F2) y `empleo.csv` (F3) viven en el volumen privado `n8n_data` (`/home/node/.n8n/safevita/`), fuera de `web/` y de la imagen Nginx (0 CSV), sin URL pública y con los datos enmascarados de las specs 02 y 03. n8n no conserva ejecuciones al terminar: `execution_entity` y `execution_data` quedan en `(0,0)` (con `EXECUTIONS_DATA_PRUNE=false` se borran físicamente; verificado tras el E2E de éxito y de error) y `storage` queda sin archivos. **Hallazgo F3 (limitación abierta)**: los campos de texto del formulario pueden quedar en páginas libres y en el WAL de `database.sqlite` de n8n aunque no haya filas vivas; el binario/marca del CV no aparece y un `VACUUM` en una copia lo elimina (informe F3, sección 4.1). **Decisión de la revisión final (issue #10)**: con datos ficticios y sin despliegue, el residuo se acepta y documenta como limitación conocida de n8n 3.7.6, con recomendación de mantenimiento (compactar/`VACUUM` con n8n parado o recrear el volumen; controlar el volumen y las copias); si algún día se publica, habrá que revisarlo. | F2 (CSV reservas), F3 (CSV empleo) | No aplica hoy (CSV de F2 y F3 probados); residuo SQLite aceptado y documentado (#10) |
| 4 | Forzar HTTPS | Aplica | No hay despliegue en producción previsto: no se implanta HTTPS real ni HSTS. En local se usa HTTP a propósito y no se envía HSTS (comprobado en F2; F3 mantiene HTTP local sin HSTS). Si algún día se decide publicar: redirección 301 de HTTP a HTTPS, HSTS (`max-age=31536000; includeSubDomains`) y certificado gestionado por el proveedor o Let's Encrypt. | — | No previsto (sin despliegue); en local HTTP a propósito, sin HSTS |
| 5 | Hashear contraseñas | No aplica | No hay contraseñas de usuarios. La única contraseña (panel n8n) la gestiona n8n con bcrypt. Si algún día hay login propio, se usará argon2id o bcrypt con coste alto. | — | No aplica hoy |
| 6 | Validar en el servidor | Aplica | F1 valida en el navegador solo por comodidad; **la validación real va en n8n** (nodo Code): campos obligatorios, longitudes, formato de email/teléfono/fecha, listas blancas de especialidad, médico, puestos y franjas, coherencia entre campos y `privacidad` (`true` en reserva, `acepto` en empleo). Rechazo con HTTP 400/413/415 y `{ ok: false, mensaje }`. F2: 109 comprobaciones directas al workflow y 46 de éxito por Nginx. F3 (`/api/empleo`): 114 de HTTP, 329 de validación, 165 de éxito/fallos y E2E real (éxito y 415 forzado). Nginx valida método, `Content-Type` multipart con boundary y tamaño; n8n valida todos los campos, los 14 puestos de la lista blanca, las franjas, `perfil_url`, `mensaje`, honeypot y CV (presencia, unicidad, 0 bytes, nombre, extensión, MIME, firma, DOCX y 5 MiB). | F2, F3 | Hecho F3 (local) |
| 7 | Proteger del XSS | Aplica | F1: JS propio usando solo `textContent` y `setAttribute`; sin `innerHTML`, sin scripts inline, sin manejadores `on*`, sin `style` inline, sin `eval`. F2 y F3: CSP estricta en Nginx (`default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `font-src 'self'`, `connect-src 'self'`, `form-action 'self'`, `base-uri 'none'`, `frame-ancestors 'none'`, `object-src 'none'`) en todas las respuestas, una sola CSP en los 200 (se oculta la de n8n), validación por lista blanca en n8n y escape de `& < > " '` al montar los correos HTML. F3: `<script>` en `mensaje` → 200 con HTML del aviso y del acuse escapado y CSV con `[omitido: N caracteres]`; `<script>` en `nombre` → 400; URL del perfil como texto, sin `<a href>`; E2E real con 1 CSP y consola vacía en el éxito (solo el 415 esperado en el error forzado). | F1 (frontend), F2, F3 | Hecho F3 (local) |
| 8 | Registrar y vigilar actividad sospechosa | Adaptado | F1 no tiene backend ni logs propios. F2: logs de Nginx (access/error) sin query string, User-Agent ni cuerpos, y de n8n a nivel `info` con `peticion`, campos fallidos y código de referencia, sin datos personales completos; honeypot deja `WARN`. F3: logs `[empleo]` solo con `peticion`, campos fallidos y código; honeypot y rechazo 415 dejan `WARN`; access log `safevita` sin query string, User-Agent, cuerpos ni nombre de archivo; CSV enmascarado; `n8nEventLog.log` sin PII ni marca del CV; ejecuciones `(0,0)`. Revisados logs de éxito, fallos, XSS, E2E y rotación sin PII ni secretos. Sin SIEM ni alertas automáticas: vigilancia manual de 400/413/415/429/honeypot. Limitación del residuo SQLite en #3. | F2, F3 | Parcial F3 (local; sin SIEM) |
| 9 | Blindar rutas de administración | Aplica | Nginx solo expone `web/` y las locations `= /api/reserva` y `= /api/empleo` como proxy a n8n. F2: probadas 28 rutas internas (`/.env`, `/.git/config`, `/legacy/...`, `/specs/...`, `/docs/...`, `/nginx/...`, `/n8n-workflows/...`, `/scripts/...`, `/webhook/`, `/rest/`, `/n8n/`, `/metrics`, `/healthz`, etc.) → 404; `/api/otra` y `/api/reserva/` → 404 JSON; `/api/empleo` → 404 JSON (aún no existía). F3: `/api/empleo/`, `/api/empleo/algo` y `/api/otra` → 404 JSON; `/webhook/empleo`, `/webhook/reserva`, `/rest/login`, `/n8n/`, `/metrics`, `/healthz`, `/.env`, `/specs/03-solicitud-empleo.md`, `/n8n-workflows/solicitud-empleo.json`, `/empleo.csv` y `/safevita/empleo.csv` → 404 HTML genérico sin detalles internos. n8n escucha solo en `127.0.0.1:5678`; si algún día se publica, el editor se protege con IP permitida/VPN (no previsto). | F2, F3 | Hecho F3 (local) |
| 10 | Consultas parametrizadas | No aplica | No hay SQL ni ORM. Si se añadiera una base de datos, se usarían consultas parametrizadas o un ORM; nunca concatenar cadenas. | — | No aplica hoy |
| 11 | Revisar variables de entorno | Aplica | `.env` en `.gitignore` (no versionado); `.env.example` documenta cada variable con valores de ejemplo y, desde F3, `API_KEY_EMPLEO` con marcador y sin valores reales. F3: `API_KEY_EMPLEO` distinta de `API_KEY_RESERVA` y de 43 caracteres; solo Nginx recibe `API_KEY_EMPLEO` (n8n no la tiene como variable de entorno); `NGINX_ENVSUBST_FILTER` cubre `API_KEY_RESERVA\|API_KEY_EMPLEO`; la plantilla generada no conserva placeholders. En n8n: `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, `N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`, `N8N_HIRING_BANNER_ENABLED=false`, `N8N_LOG_LEVEL=info`; en F2 se cambió `EXECUTIONS_DATA_PRUNE` a `false` tras comprobar que con la poda activa n8n 3.x retenía ejecuciones con PII (informe F2). Revisión final en local hecha en la issue #10 (revisión de variables y secretos, árbol e historial sin los valores de `.env`; ver #24). Producción no prevista. | F2, F3, #10 (local) | Hecho F3 + revisión local #10 (sin producción) |
| 12 | Límite de peticiones | Aplica | Nginx: `limit_req_zone` por IP sobre `/api/reserva` (5r/m, burst 3) y, desde F3, zona propia `api_empleo` (5r/m, burst 3, `nodelay`, `limit_conn` 10) sobre `/api/empleo`; 429 JSON con `Retry-After: 60`. F2: ráfaga de 6 POST a `/api/reserva` → `400,400,400,400,429,429`; `GET /` sigue 200. F3: ráfaga de 6 POST a `/api/empleo` → `400,400,400,400,429,429` y séptimo 429 con `Retry-After: 60`; `GET /` 200 y `POST /api/reserva` 400 (zonas independientes). Limitación: es por IP y en memoria (un reinicio de Nginx vacía los contadores). Honeypot `website` presente en ambos formularios. | F1 (honeypot), F2 y F3 (Nginx) | Hecho F3 (local) |
| 13 | Restringir CORS | Aplica | No se emite ninguna cabecera `Access-Control-Allow-*` en web, API, errores, honeypot ni `OPTIONS` (405). En F2 se detectó que n8n añadía `Access-Control-Allow-Origin: *` en los 200 con `Origin`; Nginx oculta ahora todas las cabeceras CORS de n8n. Verificado con `Origin: https://ejemplo.com` en F2 y repetido en F3: 0 cabeceras en `/api/empleo` (200, 400, 405, 413, 415, 429, 502, honeypot y `OPTIONS`) y 0 en el E2E real. | F2, F3 | Hecho F3 (local) |
| 14 | Cabeceras de seguridad | Aplica | Nginx: CSP (ver #7), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` restrictiva, `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, `Server: nginx` sin versión (`server_tokens off`). Verificadas en HTML, CSS, JS, imágenes y respuestas de error en F2; en F3 comprobadas en `/api/empleo` y en el E2E real (CSP única y resto de cabeceras de Nginx). HSTS no se envía: no hay HTTPS real previsto; si algún día se publica, se añadirá. | F2, F3 (local) | Hecho F3 (local, sin HSTS); HSTS no previsto |
| 15 | Cookies de sesión seguras | No aplica | La web no usa cookies (0 `document.cookie`) y Nginx limpia la cabecera `Cookie` al proxy. Las cookies del panel n8n (fuera del alcance del usuario): `Secure` vía `N8N_SECURE_COOKIE=true` si algún día se publica (no previsto), `HttpOnly` y `SameSite` por defecto de n8n. | — | No aplica hoy en la web; n8n seguro solo si se publica (no previsto) |
| 16 | Protección CSRF | Adaptado | Los webhooks son públicos y no hay sesión autenticada que robar, así que no hay CSRF clásico. Mitigaciones probadas en F2 y F3: mismo origen, CSP, honeypot, límite de peticiones y una cabecera secreta (`X-Api-Key`) que Nginx inyecta y sobrescribe (el navegador no la conoce). F3: `X-Api-Key: falsa` del cliente a `/api/empleo` por Nginx → 200 con cuerpo válido y 400 con cuerpo inválido (Nginx sobrescribe la cabecera); directo a n8n sin clave, con clave falsa o con `API_KEY_RESERVA` → 403; directo con `API_KEY_EMPLEO` y cuerpo inválido → 400; el navegador real no conoce ni envía `X-Api-Key`. | F2, F3 | Hecho F3 (local) |
| 17 | Caducidad de enlaces de recuperación | No aplica | No hay cuentas ni recuperación de contraseña. | — | No aplica hoy |
| 18 | Limitar tipo y tamaño de archivos | Aplica | F1 valida en el navegador extensión (pdf/doc/docx) y 5 MB. F3 (servidor): Nginx `client_max_body_size 6m` y `client_body_buffer_size 6m` solo en `/api/empleo` (cuerpo > 6 MiB → 413 de Nginx sin llegar a n8n); CV de 5,5 MiB → 413 de n8n; 5 MiB exactos (5.242.880 bytes) → 200. n8n comprueba extensión (`.exe`, `.txt`, `.zip`, `.sh`, `.html`, `.pdf.exe`, sin extensión o solo punto → 415 `archivo_extension`), MIME declarado (incorrecto u `octet-stream` → 415 `archivo_mime`), **firma mágica** (`%PDF-`, OLE `D0 CF 11 E0`, ZIP `PK\x03\x04` para DOCX), entradas mínimas del DOCX (`[Content_Types].xml` y `word/document.xml`), extensión cruzada, 0 bytes, ausente o doble y nombre (nombres con ruta `../cv.pdf`, `..\cv.pdf`, `carpeta/cv.pdf` → n8n los reduce a `cv.pdf` → 200 con adjunto `CV-<32 hex>.pdf`; `..`, control, no UTF-8 o >255 → 400 `archivo_nombre`; nombre normal con espacios, paréntesis, tildes o mayúsculas → 200). El CV nunca queda persistente en `web/` ni en `n8n_data`: `storage` vacío, 0 archivos `CV-*`, marca del PDF ausente de `/home/node/.n8n`, `/tmp`, CSV, `web/` y caché de Nginx; la única copia persistente es el adjunto en Mailpit (vaciado al terminar). Sin antivirus ni validación completa (fuera de alcance). | F1 (cliente), F3 (servidor) | Hecho F3 (local) |
| 19 | Verificar precios y pagos en el servidor | No aplica | No hay pagos ni precios. | — | No aplica hoy |
| 20 | Apagar el modo depuración en producción | Aplica | `N8N_LOG_LEVEL=info`, sin `NODE_ENV=development` en producción, Mailpit no se despliega en producción, `server_tokens off`, respuestas de error JSON genéricas sin trazas ni nombres de nodos: F2 probó 400/405/413/415/429/502 en reserva y F3 lo repitió en `/api/empleo` (400, 405, 413, 415, 429, 502 y E2E real 415). En local Mailpit es imprescindible; si algún día se publica, queda fuera (no previsto). | F2, F3 (local) | Parcial F3 (local); producción no prevista (Mailpit solo local) |
| 21 | Actualizar dependencias vulnerables | Aplica | Imágenes Docker fijadas por versión (no `latest`): `nginx:1.30.9-alpine`, `n8nio/n8n:3.7.6`, `axllent/mailpit:v1.35.1`; n8n Community sin nodos de terceros; la web no tiene dependencias y F3 no añade dependencias. **Revisión final (#10)**: Dependabot configurado en `.github/dependabot.yml` (`docker-compose` en `/` y `docker` en `/nginx`, semanal) y escaneo local con Trivy v0.77.0: `safevita-nginx:local` 19 hallazgos (9 HIGH, 7 MEDIUM, 3 LOW; 19 con solución), `axllent/mailpit:v1.35.1` 12 (3 HIGH, 6 MEDIUM, 3 LOW; 12 con solución) y `n8nio/n8n:3.7.6` 50 (13 HIGH, 28 MEDIUM, 9 LOW; 49 con solución; 1 HIGH en `promzard` sin versión corregida), 0 CRITICAL; en Nginx y Mailpit son paquetes del SO base y en n8n además dependencias Node.js empaquetadas en la imagen oficial. No se actualizaron las imágenes en #10 para no cambiar el stack probado; queda como tarea de mantenimiento (detalle en [`docs/informe-revision-final.md`](../docs/informe-revision-final.md), sección 4). **Cierre (PR #40 e issue #41)**: Dependabot propuso `nginx:1.31.0-alpine` en la PR #40; se probó en local y se cerró sin mergear porque Trivy empeoraba de 19 hallazgos y 0 CRITICAL (Alpine 3.24.4) a 281 y 1 CRITICAL (Alpine 3.23.4; `CVE-2026-111497` en `brotli-libs`). Se desactivaron las PRs de versión con `open-pull-requests-limit: 0` en ambos ecosistemas y se conserva `.github/dependabot.yml` con una nota explicativa; cualquier actualización futura de imágenes sigue siendo una tarea de mantenimiento. | F2, F3, #10 (local), #40, #41, mantenimiento | Hecho F3 + revisión local #10 (fijadas, Trivy pasado; Dependabot configurado y PRs de versión desactivadas en #41; actualización de imágenes pendiente de mantenimiento) |
| 22 | Quitar paquetes que no se usan | Aplica | F1: cero librerías (ni Bootstrap, ni jQuery, ni fuentes externas); validador: 0 recursos externos. n8n Community sin nodos de terceros. F3 no añade dependencias. | F1, F3 (revisado) | Hecho F1 |
| 23 | Buscar archivos expuestos | Aplica | Solo se sirve `web/` (29 archivos de frontend en la imagen). `legacy/`, `specs/`, `docs/`, `nginx/`, `n8n-workflows/`, `scripts/` y `.env` quedan fuera de la raíz de Nginx; bloqueo de dotfiles y `*.md`, `autoindex off`. F2: 28 rutas internas → 404 y 0 CSV en la imagen. F3: rutas internas y `/api/empleo/`, `/api/empleo/algo`, `/api/otra`, `/empleo.csv`, `/safevita/empleo.csv` → 404; 0 CSV/PDF/DOC/DOCX en `web/`; `empleo.csv` fuera de `web/`; tras las pruebas, 0 archivos `CV-*` o `*malicioso*` en n8n y Nginx, `/var/cache/nginx` y `/tmp` de Nginx sin temporales, `web/` y `legacy/` sin cambios. | F1, F2, F3 | Hecho F3 (local) |
| 24 | Buscar secretos en el historial de git | Aplica | `.env` y `.env.*` ignorados (salvo `.env.example`). En F2: `git log --all -p` y árbol de trabajo sin los valores actuales de `N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET` ni `API_KEY_RESERVA`; sin patrones evidentes de claves; JSON exportado sin credenciales. La clave antigua de `API_KEY_RESERVA` no estaba versionada y se rotó. F3: los valores actuales de los cuatro secretos (`N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET`, `API_KEY_RESERVA` y `API_KEY_EMPLEO`) no aparecen en el árbol versionado ni en el historial (`git log --all -S`, 8/0); `solicitud-empleo.json` sin `credentials`, `webhookId` ni valores de `.env`; sin CSV versionados; `web/` sin CSV/PDF/DOC/DOCX; la clave antigua de `API_KEY_EMPLEO` se rotó en local y no estaba versionada. **Revisión final (#10)**: `gitleaks 8.30.1` sobre todo el historial (`gitleaks git . --log-opts="--all" --redact`): 4 hallazgos iniciales, todos falsos positivos de `.env.example` (marcadores `cambia-por-...`), justificados en `.gitleaksignore`; segunda pasada → `no leaks found` (0 hallazgos). Los 4 valores actuales de `.env` tampoco aparecen en el árbol versionado ni en el historial (`git log --all -p`, 0 coincidencias en 24 commits). No hay publicación prevista. | F2, F3, #10 (local) | Hecho F3 + revisión local #10 (gitleaks sin hallazgos) |
| 25 | Revocar y cambiar claves comprometidas | Adaptado | Procedimiento probado en local el 29-dic-2026 con `API_KEY_RESERVA`: clave nueva, cambio en `.env` y en la credencial Header Auth de n8n (export/import cifrado, archivo temporal borrado), n8n reiniciado y Nginx recreado; clave antigua directa → 403; reserva por Nginx con la nueva → 200 (`SV-379TXS`, CSV +1, Mailpit +2). Repetido el 30-dic-2026 con `API_KEY_EMPLEO` (F3, 32/0): clave antigua directa → 403, sin clave → 403, nueva directa con cuerpo inválido → 400, nueva por Nginx con `X-Api-Key: falsa` → 200 (`EMP-RNTG29`), CSV 4→5, +2 correos, adjunto exacto, BD `(0,0)`, `storage` vacío, logs sin claves; detalle en el informe F3, sección 5. La contraseña del panel n8n y el SMTP real solo aplican si algún día se publica (no previsto). | F2, F3, mantenimiento | Hecho F3 (probado en local); producción no prevista |
| 26 | Revisión de seguridad a fondo | Aplica | Informes F1, F2 y F3 hechos con resultados reales. Revisión final en local hecha en la issue #10: `gitleaks` sin hallazgos reales (4 falsos positivos de `.env.example` justificados), Dependabot configurado (PRs de versión desactivadas en #41), escaneo local de imágenes con Trivy, decisión documentada sobre el residuo SQLite de n8n (informe F3, sección 4.1) y repaso de los 27 puntos en [`docs/informe-revision-final.md`](../docs/informe-revision-final.md). HTTPS/HSTS, IP/VPN del editor y SMTP real quedan no previstos (sin despliegue). | F1, F2, F3, #10 (local), #41 | Hecho F3 + revisión local #10 (informe final; Dependabot desactivado en #41; producción no prevista) |
| 27 | Probar protecciones e informe | Aplica | `docs/informe-seguridad-fase-1.md`, `docs/informe-seguridad-fase-2.md` y `docs/informe-seguridad-fase-3.md` recogen lo hecho y probado. F2: HTTP 76/0, validación 109/0, éxito/XSS 46/0, fallos 16/0, rotación 17/0, estáticas 24/0 y E2E en navegador real. F3: 685 comprobaciones de servidor en 6 baterías (114/0, 329/0, 165/0, 30/0, 15/0 y 32/0), E2E real de éxito (52 PASS, 0 FAIL y 5 hallazgos del residuo SQLite), E2E real de error forzado 415 (44 PASS, 0 FAIL), comprobación de secretos (8/0) y limpieza final (20/0). Limitación del residuo SQLite (#3), aceptada y documentada en la revisión final (issue #10); producción no prevista. | F1, F2, F3, #10 (local) | Hecho F3 + revisión local #10 (informe final y decisión sobre el SQLite) |

### Resumen de la clasificación

- **Aplican tal cual (17)**: 2, 4, 6, 7, 9, 11, 12, 13, 14, 18, 20, 21, 22, 23, 24, 26, 27.
- **Adaptados a esta arquitectura (4)**: 1, 8, 16, 25.
- **No aplican hoy (6)**: 3, 5, 10, 15, 17, 19. Se revisarán si el proyecto cambia (por ejemplo, si algún día hay login o base de datos).

> Honestidad: en la fase 2 quedaron probados en local los puntos 2, 6 (reserva), 7, 9, 11,
> 12, 13, 14 (sin HSTS), 16, 23, 25 y 27, además del 22 que ya venía de F1. En la fase 3
> (issue #9) se repitieron las pruebas de servidor, se añadieron el E2E real de éxito y de
> error forzado, la revisión de secretos y la limpieza, y quedan probados en local, con
> resultados reales, los puntos 2, 3 (CSV de empleo y retención del CV), 6, 7, 8 (sin SIEM),
> 9, 11, 12, 13, 14 (sin HSTS), 16, 18, 20 (sin producción), 22, 23, 25 y 27. En la revisión
> final en local (issue #10, detalles en
> [`docs/informe-revision-final.md`](../docs/informe-revision-final.md)) se pasó `gitleaks`
> sobre todo el historial (0 hallazgos tras justificar 4 falsos positivos de `.env.example`),
> se configuró Dependabot (después, al cerrar el proyecto, se cerró la PR #40 sin mergear y
> se desactivaron sus PRs de versión en la issue #41), se escanearon localmente las imágenes
> con Trivy (hallazgos en
> paquetes del sistema base y, en n8n, en dependencias Node.js empaquetadas en la imagen
> oficial; casi todos con solución disponible y documentados para mantenimiento) y se aceptó y
> documentó el residuo SQLite como limitación conocida de n8n 3.7.6. Con eso quedan en local
> los puntos 21, 24, 26 y 27 y la parte local de 3 y 11. Siguen **parciales** 1, 8 y 20 (lo que
> falta depende de producción o de un SIEM) y quedan **no previstos** (sin despliegue en
> producción): HTTPS/HSTS real (4 y parte de 14), cookies seguras de n8n (15), Mailpit fuera
> de producción (parte de 20), IP/VPN del editor (parte de 1), SMTP real (parte de 25) y
> secretos de producción. No se presentan como cerrados. El detalle de la fase 2 está en
> [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md), el de la fase 3 en
> [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md) y el de la revisión
> final en [`docs/informe-revision-final.md`](../docs/informe-revision-final.md).

## 4. Reglas permanentes para todas las fases

1. **Nada de secretos en el repositorio.** `.env` se ignora; solo se versiona `.env.example` con valores de ejemplo. Ninguna clave llega al HTML, CSS o JS.
2. **Datos del usuario siempre como texto.** En JS: `textContent` y `setAttribute`; nunca `innerHTML`, `insertAdjacentHTML`, `document.write` ni `eval`. Sin scripts inline ni manejadores `on*` para que la CSP pueda ser `script-src 'self'`.
3. **Listas blancas en servidor.** Especialidades, médicos, puestos y franjas se validan contra la lista real en n8n; lo que no esté, se rechaza.
4. **El navegador solo habla con `/api/`.** n8n no se publica; Nginx inyecta la cabecera secreta y descarta las que envíe el cliente.
5. **Archivos subidos son datos hostiles.** Extensión + MIME + firma mágica + tamaño; nunca dentro de `web/`.
6. **Logs sin datos personales completos.** Enmascarar email, teléfono y mensaje antes de registrar.
7. **Errores al cliente sin detalles internos.** Mensaje en español, claro, sin trazas ni nombres de nodos.
8. **Cada fase actualiza `docs/informe-seguridad-fase-N.md`.** Si algo no se probó, no se marca `[x]`.
9. **Antes de publicar** (solo si algún día se decide publicar): revisar historial git, cabeceras, archivos expuestos, CORS, rate limit, HTTPS y actualizar el informe final. La revisión final en local (issue #10) no requiere publicación y no presenta como hechos los puntos de producción.
10. **No usar datos reales.** La web mantiene el aviso de mutua ficticia y los formularios recuerdan que no se escriban datos personales reales.

## 5. Verificación

### Fase 1 (ya ejecutada; detalle y resultados en el informe)

- Búsqueda estática en `web/`: `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function`, `localStorage`, `sessionStorage`, `document.cookie`, scripts inline, manejadores inline, `style` inline, `url()`/`@import` en CSS.
- Búsqueda de secretos en el proyecto (sin contar `legacy/` ni imágenes).
- Comprobación de que todas las referencias locales existen, de que todos los assets en disco se usan y de que los enlaces `target="_blank"` llevan `rel="noopener noreferrer"`.
- Pruebas funcionales en navegador: validación de ambos formularios, envío con backend ausente (alerta de error accesible), preselección por URL, honeypot presente.
- Lighthouse (accesibilidad, buenas prácticas, SEO) en las tres páginas.
- Servidor local limitado a `web/`: comprobar que `/legacy/...`, `/specs/...`, `/.gitignore` no se sirven.

### Fase 2 (ya ejecutada; detalle y resultados en `docs/informe-seguridad-fase-2.md`)

Se ejecutaron todas las pruebas de la tabla siguiente aplicables a la fase 2: cabeceras,
CORS, rate limit, solo POST, honeypot, validación en servidor, rutas internas, secretos en
git, XSS, fallos controlados, éxito con Mailpit, extremo a extremo en navegador real y
rotación de `API_KEY_RESERVA`. La fila de archivos (`.exe`, PDF falso, 6 MB, `../`) es de la
fase 3 y quedó cubierta en la fase 3 (issue #9; 329 comprobaciones de validación y CV). El
resumen de resultados está en la sección 2 del informe F2.

### Fase 3 (ya ejecutada; detalle y resultados en `docs/informe-seguridad-fase-3.md`)

Se ejecutaron todas las pruebas de la tabla siguiente aplicables a la fase 3 (cabeceras,
CORS, rate limit, solo POST, honeypot, validación en servidor, archivos, rutas internas,
secretos en git, XSS, fallos controlados, éxito con Mailpit, extremo a extremo en navegador
real y rotación de `API_KEY_EMPLEO`): seis baterías de servidor con **685 comprobaciones y 0
fallos**, E2E real de éxito (52 PASS / 0 FAIL / 5 hallazgos del residuo SQLite) y de error
forzado 415 (44 PASS / 0 FAIL), revisión de secretos (8/0) y limpieza final (20/0). El
residuo SQLite de n8n (informe F3, sección 4.1) se aceptó y documentó en la revisión final
en local (issue #10), que añadió `gitleaks`, Dependabot, el escaneo local con Trivy y el
informe final; al cerrar el proyecto se cerró la PR #40 sin mergear y se desactivaron las
PRs de versión de Dependabot (issue #41). La falta de antivirus y lo que depende de
producción real (HTTPS/HSTS, IP/VPN, SMTP real) quedan fuera de alcance, con producción no
prevista. El resumen de resultados está en la sección 2 del informe F3.

### Revisión final de seguridad en local (issue #10; ya ejecutada)

Sin despliegue en producción: se pasó `gitleaks 8.30.1` sobre todo el historial (`--all`), se
configuró Dependabot para Docker/Compose, se escanearon localmente las imágenes con Trivy
v0.77.0, se decidió aceptar y documentar el residuo SQLite y se repasaron los 27 requisitos.
El detalle, los resultados reales y los riesgos que quedan están en
[`docs/informe-revision-final.md`](../docs/informe-revision-final.md).

Al llegar la configuración a `main`, Dependabot abrió la PR #40 (`nginx:1.30.9-alpine` →
`1.31.0-alpine`). Se probó en local y se cerró sin mergear porque Trivy empeoraba de 19
hallazgos y 0 CRITICAL a 281 y 1 CRITICAL (Alpine 3.23.4). Al cerrar el proyecto formativo se
desactivaron sus PRs de versión con `open-pull-requests-limit: 0` (issue #41), manteniendo
`.github/dependabot.yml` con una nota explicativa.

### Tabla de pruebas de servidor (fases 2 y 3)

| Prueba | Cómo | Resultado esperado |
|---|---|---|
| Cabeceras de seguridad | `curl -I http://127.0.0.1:8080/` | CSP, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy y COOP; HSTS no previsto (sin HTTPS real) |
| CORS cerrado | `curl -i -H "Origin: https://ejemplo.com" .../api/reserva` | Sin `Access-Control-Allow-Origin`; `OPTIONS` → 405 |
| Rate limit | Ráfaga de peticiones con `curl`/`for` | 429 tras el límite |
| Solo POST en `/api/` | `curl` GET, PUT, DELETE a `/api/reserva` | 405 |
| Honeypot | Enviar `website` con valor | No se procesa (respuesta genérica), se registra el intento |
| Validación servidor | Enviar JSON inválido, tipos raros, valores fuera de lista | 400 con `{ ok: false, mensaje }`, sin efectos |
| Archivos | `.exe`, `.pdf` falso (sin firma), 6 MB, nombre con `../` | Rechazo en Nginx o n8n; nada guardado en `web/` |
| Rutas internas | `curl` a `/webhook/`, `/rest/`, `/n8n/`, `/.env`, `/.git/config`, `/legacy/` | 404/403 |
| Secretos en git | `grep` + `git log -p` + `gitleaks git . --log-opts="--all"` | Sin secretos (0 hallazgos tras justificar falsos positivos en `.gitleaksignore`) |
| XSS | Enviar `<script>` en nombre/mensaje y ver HTML y correo | El texto se muestra literal (escapado); no se ejecuta |

## 6. Procedimiento de rotación de claves (punto 25)

1. Identificar qué secreto se ha expuesto y durante cuánto tiempo (revisar logs).
2. Generar un valor nuevo (por ejemplo `python -c "import secrets; print(secrets.token_urlsafe(32))"`).
3. Cambiarlo en `.env` (y en el gestor de secretos del proveedor), actualizar Nginx y n8n, y reiniciar los servicios.
4. Invalidar el valor antiguo en el servicio de origen (SMTP, webhook, proveedor).
5. Comprobar que el servicio funciona con el valor nuevo y que el antiguo ya no vale.
6. Anotar fecha, causa y cambios en el informe de seguridad. Si se llegó a commitear, limpiar el historial (`git filter-repo`) y forzar actualización del remoto.

> Procedimiento probado en local el 29-dic-2026 con `API_KEY_RESERVA`; el detalle está en
> [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md), sección 5.
> Repetido el 30-dic-2026 con `API_KEY_EMPLEO` en la fase 3 (issue #9, 32 comprobaciones y 0
> fallos); el detalle está en
> [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md), sección 5. Si
> algún día se decide publicar, quedaría pendiente repetirlo con la contraseña del editor de
> n8n y el SMTP real (hoy no previsto).

## 7. Fuera de alcance

- Cumplimiento legal real (RGPD, ENS, ISO 27001). La política de privacidad es una versión demo honesta, no un documento legal.
- Alta disponibilidad, antivirus de subidas, SIEM o alertas 24/7.
- Protección contra ataques de red (DDoS) más allá del rate limit de Nginx; si algún día se publica, se confiaría en el proveedor.
- Despliegue en producción real (proveedor, dominio, HTTPS/HSTS real, certificado, SMTP real, IP/VPN del editor, secretos de producción): no previsto; la revisión final de seguridad se hace en local (issue #10).
