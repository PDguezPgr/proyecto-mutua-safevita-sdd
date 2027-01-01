# Informe de seguridad — Fase 3 (solicitud de empleo con CV)

- **Fecha**: 30 de diciembre de 2026 (pruebas ejecutadas el 30 de diciembre de 2026)
- **Alcance**: `docker-compose.yml` y Nginx (`nginx/`) en lo relativo a `POST /api/empleo` y
  `API_KEY_EMPLEO`; n8n 3.7.6 (workflow de empleo, credenciales, base interna y retención del
  CV); Mailpit; los CSV `reservas.csv` y `empleo.csv` del volumen `n8n_data`; el frontend real
  de `web/` servido a través de Nginx para la prueba de extremo a extremo; la importación
  limpia del workflow y la rotación de `API_KEY_EMPLEO`. **No** incluye producción real
  (HTTPS, HSTS, proveedor, SMTP real, issue #10), ni antivirus o validación completa de
  PDF/DOC/DOCX, ni cambios en `web/` o `legacy/`.
- **Specs relacionadas**: [`00-seguridad.md`](../specs/00-seguridad.md) y
  [`03-solicitud-empleo.md`](../specs/03-solicitud-empleo.md) (y, como antecedente,
  [`02-reserva-cita.md`](../specs/02-reserva-cita.md)).
- **Issue**: #9 (rama `test/9-pruebas-fase-3`).
- **Entorno de prueba**: Windows, Docker Desktop (Docker Compose v2), Python 3.12 y un
  navegador Chromium 152 real automatizado (Electron 44.9.1 / Chrome 152.0.7977.167) para la
  prueba de extremo a extremo. Todo con datos ficticios. Los servicios se publican solo en
  `127.0.0.1` (`8080` Nginx, `5678` editor de n8n, `8025` Mailpit). Los scripts de prueba son
  temporales, viven fuera del repositorio (`%TEMP%`) y no se versionan; el repositorio conserva
  `scripts/validar.py` y `scripts/prueba_reserva.sh`.

> **Nota de la revisión final (issue #10, 31-dic-2026)**: informe histórico, se conserva tal
> cual. La issue #10 se reenfocó como revisión final de seguridad en local, sin despliegue en
> producción; el resultado está en [`informe-revision-final.md`](informe-revision-final.md),
> que incluye la decisión sobre el residuo SQLite de la sección 4.1 (aceptado y documentado
> como limitación conocida de n8n 3.7.6, con recomendación de mantenimiento).

> Resumen honesto: la fase 3 funciona de principio a fin en local. Se repitieron las seis
> baterías de servidor de la fase 3 (**685 comprobaciones, 0 fallos**) y se hicieron dos
> pruebas reales en navegador (éxito y error forzado 415) más la limpieza final. No aparecieron
> fallos nuevos del contrato. Sí apareció un **hallazgo real que queda documentado y abierto**:
> tras un envío válido, aunque no queden filas vivas y el binario del CV no aparezca, los
> **campos de texto del formulario** (nombre, email, teléfono, perfil, mensaje y nombre original
> del CV) pueden quedar en páginas libres y en el WAL del `database.sqlite` interno de n8n
> hasta que se reutilicen o se compacte; un `VACUUM` en una copia los elimina. No es una copia
> del CV ni incumple el criterio 6.3, pero es un riesgo a resolver antes de producción
> (issue #10). También se documenta una candidatura válida ajena a los scripts que apareció
> durante las pruebas (`EMP-DNTJPT`) y que se limpió con el resto de datos de prueba. Lo que
> sigue pendiente de producción no se presenta como cerrado.

## 1. Estado de los 27 requisitos al terminar la fase 3

La tabla completa, con el cómo y el porqué de cada punto, está en
[`specs/00-seguridad.md`](../specs/00-seguridad.md). Resumen de lo probado al terminar la
fase 3 (en local; lo de producción sigue pendiente de la issue #10):

| # | Requisito | Estado real al terminar la fase 3 |
|---|---|---|
| 1 | Autenticación sólida | **Parcial F2 (rutas repetidas en F3); pendiente de producción**: editor de n8n solo en `127.0.0.1:5678`; Nginx no publica `/rest/`, `/n8n/` ni `/webhook/` (404; repetido en F3 con `/rest/login`, `/n8n/`, `/webhook/empleo` y `/webhook/reserva`); la API REST directa sin sesión responde 401; webhook directo sin clave → 403. Pendiente en producción: `N8N_SECURE_COOKIE=true`, IP permitida/VPN y contraseña larga. |
| 2 | Claves API fuera del navegador | **Hecho F3 (local)**: `web/` sin cambios (29 archivos) ni claves, tokens, cabeceras `X-Api-Key` o URLs de n8n; en el E2E real el navegador no envió `X-Api-Key` y la respuesta no la incluía; `API_KEY_EMPLEO` solo en `.env` (ignorado) y en la credencial cifrada de n8n; `.env.example` sin valores reales; `.env` no versionado. |
| 3 | Proteger la base de datos | **No aplica hoy (CSV de F2 y F3 probados); limitación abierta**: sin base de datos tradicional; `reservas.csv` y `empleo.csv` viven en `n8n_data`, fuera de `web/` y de la imagen Nginx, sin URL pública y enmascarados; ejecuciones `(0,0)`; sin copia del CV en disco. **Hallazgo F3**: los campos de texto del formulario pueden quedar en páginas libres/WAL del `database.sqlite` interno de n8n aunque no haya filas vivas (sección 4; la marca/binario del CV no aparece y un `VACUUM` en copia lo elimina). Riesgo abierto para producción (#10). |
| 4 | Forzar HTTPS | **Pendiente de producción (issue #10)**: 301 + HSTS + certificado. En local se usa HTTP a propósito y no se envía HSTS (comprobado en F2; F3 mantiene HTTP local sin HSTS). |
| 5 | Hashear contraseñas | **No aplica hoy**: sin contraseñas de usuarios; la del editor de n8n la gestiona n8n. |
| 6 | Validar en el servidor | **Hecho F3 (local)**: F2 reserva (109 directas + 46 de éxito/XSS) y F3 empleo: 114 de HTTP, 329 de validación, 165 de éxito/fallos y E2E real (éxito y 415 forzado). Nginx valida método, `Content-Type` multipart con boundary y tamaño; n8n valida todos los campos, listas blancas (14 puestos, franjas), `privacidad=acepto`, `perfil_url`, `mensaje`, honeypot y CV (presencia, unicidad, 0 bytes, nombre, extensión, MIME, firma, DOCX, 5 MiB). Rechazos 400/413/415 JSON del contrato sin efectos. |
| 7 | XSS | **Hecho F3 (local)**: CSP estricta única en las respuestas de `/api/empleo` (E2E: 1 CSP); `<script>` en `mensaje` → 200 con HTML del aviso y del acuse escapado (`& < > " '`) y CSV con `[omitido: N caracteres]`; `<script>` en `nombre` → 400; URL del perfil como texto, sin `<a href>`; frontend real sin scripts ejecutados (consola vacía en el éxito; solo el 415 esperado en el error forzado). |
| 8 | Registrar y vigilar | **Parcial F3 (local; sin SIEM)**: logs de n8n `[empleo]` solo con `peticion`, campos fallidos y código; honeypot y rechazo 415 dejan `WARN`; access log de Nginx (`safevita`) sin query string, User-Agent, cuerpos ni nombre de archivo; CSV enmascarado; `n8nEventLog.log` sin PII ni marca del CV; ejecuciones `(0,0)`. Sin SIEM ni alertas automáticas: vigilancia manual (400/413/415/429/honeypot). Limitación del residuo SQLite en #3. |
| 9 | Blindar administración | **Hecho F3 (local)**: Nginx solo expone `web/` y las locations `= /api/reserva` y `= /api/empleo`; en F3 `/api/empleo/`, `/api/empleo/algo` y `/api/otra` → 404 JSON; `/webhook/empleo`, `/webhook/reserva`, `/rest/login`, `/n8n/`, `/metrics`, `/healthz`, `/.env`, `/specs/03-solicitud-empleo.md`, `/n8n-workflows/solicitud-empleo.json`, `/empleo.csv` y `/safevita/empleo.csv` → 404 HTML genérico sin detalles internos. En producción, editor tras IP/VPN. |
| 10 | Consultas parametrizadas | **No aplica hoy**: sin SQL ni ORM propios (el SQLite interno es de n8n). |
| 11 | Variables de entorno | **Hecho F3 (local; revisión final en Prod)**: `.env` ignorado y no versionado; `.env.example` documenta `API_KEY_EMPLEO` con marcador y sin valores reales; `API_KEY_EMPLEO` distinta de `API_KEY_RESERVA` y de 43 caracteres; solo Nginx recibe `API_KEY_EMPLEO` (n8n no la tiene como variable de entorno); `NGINX_ENVSUBST_FILTER` cubre `API_KEY_RESERVA\|API_KEY_EMPLEO`; se mantienen las variables de n8n de F2 (`N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, `EXECUTIONS_DATA_PRUNE=false`, etc.). |
| 12 | Límite de peticiones | **Hecho F3 (local)**: zona propia `api_empleo` (5 r/m, burst 3, `nodelay`, `limit_conn` 10) sobre `/api/empleo`: ráfaga de 6 POST → `400,400,400,400,429,429` con `Retry-After: 60`; séptimo → 429; `GET /` sigue 200 y `POST /api/reserva` con `{}` sigue 400 (zona independiente). El límite es por IP y en memoria (un reinicio de Nginx lo vacía). |
| 13 | Restringir CORS | **Hecho F3 (local)**: 0 cabeceras `Access-Control-Allow-*` en `/api/empleo` (200, 400, 405, 413, 415, 429, 502, honeypot y `OPTIONS`) con `Origin: https://ejemplo.com`, y 0 en el E2E real; Nginx oculta las CORS de n8n. |
| 14 | Cabeceras de seguridad | **Hecho F3 (local, sin HSTS); HSTS pendiente de producción**: comprobadas en `/api/empleo` y en el E2E real: CSP única, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, COOP/CORP `same-origin`, `Server: nginx` sin versión; sin HSTS en local. |
| 15 | Cookies de sesión | **No aplica hoy en la web** (0 cookies; Nginx limpia `Cookie` al proxy); en producción, `N8N_SECURE_COOKIE=true` para el editor. |
| 16 | CSRF / secreto Nginx–n8n | **Hecho F3 (local)**: `X-Api-Key: falsa` del cliente a `/api/empleo` por Nginx: cuerpo válido → 200 y cuerpo inválido → 400; directo a n8n sin clave, con clave falsa o con `API_KEY_RESERVA` → 403; directo con `API_KEY_EMPLEO` y cuerpo inválido → 400; el navegador real no conoce ni envía `X-Api-Key`. Mitigaciones adaptadas: mismo origen, CSP, honeypot, límite y tamaño acotado. |
| 17 | Caducidad de recuperación | **No aplica hoy**: sin cuentas ni recuperación de contraseña. |
| 18 | Límite de archivos | **Hecho F3 (local)**: Nginx `client_max_body_size 6m` y `client_body_buffer_size 6m` solo en `/api/empleo` (>6 MiB → 413 de Nginx sin llegar a n8n); CV de 5,5 MiB → 413 de n8n; 5 MiB exactos (5.242.880 bytes) → 200; `.exe`, `.txt`, `.zip`, `.sh`, `.html`, `.pdf.exe`, sin extensión o solo punto → 415 `archivo_extension`; MIME incorrecto u `octet-stream` → 415 `archivo_mime`; PDF/DOC/DOCX falsos, firmas truncadas, DOCX sin `[Content_Types].xml`/`word/document.xml` y extensiones cruzadas → 415 `archivo_firma`/`archivo_docx`; 0 bytes → 400; ausente o doble → 400; nombres con `..`, control, no UTF-8 o >255 → 400 `archivo_nombre`; nombres con ruta (`../cv.pdf`, `..\cv.pdf`, `carpeta/cv.pdf`, `..\..\cv.pdf`) → n8n los reduce a `cv.pdf`, 200, aviso con `cv.pdf` y adjunto `CV-<32 hex>.pdf`; nombre normal con espacios, paréntesis, tildes o mayúsculas → 200. El CV nunca se guarda en `web/` ni de forma persistente en `n8n_data`: `storage` vacío, marca del PDF ausente de `/home/node/.n8n`, `/tmp`, CSV, `web/` y caché de Nginx, 0 archivos `CV-*`; la única copia persistente es el adjunto en Mailpit (vaciado al terminar). Sin antivirus ni validación completa (fuera de alcance). |
| 19 | Precios y pagos | **No aplica hoy**: sin pagos. |
| 20 | Depuración apagada | **Parcial F3 (local); pendiente de producción**: `N8N_LOG_LEVEL=info`, sin `NODE_ENV=development`, `server_tokens off`, errores JSON genéricos sin trazas ni nombres de nodos (400/405/413/415/429/502 y E2E 415); Mailpit solo en local (en producción queda fuera). |
| 21 | Dependencias vulnerables | **Parcial F3**: imágenes fijadas por versión (`nginx:1.30.9-alpine`, `n8nio/n8n:3.7.6`, `axllent/mailpit:v1.35.1`) y n8n sin nodos de terceros; **Dependabot no está configurado** y no se ha ejecutado `docker scout` ni `trivy`. |
| 22 | Quitar paquetes que no se usan | **Hecho F1**: web sin librerías, CDN ni fuentes externas; n8n sin nodos de terceros; F3 no añade dependencias. |
| 23 | Buscar archivos expuestos | **Hecho F3 (local)**: solo se sirve `web/`; rutas internas → 404 (listado en #9); 0 CSV/PDF/DOC/DOCX en `web/`; `empleo.csv` fuera de `web/`; tras las pruebas: 0 archivos `CV-*` o `*malicioso*` en n8n y Nginx, `/var/cache/nginx` y `/tmp` de Nginx sin temporales, `web/` y `legacy/` sin cambios. |
| 24 | Secretos en el historial git | **Parcial F3 (revisión local; falta herramienta y revisión final)**: `.env` ignorado y no versionado; `.env.example` sin valores reales; los valores actuales de los cuatro secretos (`N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET`, `API_KEY_RESERVA`, `API_KEY_EMPLEO`) no aparecen en el árbol versionado ni en el historial de git (`git log --all -S`); `solicitud-empleo.json` sin credenciales, `webhookId` ni valores de `.env`; sin CSV versionados; la clave antigua de `API_KEY_EMPLEO` se rotó en local y no estaba versionada. **Pendiente**: `gitleaks` no está instalado y no se ha pasado; revisión final antes de publicar. |
| 25 | Revocar y cambiar claves | **Hecho F3 (probado en local)**: rotación de `API_KEY_EMPLEO` repetida el 30-dic-2026 (sección 5): clave antigua directa → 403, sin clave → 403, nueva directa con cuerpo inválido → 400, nueva por Nginx con `X-Api-Key: falsa` → 200 (`EMP-RNTG29`), CSV 4→5, +2 correos, adjunto exacto, BD `(0,0)`, `storage` vacío, logs sin claves. Queda pendiente para producción la contraseña del editor n8n y el SMTP real. |
| 26 | Revisión a fondo | **Parcial F3**: informes F1, F2 y F3 hechos con resultados reales; falta la revisión final antes de publicar (HTTPS/HSTS, IP/VPN del editor, SMTP real, Dependabot/escaneo, historial con herramienta y decisión sobre el residuo SQLite de n8n). |
| 27 | Probar protecciones e informe | **Hecho F3 (local); producción y limitación abierta pendientes**: informes F1, F2 y F3 con resultados reales. En F3: 685 comprobaciones de servidor en 6 baterías (0 fallos), E2E real de éxito (52 PASS, 0 fallos y 5 hallazgos del residuo SQLite), E2E real de error forzado (44 PASS, 0 fallos), comprobación de secretos (8/0) y limpieza final (20/0). Limitación abierta del residuo SQLite (#3) y producción (#10). |

## 2. Pruebas ejecutadas y resultados

Todas las baterías se ejecutaron con scripts temporales de Python en `%TEMP%` (fuera del
repositorio) contra los servicios reales; los datos fueron ficticios. Los recuentos son los
resultados reales de la última ejecución de cada batería. Las suites de servidor de la #8 se
reutilizaron sin cambios para repetirlas en la #9.

| Batería | Fecha | Resultado | Duración | Qué cubre |
|---|---|---|---|---|
| `pruebas_http_empleo.py` (6.1) | 30-dic-2026 | **114 / 0 fallos** | 30,9 s | `docker compose config`, `.env.example` sin valores reales, `.env` ignorado y no versionado, `API_KEY_EMPLEO` distinta de la de reserva y de 43 caracteres, n8n no la recibe como variable de entorno, `NGINX_ENVSUBST_FILTER` y plantilla generada sin placeholders, `nginx -t`, tres servicios sanos; `GET`/`PUT`/`DELETE`/`PATCH`/`OPTIONS` a `/api/empleo` → 405 JSON con `Allow: POST` y sin CORS; `POST` con `application/json`, `text/plain`, formulario, multipart sin boundary, boundary vacío o `multipart/mixed` → 415 JSON; cuerpo de 6.291.514 B (>6 MiB) → 413 JSON de Nginx (sin llegar a n8n) y el límite de 16k de `/api/reserva` sigue igual; ráfaga de 6 POST → `400,400,400,400,429,429` y séptimo 429 con `Retry-After: 60`, `GET /` 200 y `POST /api/reserva` 400; `X-Api-Key: falsa` por Nginx → 200 con código y 400 con cuerpo inválido; directo a n8n sin clave, con clave falsa o con `API_KEY_RESERVA` → 403, con `API_KEY_EMPLEO` y cuerpo inválido → 400; honeypot relleno → 200 genérico sin código, sin fila, sin correos, `WARN` en n8n sin datos y sin validar el resto; `website` ausente → flujo normal; rutas internas y `/api/empleo/`, `/api/empleo/algo`, `/api/otra`, `/empleo.csv`, `/safevita/empleo.csv` → 404. |
| `pruebas_validacion_empleo.py` (6.2) | 30-dic-2026 | **329 / 0 fallos** | 397,6 s | Campos inválidos de `nombre`, `apellidos`, `poblacion`, `telefono`, `email`, `hora`, `puestos`, `franjas`, `privacidad`, `perfil_url` (incluidos `javascript:`, `data:`, `file:`, `ftp:`, credenciales embebidas, barra invertida) y `mensaje` (control, NUL, DEL, C1, 501 caracteres, repetidos) → 400 con los campos fallidos; XSS en `mensaje` → 200 con HTML escapado; `<script>` en `nombre` → 400; CV ausente, doble, `website` como archivo y 0 bytes → 400; extensión no permitida (`.exe` con contenido PDF, `.txt`, `.zip` con DOCX, `.sh`, `.html`, `.pdf.exe`, sin extensión, solo punto, `.pdf`) → 415 `archivo_extension`; MIME incorrecto/`octet-stream` → 415 `archivo_mime`; PDF falso (texto, HTML, `.exe` renombrado, `%PDF` truncado), DOC falso, DOCX falso (PK con basura, ZIP sin entradas, con una sola entrada, con `word/document.xml.bak`) y extensiones cruzadas → 415 `archivo_firma`/`archivo_docx`; fallos acumulados (MIME + firma, MIME + DOCX); `cv..pdf` → 400 `archivo_nombre` (antes que 415); nombres con `..`, control, no UTF-8 o >255 → 400 `archivo_nombre`; 5,5 MiB → 413 de n8n; cuerpo >6 MiB → 413 de Nginx; nombres con ruta `../cv.pdf`, `..\cv.pdf`, `carpeta/cv.pdf` y `..\..\cv.pdf` → 200 con `cv.pdf` y adjunto `CV-<32 hex>.pdf`; valores válidos y normalización (14 puestos en orden canónico, franjas desordenadas o vacías, `hora` vacía/omitida, `perfil_url` vacío/omitido/`http://`, `mensaje` omitido o con `<script>`, privacidad `acepto`); PDF, DOC y DOCX ficticios válidos → 200 con adjunto y MIME exactos; 5 MiB exactos → 200; nombre normal `CV Ana (ficticio).Á.PDF` → 200 con adjunto en minúsculas; PDF con marca única → 200 y la marca ausente de `/home/node/.n8n`, `/tmp`, `empleo.csv`, `web/` y `n8nEventLog.log`, `storage` con 0 archivos y sin archivos nuevos salvo la BD, `empleo.csv` y el log de eventos. En todos los rechazos: 0 filas nuevas, 0 correos nuevos y logs sin valores ni `<script>`. |
| `pruebas_exito_empleo.py` (6.3) | 30-dic-2026 | **165 / 0 fallos** | 358,0 s | Solicitud válida estándar por Nginx → 200 JSON con código `EMP-XXXXXX`, `Content-Type: application/json; charset=utf-8`, CSP única y sin CORS; `empleo.csv` creado con cabecera y 11 columnas, código, `recibido_en` ISO 8601 en `Europe/Madrid`, puestos y franjas canónicos, email/teléfono enmascarados, mensaje y URL como `[omitido: N caracteres]`, extensión y bytes reales, sin PII ni nombre original ni contenido del CV; 2 correos exactos (aviso a RRHH primero con 1 adjunto `CV-<32 hex>.pdf` de bytes y MIME exactos y datos completos; acuse después sin adjunto, sin apellidos, teléfono, población, enlace, mensaje ni CV); XSS y apóstrofos en mensaje/URL/nombre/apellidos/población → 200, HTML de ambos correos escapado (`&amp;`, `&quot;`, `&lt;`, `&gt;`, `&#39;`) sin doble escapado, sin `<a href>` ni etiquetas crudas, texto plano literal, CSV sin rastro, asuntos solo con código y áreas; persistencia del CSV tras `docker compose down` y `up -d` y solicitud posterior; Mailpit parado → 502 JSON genérico sin fila nueva ni correos y sin copia del CV; CSV en solo lectura (444) → 502 JSON genérico, CSV sin cambios y 2 correos ya enviados; n8n parado → 502 JSON genérico, `GET /` 200 y recuperación tras reiniciar (webhook se registra de nuevo); regresión de `/api/reserva` (reserva válida → 200, `reservas.csv` 28→29 filas, 2 correos); BD `(0,0)`, `storage` vacío, sin `CV-*` ni nombre original en n8n, `/var/cache/nginx` sin temporales. |
| `probar_import_limpio.py` | 30-dic-2026 | **30 / 0 fallos** | 185,9 s | `solicitud-empleo.json` sin BOM, con LF, claves de primer nivel esperadas, `active: false`, `settings.executionOrder: v1`, 15 nodos y conexiones, sin `credentials` ni `webhookId`, sin valores de `.env`, `jsCode` de los tres nodos Code idéntico a los scripts desplegados; importación en un volumen limpio de `n8nio/n8n:3.7.6` (`Successfully imported 1 workflow`), relectura con los mismos 15 nodos, `jsCode`, conexiones, `executionOrder`, inactivo y sin credenciales; contenedores y volumen temporales eliminados. |
| `probar_readme_import.py` | 30-dic-2026 | **15 / 0 fallos** | 224,0 s | El one-liner del README añade un `webhookId` UUID válido a la copia temporal del nodo `Webhook empleo` sin cambiar el resto y sin tocar el JSON versionado (sigue sin `webhookId`); la copia importa en un volumen limpio, conserva el `webhookId` y sigue inactiva; `publish:workflow` sin credenciales falla con la validación esperada de los 3 nodos que las necesitan (`Webhook empleo` → `httpHeaderAuth`; `Enviar aviso RRHH` y `Enviar acuse` → `smtp`). |
| `pruebas_rotacion_empleo.py` | 30-dic-2026 | **32 / 0 fallos** | 107,8 s | Rotación completa de `API_KEY_EMPLEO` sin imprimir valores (sección 5). |
| E2E real de éxito | 30-dic-2026 | **52 PASS / 0 FAIL / 5 HALLAZGO** | — | Sección 3.1 (los 5 hallazgos son el residuo SQLite, sección 4.1). |
| E2E real de error forzado (415) | 30-dic-2026 | **44 PASS / 0 FAIL** | — | Sección 3.2. |
| Comprobación de secretos | 30-dic-2026 | **8 / 0 fallos** | — | Valores actuales de los 4 secretos de `.env` ausentes del árbol versionado y del historial de git (`git log --all -S`, sin `legacy/`); `.env` no versionado e ignorado; `solicitud-empleo.json` sin nodos con `credentials`/`webhookId` ni valores de `.env`; sin CSV versionados; `web/` sin CSV ni PDF/DOC/DOCX. |
| Limpieza final | 30-dic-2026 | **20 / 0 fallos** | — | Mailpit vaciado (0 mensajes), `empleo.csv` eliminado, `reservas.csv` restaurado byte a byte (3.987 bytes, 28 líneas, `node:node 644`) desde la copia previa a las pruebas, `/tmp` de n8n vacío, `storage` sin archivos, BD `(0,0)`, sin `CV-*`/`*malicioso*`/temporales, solo `reservas.csv` en `safevita/`, copias locales temporales de la BD borradas, tres servicios `running` + `healthy`, `GET /` 200 con CSP, `GET /api/empleo` 405, webhooks directos sin clave 403. |
| Validador del repo | 30-dic-2026 | **8 OK, 0 avisos, 0 fallos** | — | `python -X utf8 scripts/validar.py`; `git diff --check` sin errores. |

**Total de las seis baterías de servidor: 114 + 329 + 165 + 30 + 15 + 32 = 685 comprobaciones,
0 fallos.** Aparte quedan el E2E real (96 PASS entre los dos escenarios), la comprobación de
secretos (8) y la limpieza final (20), todas sin fallos.

Aclaraciones de resultados que conviene no malinterpretar:

- **Primer intento de la batería 6.3 interrumpido por infraestructura**: en el primer intento,
  un `grep` dentro del contenedor n8n agotó el tiempo límite de 120 s y, a continuación, el
  daemon de Docker dejó de responder. Se relanzó Docker Desktop y los tres servicios
  volvieron a `running` + `healthy`; la batería se repitió completa desde el principio y pasó
  con 165 comprobaciones y 0 fallos. La interrupción no fue un fallo del contrato ni del
  workflow.
- **Candidatura ajena `EMP-DNTJPT`**: durante las pruebas apareció en Mailpit y en
  `empleo.csv` una candidatura válida que no generó ninguno de los scripts
  (`EMP-DNTJPT`, `2026-12-30T22:13:32+01:00`, puesto `recepcion`, franjas `manana;tarde`,
  hora `08:30`, email enmascarado `A***@trial.es`, teléfono `******678`, mensaje
  `[omitido: 29 caracteres]`, perfil vacío, `doc` de 9216 bytes). Se registró como ajena
  (probable envío manual del autor u otra sesión), no se contó en los resultados y se
  incluyó en la limpieza final. En el E2E de error forzado, Mailpit tenía 4 mensajes y
  `empleo.csv` 2 filas por esta causa; el 415 no añadió nada.
- **`../cv.pdf` se acepta**: n8n 3.7.6 sanea el nombre antes del workflow y lo reduce a
  `cv.pdf`; el contrato de la spec 03 (criterio 6.2) admite ese comportamiento y el adjunto
  siempre se llama `CV-<32 hex>.pdf`. El validador mantiene la defensa en profundidad (`..`,
  control, U+FFFD, >255 → 400 `archivo_nombre`). Ya se documentó en la issue #8.
- **`X-Api-Key: falsa` por Nginx no da 403**: Nginx sobrescribe la cabecera del cliente; el
  403 solo se obtiene en acceso directo a n8n. Es el comportamiento esperado.
- **5 MiB exactos → 200; 5,5 MiB → 413 de n8n; >6 MiB → 413 de Nginx**: los dos 413 tienen
  el mismo cuerpo JSON del contrato, pero solo el de Nginx corta antes de n8n (se comprobó
  que no dejó `WARN` en n8n).
- **Honeypot sin CV**: el honeypot deja `WARN` en n8n, sin fila, sin correos y sin validar
  campos ni CV; no se procesa el archivo.
- **Límite por cupo**: en las suites, la zona `api_empleo` (5 r/m, burst 3) solo deja pasar
  4 POST seguidos por Nginx; las pruebas reinician Nginx para vaciar la zona en memoria
  (en la 6.2, 41 reinicios; 165 peticiones por Nginx).
- **`n8nEventLog.log`**: contiene eventos internos de n8n (ids de workflow, nodos, marcas de
  tiempo) y crece con el uso; en el E2E de éxito medía 82.381 bytes, sin PII del formulario,
  sin marca del CV ni valores de `.env`. No se rota en local.
- **El directorio vacío `/tmp/n8nDataTableUploads`** lo crea n8n en `/tmp`; no contenía
  archivos y se borró en la limpieza final.

## 3. Prueba de extremo a extremo en el navegador real

Se usó un navegador **Chromium 152 real** (Electron 44.9.1 / Chrome 152.0.7977.167)
automatizado con las herramientas de navegador del entorno sobre
`http://127.0.0.1:8080/solicitudTrabajo.html` (el frontend real servido por Nginx), con datos
ficticios. No se modificó ningún archivo de `web/`: los cambios de cliente necesarios para
forzar el error se hicieron solo en el DOM de la pestaña de prueba.

### 3.1. Éxito

Datos ficticios usados: Ana María Fernández Martínez, San Lorenzo del Pinatar, 654 321 098,
`ana.fernandez@ejemplo.com`, puestos Enfermero/a y Técnico/a en Informática y Sistemas
(`enfermeria` + `informatica`), perfil `https://www.linkedin.com/in/perfil-ficticio`, hora
`09:30`, franja `manana`, mensaje «Candidatura ficticia de prueba E2E en navegador real.»,
casilla de privacidad marcada y `website` vacío. CV: `cv-ana-ficticio.pdf`, 146 bytes,
`application/pdf`, con la marca ficticia `MARCA-FICTICIA-E2E-NAVEGADOR-20261230`.

- Resultado observado en el navegador: `POST /api/empleo` → **HTTP 200** en 580,3 ms, con
  cuerpo exacto
  `{"ok":true,"codigo":"EMP-BFEWDG","mensaje":"Hemos recibido tu candidatura. Te hemos enviado un correo de acuse."}`.
- La alerta `#empleo-exito` es visible, tiene `role="status"` y `tabindex="-1"`, recibe el
  foco (`document.activeElement.id === "empleo-exito"`) y muestra el texto exacto; `#empleo-error`
  sigue oculta, `#empleo-avisos` está vacío, el formulario queda limpio (todos los campos
  vacíos y sin marcar, 0 archivos) y el botón vuelve a estar habilitado con «Enviar candidatura».
- En la pestaña de red (`POST http://127.0.0.1:8080/api/empleo`, tipo `fetch`): **una sola
  CSP** (`default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:;
  font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors
  'none'; object-src 'none'`), **0 cabeceras `Access-Control-Allow-*`**, **sin `X-Api-Key`**
  ni en la petición ni en la respuesta, `Content-Type: application/json; charset=utf-8`,
  `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy:
  strict-origin-when-cross-origin`, `Permissions-Policy`, COOP y CORP `same-origin`,
  `Server: nginx`; `Origin` y `Referer` del mismo origen y `Sec-Fetch-Site: same-origin`.
  **Consola: 0 mensajes.** Nota: el harness de navegador añadió sus propias cabeceras de
  proxy (`Proxy-Authorization` y `Proxy-Connection`); no salen de la web ni de Nginx y no se
  imprimió su valor.
- Verificación en servidor (`verificar_e2e_empleo.py`, 52 PASS, 0 FAIL, 5 HALLAZGO):
  - **Mailpit**: exactamente 2 correos. Primero el aviso a `rrhh@mutuasafevita.es` a las
    `21:07:08.677Z` (22:07:08 local), asunto `Nueva candidatura — EMP-BFEWDG — Sanitaria,
    Tecnológica`, con 1 adjunto `CV-5efe81ddec03633893ea5f00ad74ba21.pdf`,
    `application/pdf`, 146 bytes y contenido exacto (contiene la marca). Después el acuse a
    `ana.fernandez@ejemplo.com` a las `21:07:08.719Z`, asunto `Hemos recibido tu candidatura —
    EMP-BFEWDG`, sin adjunto. El cuerpo del aviso incluye nombre, perfil y mensaje ficticios;
    el acuse, el texto de confirmación.
  - **`empleo.csv`**: 1 fila de datos, `['EMP-BFEWDG','2026-12-30T22:07:08+01:00',
    'enfermeria;informatica','manana','09:30','a***@ejemplo.com','******098','[omitido: 53
    caracteres]','[omitido: 43 caracteres]','pdf','146']`; sin nombre, teléfono ni email en
    claro, sin URL ni marca del PDF; cabecera de 11 columnas.
  - **n8n**: `execution_entity` y `execution_data` en `(0,0)`; `storage` sin archivos;
    `/tmp` solo con el directorio vacío `n8nDataTableUploads`; la marca/binario del PDF no
    aparece en `/home/node/.n8n` ni en `/tmp`; `n8nEventLog.log` sin PII, sin nombre de CV ni
    valores de `.env`.
  - **Nginx y web**: sin rastro de la marca, del nombre del CV ni de `EMP-` en
    `/var/cache/nginx` ni `/tmp`; `GET /` sigue en 200; el webhook directo sin clave sigue en
    403.
  - **Hallazgo**: los campos de texto del formulario sí aparecen en bytes del
    `database.sqlite`/`database.sqlite-wal` de n8n; se detalla en la sección 4.1.

### 3.2. Error forzado (CV no permitido, HTTP 415)

Tras recargar la página, se rellenó el formulario con datos ficticios distintos: Elena
Ficticia Mora de Prueba, San Lorenzo del Pinatar, 600 111 222,
`elena.ficticia@ejemplo.com`, puestos `enfermeria` + `informatica`, perfil
`https://www.linkedin.com/in/perfil-ficticio-error`, hora `10:15`, franja `tarde`, mensaje
«Prueba de error forzado E2E con CV no permitido.», privacidad marcada y `website` vacío. Se
adjuntó `cv-malicioso.exe` (26 bytes, `application/x-msdownload`, contenido ficticio
`MZ…FICTICIO-E2E-ERROR-CV`).

Para que la petición llegara al servidor se manipuló solo el DOM de la pestaña: como el
formulario tiene `novalidate` y la validación de archivo del cliente es JavaScript, se
sobrescribió `window.validarEmpleo = () => []` (override confirmado: la función devolvía `[]`)
y se asignó el archivo al `input` con `DataTransfer`/`File`. La validación del navegador es
solo comodidad; la comprobación real es la del servidor.

- Resultado observado en el navegador: `POST /api/empleo` → **HTTP 415** en 271,1 ms, cuerpo
  exacto `{"ok":false,"mensaje":"El formato de la solicitud no es válido."}`.
- La alerta `#empleo-error` es visible, tiene `role="alert"` y `tabindex="-1"`, recibe el
  foco y muestra el texto exacto: «El formato de la solicitud no es válido. Si el problema
  continúa, escríbenos a Safevita.info@mutuasafevita.es.» (mensaje del contrato más el correo
  de contacto que añade el frontend, sin trazas ni detalles internos). `#empleo-exito` sigue
  oculta, `#empleo-avisos` vacío y el botón está habilitado.
- El formulario **conserva** todos los valores escritos: nombre, apellidos, población,
  teléfono, email, puestos, perfil, hora, franja, mensaje, privacidad y el archivo
  `cv-malicioso.exe` (26 bytes).
- En la pestaña de red: **1 CSP**, **0 cabeceras CORS**, sin `X-Api-Key`, `Content-Type:
  application/json; charset=utf-8`; consola con 1 único mensaje, el esperado: `Failed to load
  resource: the server responded with a status of 415 (Unsupported Media Type)`.
- Verificación en servidor (`verificar_e2e_error.py`, 44 PASS, 0 FAIL):
  - Sin correo dirigido a `elena.ficticia@ejemplo.com` y sin ninguna mención a la candidata
    del error en Mailpit; `empleo.csv` sin rastro de sus datos (ni fila nueva por el 415).
  - Sin archivos `CV-*` ni `*malicioso*` en n8n ni en Nginx; `storage` vacío; BD `(0,0)`.
  - Log de n8n: `[empleo] WARN solicitud rechazada {"peticion":"c90085c5","http":415,"campos":["archivo_extension"]}`
    (sin valores). Access log de Nginx: `"POST /api/empleo HTTP/1.1" 415 66`.
  - Logs de n8n, Nginx y `n8nEventLog.log` sin PII de la candidata ni valores de `.env`.
  - Mailpit y `empleo.csv` quedaron con los correos/filas del éxito y de la candidatura
    ajena `EMP-DNTJPT`; el 415 no añadió nada.

## 4. Fallos encontrados y hallazgos abiertos

En la repetición de las pruebas de la issue #9 **no apareció ningún fallo nuevo del contrato
de la fase 3**: las seis baterías de servidor pasaron con 0 fallos (685 comprobaciones) y los
dos escenarios de navegador real también (52/0 y 44/0). Los fallos de implementación de la
fase 3 ya se encontraron y corrigieron durante la issue #8 y están anotados en `docs/ai-log.md`
(T-017) y en la spec 03 (entre otros: `webhookId` necesario en n8n 3.7.6 pero no versionado,
`hora` vacía/omitida válida, extensión no permitida → 415 `archivo_extension` y saneado previo
del nombre por n8n). La única incidencia de la #9 fue la interrupción por infraestructura del
primer intento de la batería 6.3 (sección 2), que no era un fallo del código.

### 4.1. Hallazgo abierto: residuo de campos del formulario en el SQLite interno de n8n

Al verificar el E2E de éxito se buscó en crudo (`grep -R -a`) dentro de `/home/node/.n8n` y
`/tmp` de n8n, y además de confirmar que la marca/binario del PDF no aparece, se encontró que
los campos de texto del formulario sí estaban en `database.sqlite` y `database.sqlite-wal`:

- Cadenas encontradas en `/home/node/.n8n/database.sqlite` y `database.sqlite-wal`:
  `ana.fernandez@ejemplo.com`, `cv-ana-ficticio.pdf`, `654 321 098`, `perfil-ficticio`,
  `Candidatura ficticia de prueba E2E…` y `Fernández Martínez`.
- La marca del PDF (`MARCA-FICTICIA-E2E`) y los datos de otra candidatura ficticia anterior
  (`luis.ficticio@ejemplo.com`) **no** aparecen.

Para saber si eran filas vivas o residuo, se copió la base (con su WAL) a `%TEMP%` y se
analizó la copia; la copia se borró al terminar:

- **0 coincidencias en filas vivas** de las 211 tablas (`select *` sobre todas las tablas,
  incluidos BLOB como texto).
- En los bytes crudos de la copia (tras reproducir el WAL): `ana.fernandez@ejemplo.com` ×16,
  `654 321 098` ×18, `Fernández Martínez` ×16, `perfil-ficticio` ×13,
  `cv-ana-ficticio.pdf` ×7, `Candidatura ficticia de prueba E2E…` ×1; marca del PDF ×0;
  `luis.ficticio@ejemplo.com` ×0.
- La base está en modo WAL, con `freelist_count = 1804`, `page_count = 3065` y
  `page_size = 4096`: hay páginas libres donde SQLite conserva contenido de filas ya
  borradas hasta que se reutilizan.
- Tras ejecutar `VACUUM` **en la copia**, todas las cadenas buscadas bajaron a 0.

Interpretación honesta:

- `execution_entity` y `execution_data` siguen en `(0,0)` y `EXECUTIONS_DATA_PRUNE=false`
  sigue haciendo que n8n borre físicamente la ejecución al terminar; **no hay filas vivas**
  con esos datos.
- No hay copia del CV ni del adjunto: el binario y la marca del PDF no aparecen; el CSV está
  enmascarado y no guarda nombre original ni mensaje.
- Pero los datos de texto que n8n 3.7.6 manejó en memoria durante la ejecución quedan en
  páginas libres y en el WAL del SQLite interno hasta que se reutilicen o se compacte. Es una
  **limitación de n8n 3.7.6**, no un fallo del contrato 6.3 (que exige ausencia de copia del
  CV y de archivos `CV-*`/nombre original persistentes), pero **es un riesgo real para
  producción**: con datos reales, quien pueda leer el volumen `n8n_data` o el archivo
  `database.sqlite` podría recuperar esos campos. En local los datos son ficticios y no se ha
  hecho `VACUUM` de la base real de n8n. Queda trasladado a la issue #10 (producción), donde
  habrá que decidir cómo mitigarlo (por ejemplo, compactar/limpiar la base en paradas o
  mantenimiento, controlar el acceso al volumen y a los backups, o valorar otra persistencia).
- Este hallazgo se refleja en la tabla de 27 puntos (filas 3 y 27) y en los riesgos de la
  sección 6; no se oculta ni se presenta la fase 3 como perfecta.

## 5. Rotación de `API_KEY_EMPLEO` (requisito 25)

Repetida el **30 de diciembre de 2026** en local, sin imprimir ningún valor
(`pruebas_rotacion_empleo.py`, 32 comprobaciones, 0 fallos):

1. Se leyó la clave antigua de `.env` en memoria (43 caracteres) y se generó una nueva con
   `secrets.token_urlsafe(32)` (43 caracteres, distinta).
2. Se exportó **solo** la credencial Header Auth `SafeVita - Empleo X-Api-Key` a un archivo
   temporal dentro de n8n, se actualizaron su valor y la cabecera `X-Api-Key` con un script
   que leyó la clave por la entrada estándar (sin argumentos de línea de comandos), se
   reimportó la credencial y se borraron el JSON temporal y el script.
3. Se reexportó la credencial para comprobar que guarda exactamente la clave nueva.
4. Se actualizó `.env` con la clave nueva, sin la antigua y conservando el resto de variables;
   se reinició n8n (hasta que `/healthz` respondió, `healthy` y el webhook de empleo volvió a
   registrarse) y se recreó Nginx (`docker compose up -d --force-recreate nginx`) para que
   `envsubst` inyectara la clave nueva; `nginx -t` correcto y `GET /` en 200.
5. Pruebas:
   - Directo a n8n con la clave **antigua** → 403; sin clave → 403.
   - Directo a n8n con la clave **nueva** y un formulario con email inválido → 400 (la clave
     ya vale y el workflow valida, sin efectos).
   - `POST /api/empleo` válido por Nginx con la clave nueva (y `X-Api-Key: falsa` del cliente,
     que Nginx sobrescribe) → **200** con código `EMP-RNTG29`, CSP única y sin CORS.
   - `empleo.csv` 4→5 filas con el código devuelto; Mailpit +2 correos (aviso a RRHH con el
     PDF adjunto exacto y acuse sin adjunto).
   - `execution_entity`/`execution_data` `(0,0)` antes y después; `storage` vacío; sin
     archivos `CV-*`; logs de n8n y Nginx sin la clave antigua ni la nueva; `.env` solo
     contiene la clave nueva.
6. La clave antigua no estaba en ningún archivo versionado ni en el historial de git; los
   valores actuales de los cuatro secretos tampoco (sección 2, comprobación de secretos).

Queda pendiente para producción repetir el procedimiento con el SMTP real y la contraseña del
editor de n8n, y anotar fecha y causa si alguna vez hay que rotar por un incidente.

## 6. Riesgos y limitaciones que siguen abiertos

1. **Residuo SQLite de n8n** (sección 4.1): campos de texto de la candidatura en páginas
   libres/WAL de `database.sqlite` pese a no haber filas vivas ni copia del CV. Riesgo para
   producción (#10); no se ha hecho `VACUUM` en la base real local.
2. **No hay transacción entre correos y CSV**: si falla la escritura del CSV después de
   enviar los correos, la persona recibe un 502 genérico y el CSV no cambia, pero los dos
   correos ya salieron (comprobado con `empleo.csv` en solo lectura). Si falla Mailpit, se
   responde 502 sin fila nueva ni correos (comprobado con Mailpit parado). No se puede
   deshacer un correo enviado; se acepta y se documenta.
3. **Sin antivirus, sandbox ni validación completa de PDF/OLE/OOXML**: solo extensión, MIME
   declarado, firma mágica, entradas mínimas del DOCX, tamaño (5 MiB) y nombre. Un PDF, DOC o
   DOCX malicioso que cumpla esas comprobaciones se adjunta y se reenvía a RRHH: el adjunto
   debe tratarse como no confiable. La validación en profundidad de documentos y el antivirus
   están fuera de alcance de la fase 3.
4. **Copia del CV en el correo**: la única copia persistente del CV durante las pruebas es el
   adjunto del aviso a RRHH en Mailpit (`mailpit_data`), vaciado al terminar. En producción
   vivirá en el buzón de RRHH y en su servidor de correo, fuera del alcance del proyecto.
5. **Límite de peticiones por IP en memoria**: `limit_req`/`limit_conn` usan la IP de la
   conexión; un reinicio o recarga de Nginx reinicia los contadores (las suites lo aprovechan
   para repetir pruebas). En producción, detrás de un proxy o CDN, habrá que configurar la IP
   real (`real_ip`/`X-Forwarded-For`). El cupo de empleo es independiente del de reserva.
6. **Sin HTTPS ni HSTS en local**: es HTTP a propósito en `127.0.0.1`; la redirección 301,
   HSTS, `N8N_SECURE_COOKIE=true`, el editor tras IP/VPN y el SMTP real son de la issue #10.
7. **Dependencias**: imágenes fijadas por versión, pero **no hay Dependabot** configurado en
   `.github/` y no se ha ejecutado `docker scout` ni `trivy`; `gitleaks` no está instalado.
8. **Búsqueda de secretos**: se hizo con búsqueda propia y `git log --all -S`; falta repetirla
   con una herramienta dedicada antes de publicar.
9. **CSV `empleo.csv`**: guarda 11 columnas enmascaradas (sin nombre, apellidos, población,
   email/teléfono completos, mensaje, URL, nombre original del CV ni contenido); vive en
   `n8n_data`; dos escrituras simultáneas podrían pisarse (limitación aceptada para la demo).
   Persiste tras `down`/`up -d`; si el archivo no existe se recrea con cabecera.
10. **Navegador**: el E2E se hizo en un único navegador Chromium 152 real automatizado; no se
    ha probado Firefox, Safari, móvil físico ni lector de pantalla. La consola del éxito quedó
    vacía; en el error forzado solo apareció el 415 esperado.
11. **`n8nEventLog.log`** crece con el uso y no se rota en local; no contiene PII del
    formulario, ni marca del CV, ni valores de `.env`.
12. **Aviso de privacidad**: sigue siendo una demo honesta, no un documento legal (RGPD,
    LOPDGDD, ENS, ISO 27001 fuera de alcance). No usar datos personales reales.
13. **Datos de prueba**: la candidatura ajena `EMP-DNTJPT` y los datos ficticios de las
    pruebas se borraron en la limpieza final (Mailpit vacío, `empleo.csv` eliminado,
    `reservas.csv` restaurado); los datos ficticios del E2E pueden permanecer como páginas
    libres en el SQLite de n8n (punto 1).

## 7. Cómo reproducir las comprobaciones de la fase 3

Desde la raíz del proyecto, con Docker Desktop arrancado, el `.env` local preparado, el
workflow de empleo importado con sus credenciales y publicado (ver `README.md`):

```powershell
# 1) Levantar o reconstruir y comprobar salud
docker compose up -d --build
docker compose ps

# 2) Validador obligatorio
python -X utf8 scripts/validar.py
git diff --check

# 3) Métodos, Content-Type y rutas de /api/empleo
curl.exe -i -X GET http://127.0.0.1:8080/api/empleo
curl.exe -i -X OPTIONS http://127.0.0.1:8080/api/empleo -H "Origin: https://ejemplo.com"
curl.exe -i -X POST http://127.0.0.1:8080/api/empleo -H "Content-Type: application/json" -d "{}"
curl.exe -s -o NUL -w "/api/empleo/ -> %{http_code}`n" http://127.0.0.1:8080/api/empleo/
curl.exe -s -o NUL -w "/empleo.csv -> %{http_code}`n" http://127.0.0.1:8080/empleo.csv
curl.exe -s -o NUL -w "/webhook/empleo -> %{http_code}`n" http://127.0.0.1:8080/webhook/empleo

# 4) Acceso directo a n8n sin clave (debe ser 403)
curl.exe -i -X POST http://127.0.0.1:5678/webhook/empleo -H "Content-Type: multipart/form-data; boundary=X" --data-binary "--X--"

# 5) Ráfaga al límite de empleo (4 pasan con 400 y luego 429 con Retry-After: 60)
for ($i = 1; $i -le 6; $i++) {
  curl.exe -s -o NUL -w "POST $i -> %{http_code}`n" -X POST http://127.0.0.1:8080/api/empleo -F "nombre=x"
}

# 6) Ejecuciones de n8n tras una solicitud o un fallo (deben ser 0,0)
docker compose exec -T n8n node -e "const {DatabaseSync}=require('node:sqlite'); const db=new DatabaseSync('/home/node/.n8n/database.sqlite',{readOnly:true}); console.log(db.prepare('SELECT COUNT(*) AS n FROM execution_entity').get().n + ',' + db.prepare('SELECT COUNT(*) AS n FROM execution_data').get().n)"

# 7) CV temporal y storage (deben quedar vacios tras la peticion)
docker compose exec -T n8n sh -c "ls -la /home/node/.n8n/storage; ls -la /tmp"

# 8) CSV de empleo (si existe; solo datos ficticios)
docker compose exec -T n8n cat /home/node/.n8n/safevita/empleo.csv
# Mailpit: http://127.0.0.1:8025
```

- **Extremo a extremo (éxito)**: abrir `http://127.0.0.1:8080/solicitudTrabajo.html`, rellenar
  una candidatura ficticia con un PDF ficticio válido (por ejemplo con `%PDF-1.4` y una marca
  única), enviar y comprobar la alerta de éxito con código `EMP-XXXXXX`, que el formulario
  queda limpio, los 2 correos en Mailpit (aviso con adjunto `CV-<32 hex>.pdf` y acuse sin
  adjunto), la fila enmascarada en `empleo.csv` y, en la pestaña de red, una sola CSP, 0
  cabeceras CORS y ninguna `X-Api-Key`.
- **Error forzado desde el navegador**: recargar la página, rellenar el formulario y, en la
  consola de desarrollo, sobrescribir la validación de cliente (`window.validarEmpleo = () => []`),
  adjuntar un `.exe` ficticio al `input` del CV mediante `DataTransfer`/`File` y enviar. El
  servidor debe responder 415 JSON y la web mostrar `#empleo-error` con el texto del contrato
  sin detalles internos, conservando lo escrito y el archivo. También se puede comprobar el
  400 con un campo inválido usando `curl -F` contra `/api/empleo`.
- **Consultas por `curl` con multipart**: un CV ficticio válido se puede enviar con
  `curl.exe -F "nombre=..." -F "curriculum=@cv-ficticio.pdf;type=application/pdf" ...` y el
  resto de campos de la sección 5.1 de la spec 03; para `.exe`, PDF falso, 5 MiB, 6 MiB o
  nombres con `../` se usan los mismos campos y el archivo correspondiente.
- **Residuo SQLite (sección 4.1)**: tras un envío válido,
  `docker compose exec -T n8n sh -c "grep -R -a -l -- 'texto-ficticio-buscado' /home/node/.n8n /tmp"`
  encuentra los campos de texto en `database.sqlite`/`database.sqlite-wal`; `SELECT` sobre
  todas las tablas no devuelve coincidencias; `VACUUM` en una **copia** las elimina. No hace
  falta repetirlo para las pruebas normales.
- **Limpieza al terminar**: vaciar Mailpit (`DELETE http://127.0.0.1:8025/api/v1/messages`),
  borrar `empleo.csv` de prueba (`docker compose exec -T n8n rm /home/node/.n8n/safevita/empleo.csv`),
  restaurar `reservas.csv` si se ha usado la reserva, y borrar `/tmp/n8nDataTableUploads` si
  existe.
- Las seis baterías completas de servidor (114, 329, 165, 30, 15 y 32 comprobaciones) y las
  verificaciones del E2E y de la limpieza se ejecutaron con scripts temporales de Python fuera
  del repositorio (en `%TEMP%`), reutilizando las utilidades de la #8 (`empleo_common.py`); no
  se versionan. Los resultados y los casos concretos quedan anotados en las secciones 2 y 3 de
  este informe y en `docs/ai-log.md` (T-017 y T-018).
