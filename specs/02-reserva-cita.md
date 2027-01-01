# Spec 02 — Reserva de cita (fase 2)

- **Estado**: aprobada (PR #12 mergeada); fase 2 implementada y probada en local (issues #3,
  #4, #5 y #6 mergeadas; PR #20 mergeada, squash `1cf8754`). Revisión final de seguridad en
  local hecha (issue #10); sin despliegue en producción previsto
- **Fase**: 2
- **Depende de**: [`00-seguridad.md`](00-seguridad.md) y [`01-ui-ux.md`](01-ui-ux.md)
- **Issues relacionadas**: #2 (esta spec), #3 (Docker Compose), #4 (Nginx), #5 (workflow n8n),
  #6 (pruebas de F2 e informe), #10 (revisión final de seguridad en local)

## 1. Objetivo

Definir, antes de escribir código, cómo funciona la **reserva de cita** de Mutua SafeVita de
principio a fin: la infraestructura local con Docker Compose (Nginx + n8n + Mailpit), la
configuración de Nginx como única puerta de entrada, el workflow de n8n que recibe
`POST /api/reserva`, las validaciones en servidor, las respuestas HTTP, los correos y el
registro sin datos personales completos.

Para quién: personas que rellenan el formulario de reserva de la web ficticia y el autor, que
quiere aprender a montar una automatización con unas mínimas garantías de seguridad y poder
demostrar cada afirmación con una prueba.

> La implementación avanza por issues (#3–#6). Los criterios de aceptación de la sección 6
> solo se marcan `[x]` cuando se han probado de verdad; lo que no está probado sigue `[ ]`.

## 2. Contexto y alcance

### Incluido en la fase 2

- `docker-compose.yml` con tres servicios: `nginx`, `n8n` y `mailpit`, más `.env.example`
  documentado (el `.env` real no se versiona).
- `nginx/Dockerfile` y `.dockerignore`: imagen local de Nginx con `web/` y la configuración
  dentro (ver sección 4.1).
- Configuración de Nginx en `nginx/`: sirve `web/`, aplica cabeceras de seguridad, limita
  peticiones y hace de proxy de `POST /api/reserva` hacia n8n inyectando la cabecera secreta.
  La configuración completa está en `nginx/templates/default.conf.template` (plantilla que
  Nginx procesa con `envsubst` al arrancar) y `nginx/security-headers.conf` (issue #4).
- Workflow de n8n de la reserva, exportado sin credenciales a `n8n-workflows/reserva-cita.json`.
- Correos locales con Mailpit: acuse al paciente y aviso interno a recepción.
- Registro mínimo en un CSV dentro del volumen privado de n8n, con email, teléfono y mensaje
  enmascarados (sin nombre ni apellidos).
- Pruebas negativas y de éxito documentadas en `docs/informe-seguridad-fase-2.md`.

### Fuera de alcance de la fase 2

- Cambios de diseño o de comportamiento del frontend (`web/`): el contrato de la sección 5 es
  el que ya envía `web/js/app.js`. Si aparece un bug del frontend, se abre otra issue.
- Formulario de empleo y CV (spec 03, fase 3). El endpoint `/api/empleo` solo se nombra en
  Nginx y en el Compose para no tener que rehacerlos, pero su lógica no se implementa aquí.
- Confirmación real de cita, agenda, calendario, base de datos, login de usuarios, pagos,
  consulta o cancelación por código y encuesta de satisfacción (fase 4 o ideas).
- Envío de correo a direcciones reales: en local todo pasa por Mailpit.
- Despliegue en producción real (proveedor, dominio, HTTPS/HSTS real, SMTP real, secretos de
  producción): no previsto. La revisión final de seguridad se hace en local (issue #10); lo
  que la spec 00 exige para producción solo aplicaría si algún día se decide publicar.

## 3. Requisitos

### 3.1 Funcionales

- **Reserva**: el frontend envía `POST /api/reserva` con el JSON de la sección 5. El sistema
  valida en servidor, genera un código de referencia `SV-XXXXXX`, envía un acuse al correo
  indicado, envía un aviso interno a recepción, guarda una fila enmascarada en el CSV y
  responde con JSON de éxito.
- **Acuse de solicitud, no cita confirmada**: el correo y el mensaje deben dejar claro que la
  cita no queda confirmada hasta que recepción contacte. No hay agenda real.
- **Honeypot**: si `website` llega con cualquier contenido, no se valida el resto, no se
  envía ningún correo, no se escribe en el CSV y se responde un éxito genérico **sin código**
  (`{ "ok": true, "mensaje": "Hemos recibido tu solicitud." }`). Se registra el intento en el
  log de n8n a nivel `warn`, sin datos personales. El frontend oculta la línea del código
  cuando la respuesta no trae `codigo`.
- **Listas blancas**: especialidad, médico y franjas se validan contra las tablas de la
  sección 4.3. Cualquier valor fuera de lista, o incoherente entre `especialidad`/`medico` y
  sus nombres, se rechaza con 400.
- **Fecha**: `YYYY-MM-DD` válida (no vale `2026-02-30`), no anterior a hoy en
  `Europe/Madrid` y no posterior a un año desde hoy. La fecha de hoy sí se acepta.
- **Privacidad**: `privacidad` debe ser exactamente el booleano `true`.
- **Errores para la persona usuaria**: siempre JSON `{ "ok": false, "mensaje": "..." }` en
  español, claro, sin trazas, nombres de nodos ni detalles internos. El frontend añade el
  correo de contacto.
- **Registro mínimo (CSV)**: una fila por solicitud válida en
  `/home/node/.n8n/safevita/reservas.csv` (dentro del volumen `n8n_data`, fuera de `web/`).
  Columnas: `codigo`, `recibido_en` (ISO 8601 en `Europe/Madrid`), `beneficiario`,
  `especialidad`, `medico`, `fecha_solicitada`, `franjas`, `email_enmascarado`,
  `telefono_enmascarado`, `mensaje_enmascarado`. El archivo nunca se sirve por Nginx ni se
  versiona. Si no existe, se crea con cabecera.
- **Correos**: se configuran dos correos por solicitud válida (sección 4.5). Si falla el envío
  de los correos, se responde 502 con mensaje genérico y no se responde como éxito.
- **Idioma**: todo el texto visible y los mensajes de error van en español.

### 3.2 No funcionales y de seguridad (según la spec 00)

| Requisito de `00-seguridad.md` | Cómo se cumple en la fase 2 | Dónde se prueba |
|---|---|---|
| #1 Autenticación del editor de n8n | Editor solo en `127.0.0.1:${N8N_ADMIN_PORT}` en local (no publicado en Nginx); cuenta propietaria con contraseña larga creada a mano; `N8N_USER_MANAGEMENT_JWT_SECRET` propio; `N8N_SECURE_COOKIE=false` en local; `true` solo si algún día se publica (no previsto). | Revisión de Compose y `curl` a `/n8n/`, `/rest/` por Nginx → 404 |
| #2 Claves fuera del navegador | `web/` no contiene secretos; el navegador solo llama a `/api/reserva`; los secretos viven en `.env` y en credenciales cifradas de n8n. | `scripts/validar.py`, revisión del diff, búsqueda de secretos |
| #6 Validación en servidor | Nodo Code de n8n con todas las reglas de la sección 4.4; Nginx valida método y `Content-Type`. | Casos de la tabla de la sección 6.3 |
| #7 XSS | CSP estricta en Nginx; emails construidos escapando HTML; el frontend ya usa `textContent`; el mensaje se guarda enmascarado/omitido en CSV y se escapa en el correo interno. | Prueba con `<script>` en `mensaje` y revisión del HTML en Mailpit |
| #8 Logs sin datos sensibles | Formato de log de Nginx sin query string ni cuerpos; n8n a nivel `info`; el flujo no registra el cuerpo recibido; CSV enmascarado; ejecuciones no guardadas ni en éxito ni en error (con `EXECUTIONS_DATA_PRUNE=false` se borran físicamente al terminar; ver 4.6). | Revisión de logs, CSV y variables de ejecución |
| #9 Rutas de administración | Nginx solo expone `web/` y `POST /api/reserva` (y la reserva de `/api/empleo`); `/webhook/`, `/rest/`, `/n8n/`, `/metrics` no se proxifican. | `curl` a rutas internas → 404/403 |
| #11 Variables de entorno | `.env` en `.gitignore`, `.env.example` documentado; `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, `N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`, `N8N_HIRING_BANNER_ENABLED=false`, `N8N_LOG_LEVEL=info`. | `git status`, `docker compose config`, revisión |
| #12 Límite de peticiones | `limit_req` y `limit_conn` por IP en `/api/` con los valores de la sección 4.2; 429 + `Retry-After: 60`. | Ráfaga con `curl` → 429 |
| #13 CORS | Ninguna cabecera `Access-Control-Allow-*`; `OPTIONS` → 405. | `curl -i -H "Origin: https://ejemplo.com"` y `OPTIONS` |
| #14 Cabeceras de seguridad | CSP y cabeceras de la sección 4.2 en todas las respuestas (salvo HSTS, que no está previsto al no haber HTTPS real). | `curl -I` |
| #16 CSRF / secreto entre Nginx y n8n | El navegador no conoce `X-Api-Key`; Nginx sobrescribe esa cabecera con `API_KEY_RESERVA`; n8n exige Header Auth con el mismo valor. | `curl` directo a n8n sin cabecera → 403; enviando una falsa por Nginx no llega a n8n |
| #20 Modo depuración | Sin `NODE_ENV=development`; errores genéricos; Mailpit solo en local; `server_tokens off`. | Revisión y respuestas de error |
| #21 Dependencias | Imágenes Docker fijadas por versión (no `latest`); n8n Community sin nodos de terceros; Dependabot configurado en `.github/dependabot.yml` y escaneo local con Trivy en la revisión final (issue #10); PRs de versión de Dependabot desactivadas al cerrar el proyecto (issue #41, tras cerrar sin mergear la PR #40). | Revisión de `docker-compose.yml` y del informe final |
| #23 Archivos expuestos | Solo se monta `web/` en Nginx en modo lectura; `autoindex off`; bloqueo de dotfiles y `*.md`; `specs/`, `docs/`, `legacy/`, `nginx/`, `n8n-workflows/` y `.env` no están dentro del contenedor de Nginx. | `curl` a `/.env`, `/.git/config`, `/legacy/`, `/specs/`, `/docs/` |
| #24 Secretos en git | Antes del primer commit con Docker: revisar el diff, `.gitignore` y el historial; ningún secreto en `.env.example` ni en el JSON exportado. | `grep`, `git log -p`, `scripts/validar.py` |
| #25 Rotación de claves | Procedimiento de la spec 00, sección 6: cambiar `API_KEY_RESERVA` en `.env` y en la credencial de n8n, reiniciar Nginx y n8n, y anotar la fecha. | Probado en local el 29-dic-2026 (informe F2, sección 5) |
| #27 Informe y pruebas | `docs/informe-seguridad-fase-2.md` con resultados reales y criterios marcados solo si se probaron. | Issue #6 |

## 4. Diseño

### 4.1 Arquitectura y Docker Compose

```
Navegador ──► http://127.0.0.1:8080 (solo localhost)
                │
                ▼
           Nginx (puerto 80 en la red de Compose)
           ├── /                → web/ copiado en la imagen (/usr/share/nginx/html)
           └── POST /api/reserva → http://n8n:5678/webhook/reserva  (+ X-Api-Key)
                                    │
                                    ▼
                                  n8n ──► Mailpit (mailpit:1025) → acuse + aviso interno
                                   │
                                   └──► CSV enmascarado en n8n_data (/home/node/.n8n/safevita/)
```

Servicios de `docker-compose.yml`:

| Servicio | Imagen | Puertos publicados (solo local) | Volúmenes / montajes | Para qué |
|---|---|---|---|---|
| `nginx` | `safevita-nginx:local`, construida con `nginx/Dockerfile` sobre `nginx:1.30.9-alpine` (versión fija; nunca `latest`) | `127.0.0.1:${WEB_PORT:-8080}:80` | Sin volúmenes: `web/`, `nginx/templates/default.conf.template` y `nginx/security-headers.conf` se copian en la imagen con `COPY` | Única puerta de entrada |
| `n8n` | `n8nio/n8n:3.7.6` | `127.0.0.1:${N8N_ADMIN_PORT:-5678}:5678` solo para el editor en local (si algún día se publica, iría tras IP permitida/VPN) | `n8n_data:/home/node/.n8n` | Backend de la reserva |
| `mailpit` | `axllent/mailpit:v1.35.1` | `127.0.0.1:${MAILPIT_UI_PORT:-8025}:8025` (UI); SMTP 1025 solo en la red interna | `mailpit_data:/data` (`MP_DATABASE=/data/mailpit.db`) | Buzón falso de desarrollo |

- Todos los servicios están en una red de Compose dedicada (`safevita`); nginx llega a n8n por
  el nombre de servicio `n8n` y n8n a Mailpit por `mailpit:1025`. Los únicos puertos que se
  publican al host están ligados a `127.0.0.1` para que no queden expuestos a la red local.
- **Nginx se construye con `nginx/Dockerfile` en vez de usar *bind mounts*.** El proyecto vive
  en la unidad extraíble `F:` (USB, FAT32) y Docker Desktop en Windows no comparte unidades
  extraíbles: los montajes desde `F:` llegan vacíos al contenedor (comprobado en la issue #3).
  Por eso `.dockerignore` deja en el contexto de construcción solo `web/` y `nginx/`, y el
  `Dockerfile` hace `COPY` de ambas dentro de la imagen. Consecuencia práctica: tras cambiar
  `web/` o `nginx/` hay que reconstruir con `docker compose up -d --build nginx`. La clave
  `API_KEY_RESERVA` no se copia en la imagen: se inyecta al arrancar con la plantilla
  `nginx/templates/default.conf.template` y `envsubst` (filtro
  `NGINX_ENVSUBST_FILTER=API_KEY_RESERVA`) a partir de una variable de entorno del contenedor.
- Healthchecks en los tres servicios (nginx: `GET /` → 200; n8n: `GET /healthz` → 200;
  Mailpit: `GET /livez` → 200) y `depends_on` para arrancar en orden: Mailpit → n8n → nginx.
- Versiones fijadas en la issue #3: `nginx:1.30.9-alpine` (base del Dockerfile),
  `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`. Dependabot (`.github/dependabot.yml`) se
  configuró en la revisión final (issue #10), pero sus PRs de versión se desactivaron con
  `open-pull-requests-limit: 0` al cerrar el proyecto formativo (issue #41), tras probar y
  cerrar sin mergear la PR #40 (`nginx:1.31.0-alpine`) porque empeoraba Trivy. El archivo se
  conserva con una nota explicativa para poder reactivarlo; cualquier actualización de
  imágenes es una tarea de mantenimiento aparte.
- **No hay base de datos propia.** El registro es un CSV en el volumen de n8n. Al ser un
  proyecto personal sin concurrencia alta, el workflow lee el CSV si existe, añade la fila y lo
  reescribe; esta limitación (dos solicitudes simultáneas podrían pisarse) se documenta como
  aceptada para la demo.

Variables de `.env` (`.env.example` versionado con valores de ejemplo; `.env` real ignorado):

| Variable | Uso | Ejemplo en `.env.example` |
|---|---|---|
| `WEB_PORT` | Puerto local de Nginx | `8080` |
| `N8N_ADMIN_PORT` | Puerto local del editor de n8n (solo `127.0.0.1`) | `5678` |
| `MAILPIT_UI_PORT` | Puerto local de la interfaz de Mailpit | `8025` |
| `N8N_ENCRYPTION_KEY` | Clave de cifrado de credenciales de n8n (≥ 32 caracteres) | `cambia-por-una-clave-larga-aleatoria` |
| `N8N_USER_MANAGEMENT_JWT_SECRET` | Secreto JWT de la gestión de usuarios de n8n | `cambia-por-un-secreto-largo-aleatorio` |
| `API_KEY_RESERVA` | Valor de `X-Api-Key` que inyecta Nginx y exige n8n | `cambia-por-una-clave-aleatoria-de-32-o-mas` |

Variables fijas de n8n en el Compose (no secretas): `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`,
`N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`,
`N8N_HIRING_BANNER_ENABLED=false`, `N8N_LOG_LEVEL=info`, `N8N_PORT=5678`,
`N8N_SECURE_COOKIE=false` (local; `true` solo si algún día se publica), `GENERIC_TIMEZONE=Europe/Madrid`,
`EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`, `EXECUTIONS_DATA_PRUNE=false` (ver 4.6).

Variables añadidas en la issue #5 (todas fijas, no secretas):

| Variable | Valor | Por qué |
|---|---|---|
| `CODE_ENABLE_STDOUT` | `true` | En n8n 3.x los `console.log` de los nodos Code no salen al log del contenedor en ejecuciones automáticas; con esto sí salen. Solo se escriben mensajes sin datos personales (sección 4.4). |
| `N8N_BLOCK_FILE_ACCESS_TO_N8N_FILES` | `false` | n8n 3.x bloquea los nodos de archivo dentro de `/home/node/.n8n` (`Access to the file is not allowed`). Se desactiva el bloqueo general solo junto con la restricción siguiente. |
| `N8N_RESTRICT_FILE_ACCESS_TO` | `/home/node/.n8n/safevita` | Limita los nodos de archivo a esa única subcarpeta; el resto de `.n8n` (base interna, credenciales, claves) sigue sin ser accesible desde los nodos. |
| `EXECUTIONS_DATA_SAVE_ON_ERROR` | `none` | Comprobado en la #5: sin esta variable, un fallo de escritura del CSV guardaba una ejecución (id 101) cuyo `execution_data` contenía el nombre y el email completos; con `none` ya no se guarda ninguna ejecución de error. |
| `EXECUTIONS_DATA_PRUNE` | `false` | Cambiado en la #6: con la poda activada (`true`), n8n 3.7.6 marca como borrada la ejecución no guardada pero sus datos (incluida PII) siguen en `execution_data` hasta la siguiente poda periódica; tras los fallos controlados se vieron las ejecuciones 368 y 369 con datos completos. Con `false`, n8n borra físicamente la ejecución al terminar (éxito y error); comprobado `execution_entity`/`execution_data` en `(0,0)` tras fallos y éxito. Las ejecuciones manuales del editor sí se guardan y ya no se podan solas (ver informe F2, sección 4). |

- **Registro CSV**: `/home/node/.n8n/safevita/reservas.csv`, dentro del volumen `n8n_data` y
  fuera de `web/`; Nginx nunca lo sirve. Se crea con cabecera si no existe y sobrevive a
  `docker compose down` / `up -d` y a la recreación del contenedor de n8n. Decisión del autor:
  se mantiene dentro de `n8n_data` por ser más ordenado; `specs/00-seguridad.md` (requisito 3
  y sección 2) se actualizó para reflejarlo y ya no hay discrepancia.

Recomendación para generar secretos: `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
La credencial SMTP de Mailpit y la de Header Auth se crean en la interfaz de n8n (sección 4.6),
no en el repositorio; n8n las guarda cifradas en el volumen `n8n_data`.

### 4.2 Nginx

- **Estático**: `root /usr/share/nginx/html; index index.html; try_files $uri $uri/ =404;`
  `autoindex off;`. Solo contiene `web/` (copiado en la imagen). Bloqueo de dotfiles
  (`location ~ /\. { return 404; }`) y de `*.md` (`location ~* \.md$ { return 404; }`).
  `server_tokens off;`. Implementado en la #4 (los bloqueos de dotfiles y `*.md` ya estaban
  desde la #3).
- **Cabeceras de seguridad** en todas las respuestas (aplicadas desde el bloque `server`):
  - `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'`
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`
  - `Cross-Origin-Opener-Policy: same-origin`
  - `Cross-Origin-Resource-Policy: same-origin`
  - `server_tokens off`
  - HSTS **no** se envía: no hay HTTPS real previsto; si algún día se publica, se añadirá `Strict-Transport-Security: max-age=31536000; includeSubDomains` (issue #10).
- **Tipos MIME**: incluir `mime.types`; comprobar que `.webp` se sirve como `image/webp`,
  `.css` como `text/css`, `.js` como `text/javascript` y `.html` como `text/html; charset=utf-8`.
  La imagen `nginx:1.30.9-alpine` sirve `.js` como `application/javascript`; en la #4 se
  corrige con una `location ~* \.js$` que fija `text/javascript`. `charset utf-8` se aplica a
  HTML (por defecto) y a JSON (`charset_types application/json`).
- **`/api/reserva`** (`location = /api/reserva`):
  - Solo `POST`. Cualquier otro método (`GET`, `PUT`, `DELETE`, `OPTIONS`, etc.) → **405**
    JSON `{ "ok": false, "mensaje": "Método no permitido." }` con `Allow: POST`.
  - `Content-Type` debe empezar por `application/json` (se admite `; charset=utf-8`); si no
    → **415** JSON `{ "ok": false, "mensaje": "El formato de la solicitud no es válido." }`.
  - `client_max_body_size 16k;` (global del servidor: `1m`). Si se supera → **413** JSON
    `{ "ok": false, "mensaje": "La solicitud es demasiado grande." }`.
  - `limit_req_zone $binary_remote_addr zone=api_reserva:10m rate=5r/m;` y
    `limit_req zone=api_reserva burst=3 nodelay;` → en una ráfaga pasan como máximo 4
    peticiones y la siguiente recibe **429** JSON con `Retry-After: 60`.
  - `limit_conn_zone $binary_remote_addr zone=api_conn:10m;` y `limit_conn api_conn 10;`.
  - Cabeceras al proxy: `Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto` y
    **`X-Api-Key: <API_KEY_RESERVA>`** (sobrescribe cualquier `X-Api-Key` que envíe el
    cliente; el valor se inyecta desde la variable de entorno, nunca está en el archivo
    versionado). No se envían cookies al proxy.
  - `proxy_pass http://n8n:5678/webhook/reserva;` con `proxy_connect_timeout 5s;`,
    `proxy_send_timeout 20s;`, `proxy_read_timeout 20s;`.
  - `proxy_intercept_errors on;` sin mostrar páginas de error de n8n: los errores del proxy
    (401, 403, 404, 500, 502, 503, 504) se convierten en **502** JSON
    `{ "ok": false, "mensaje": "No hemos podido tramitar tu solicitud. Inténtalo de nuevo más tarde." }`.
    Se incluye 404 porque n8n devuelve 404 si el webhook no existe; así nunca se filtra su
    página de error. (En la #4, sin workflow todavía, un `POST` válido recibía ese 502; desde
    la #5 el webhook responde según el workflow).
  - `error_page 400 422 = @datos_invalidos;` (añadido en la #5): el 400 del workflow ya trae el
    JSON de validación, pero si el cuerpo no es JSON válido n8n responde **422** con su propio
    mensaje antes de ejecutar el workflow. Ambos se convierten en **400** JSON
    `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`, sin detalles de n8n. El
    422 de n8n solo puede verse llamando directo al puerto de administración
    (`127.0.0.1:5678`, documentado en 5.2).
  - **Cabeceras de n8n ocultas (añadido en la #6)**: en las respuestas 200, n8n añade su
    propia CSP (`sandbox ... allow-scripts`) y, si la petición trae `Origin`,
    `Access-Control-Allow-Origin: *` y el resto de cabeceras CORS. La location las oculta con
    `proxy_hide_header` (`Content-Security-Policy` y todas las `Access-Control-Allow-*`) para
    que el navegador reciba solo la CSP de Nginx y nunca cabeceras CORS. Comprobado en
    respuestas 200, errores, honeypot y `OPTIONS`.
  - Sin ninguna cabecera `Access-Control-Allow-*`, tampoco en las respuestas de error.
- **Resto de `/api/`**: `location ^~ /api/ { default_type application/json; return 404 '{"ok":false,"mensaje":"Recurso no encontrado."}'; }`
  (las coincidencias exactas `= /api/reserva` y `= /api/empleo` tienen prioridad). La ruta
  `/api/empleo` se deja preparada para la fase 3: `POST` al webhook de empleo, con su propia
  clave y límite (se detallarán en la spec 03); hasta entonces puede devolver 404/502 sin
  afectar a la reserva. En la #4 devuelve 404 JSON (cae en `location ^~ /api/`); su proxy y
  el límite de 6 MB se definirán en la spec 03.
- **Rutas internas**: `/webhook/`, `/rest/`, `/n8n/`, `/metrics`, `/healthz` y cualquier
  dotfile responden 404/403 desde fuera; nunca se proxifican a n8n.
- **Logs**: access log con formato propio sin query string ni User-Agent:
  `'$remote_addr - [$time_local] "$request_method $uri $server_protocol" $status $body_bytes_sent'`.
  `error_log` a nivel `warn`. No se registran cuerpos de petición.

### 4.3 Listas blancas de la reserva

**¿Qué es una lista blanca?** Es la lista de valores que el servidor acepta como válidos: se
acepta solo lo que está expresamente en ella y todo lo demás se rechaza. Es lo contrario de
una lista negra (prohibir lo que se sabe que es malo).

**¿Por qué hace falta?** El formulario del navegador ofrece desplegables con estas opciones,
pero cualquiera puede enviar a `POST /api/reserva` un JSON modificado a mano (por ejemplo, un
médico inventado o un `<script>`). El servidor no se fía de lo recibido: compara los valores con
estas tablas y, si no coinciden, responde 400 sin enviar correos ni guardar nada. Además exige
coherencia entre campos: el médico tiene que pertenecer a la especialidad indicada y los
nombres enviados tienen que coincidir exactamente con los canónicos de la tabla (así no se
puede mandar "Cardiología" con un médico de Dermatología).

Fuente de verdad actual: el `<select id="medico">` de `web/reservaOnline.html`. Si cambia el
formulario, se actualiza esta tabla y las listas del workflow en la misma rama.

Especialidades (21):

| `especialidad` (slug) | `especialidad_nombre` |
|---|---|
| `alergologia` | Alergología |
| `cardiologia` | Cardiología |
| `clinica-del-dolor` | Clínica del dolor |
| `cirugia` | Cirugía |
| `vascular-y-angiologia` | Vascular y Angiología |
| `dermatologia` | Dermatología |
| `digestivo` | Digestivo |
| `endocrinologia` | Endocrinología |
| `ginecologia` | Ginecología |
| `medicina-general` | Medicina general |
| `medicina-estetica` | Medicina estética |
| `neumologia` | Neumología |
| `neurologia` | Neurología |
| `oftalmologia` | Oftalmología |
| `otorrinolaringologia` | Otorrinolaringología |
| `pediatria` | Pediatría |
| `podologia` | Podología |
| `psicologia` | Psicología |
| `reumatologia` | Reumatología |
| `traumatologia` | Traumatología |
| `urologia` | Urología |

Médicos (50) y especialidad a la que pertenecen:

| Especialidad | `medico` → `medico_nombre` |
|---|---|
| `alergologia` | `alergologia-garcia` → Dr. García; `alergologia-rodriguez` → Dra. Rodríguez |
| `cardiologia` | `cardiologia-fernandez` → Dra. Fernández; `cardiologia-gonzalez` → Dr. González; `cardiologia-romero` → Dr. Romero; `cardiologia-alonso` → Dra. Alonso |
| `clinica-del-dolor` | `clinica-del-dolor-lopez` → Dr. López; `clinica-del-dolor-martinez` → Dra. Martínez; `clinica-del-dolor-falco` → Dra. Falcó |
| `cirugia` | `cirugia-house` → Dr. House; `cirugia-de-la-rosa` → Dra. De la Rosa |
| `vascular-y-angiologia` | `vascular-y-angiologia-dominguez` → Dra. Domínguez; `vascular-y-angiologia-benavides` → Dr. Benavides |
| `dermatologia` | `dermatologia-castro` → Dr. Castro; `dermatologia-contreras` → Dra. Contreras; `dermatologia-cervantes` → Dra. Cervantes |
| `digestivo` | `digestivo-jauregui` → Dra. Jáuregui; `digestivo-haro` → Dra. Haro |
| `endocrinologia` | `endocrinologia-baker` → Dr. Baker; `endocrinologia-otero` → Dra. Otero |
| `ginecologia` | `ginecologia-martin` → Dra. Martín; `ginecologia-varela` → Dr. Varela; `ginecologia-blanco` → Dra. Blanco |
| `medicina-general` | `medicina-general-sevilla` → Dr. Sevilla; `medicina-general-alcantara` → Dra. Alcántara; `medicina-general-medina` → Dr. Medina |
| `medicina-estetica` | `medicina-estetica-etayo` → Dr. Etayo; `medicina-estetica-herraez` → Dra. Herráez |
| `neumologia` | `neumologia-alaue` → Dr. Alaue; `neumologia-herraez` → Dra. Herráez |
| `neurologia` | `neurologia-perez` → Dr. Pérez; `neurologia-reverte` → Dra. Reverte |
| `oftalmologia` | `oftalmologia-barraquer` → Dr. Barraquer; `oftalmologia-almeida` → Dra. Almeida |
| `otorrinolaringologia` | `otorrinolaringologia-pegaso` → Dra. Pegaso; `otorrinolaringologia-sanchez-sintra` → Dr. Sánchez-Sintra |
| `pediatria` | `pediatria-perez` → Dr. Pérez; `pediatria-iniguez` → Dra. Iñíguez |
| `podologia` | `podologia-berganza` → Dra. Berganza; `podologia-simon` → Dr. Simón |
| `psicologia` | `psicologia-sosa` → Dra. Sosa; `psicologia-freud` → Dr. Freud; `psicologia-robledo` → Dra. Robledo |
| `reumatologia` | `reumatologia-haddad` → Dr. Haddad; `reumatologia-rojo` → Dra. Rojo |
| `traumatologia` | `traumatologia-ahued` → Dra. Ahued; `traumatologia-urrutia` → Dr. Urrutia; `traumatologia-exposito` → Dr. Expósito |
| `urologia` | `urologia-abatino` → Dr. Abatino; `urologia-escudero` → Dr. Escudero |

Valores cerrados:

- `beneficiario`: `solicitante` | `menor`.
- `franjas`: subconjunto no vacío y sin repetidos de `manana` | `tarde`.

### 4.4 Validación en servidor (nodo(s) Code de n8n)

Todas las reglas se aplican en n8n; la validación del navegador es solo comodidad.

| Campo | Regla en servidor |
|---|---|
| Cuerpo | Debe ser un objeto JSON (no array, no `null`). Si no se puede interpretar → 400. Los campos desconocidos se ignoran (no se usan). |
| `website` | Si es una cadena no vacía tras `trim` → flujo honeypot (sección 3.1). Si no es cadena, se trata como error de validación. |
| `nombre`, `apellidos` | Cadena obligatoria; `trim`; longitud 2–60; solo letras Unicode (con tildes y `ñ`), espacios, apóstrofo, guion y punto; debe empezar por letra. Rechaza dígitos, `<`, `>`, `&`, etc. |
| `telefono` | Cadena obligatoria; `trim`; longitud 9–20; solo `[0-9 +.()\-]`; contando solo dígitos debe tener entre 9 y 15. |
| `email` | Cadena obligatoria; `trim`; máximo 120; formato `usuario@dominio.ext` sin espacios ni caracteres de control; una sola `@`. |
| `beneficiario` | Exactamente `solicitante` o `menor`. |
| `especialidad` + `especialidad_nombre` | Ambos obligatorios; `especialidad` debe existir en la tabla 4.3 y `especialidad_nombre` debe coincidir exactamente con su nombre canónico. |
| `medico` + `medico_nombre` | Ambos obligatorios; `medico` debe existir en la tabla 4.3, pertenecer a la `especialidad` recibida y `medico_nombre` debe coincidir exactamente con el nombre canónico. |
| `fecha` | Cadena `YYYY-MM-DD` que exista en el calendario; hoy o posterior y como máximo un año desde hoy (zona `Europe/Madrid`). |
| `franjas` | Array no vacío, sin repetidos, con elementos de `{manana, tarde}`. |
| `mensaje` | Opcional; si falta o es `null` → `""`; si no es cadena → 400; `trim`; máximo 500 caracteres; se permiten saltos de línea y tabuladores, no otros caracteres de control. |
| `privacidad` | Booleano `true` exacto. |

- Si falla cualquier regla (excepto el honeypot) → **400** `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`.
- Los rechazos se registran en el log de n8n sin valores: solo nombres de los campos que
  fallaron y un identificador corto de petición, nunca el contenido.
- **Cómo se registra (implementado en la #5)**: en los nodos Code de n8n 3.7.6 no existe
  `this.logger`, `require` está bloqueado y `console.warn` no sale al log del contenedor; con
  `CODE_ENABLE_STDOUT=true` sí sale `console.log`. Por eso se usan estas líneas (que además
  salen con la marca `[reserva]` y un prefijo de nivel para poder filtrarlas):
  - `[reserva] INFO solicitud validada {"peticion":"..."}` (nodo `Validar solicitud`).
  - `[reserva] INFO solicitud preparada {"peticion":"...","codigo":"SV-XXXXXX"}` (nodo `Preparar reserva`).
  - `[reserva] WARN solicitud rechazada {"peticion":"...","campos":["..."]}` (solo nombres de campos).
  - `[reserva] WARN intento honeypot {"peticion":"..."}`.
  Nunca se escriben valores del formulario (nombre, apellidos, email, teléfono, mensaje ni
  el contenido de `website`). El identificador `peticion` lo genera el nodo `Validar
  solicitud` y viaja por el flujo, pero no se devuelve en la respuesta al navegador.
- **Código de referencia**: `SV-` + 6 caracteres aleatorios de un alfabeto sin ambigüedad
  (`ABCDEFGHJKMNPQRSTUVWXYZ23456789`). El nodo `Crypto aleatorio` genera 64 caracteres hex
  aleatorios y `Preparar reserva` deriva el código con muestreo por rechazo (de cada byte hex
  se aceptan 0–247, porque 248 = 8 × 31, y se toma `byte % 31`). Si el código ya existe en el
  CSV, sigue con los bytes siguientes; si no cabe ningún candidato único en esos 64 hex, el
  nodo falla y se responde 502 (nunca se reutiliza un código existente).

### 4.5 Correos (SMTP de Mailpit)

| Correo | Para | Asunto | Contenido |
|---|---|---|---|
| Acuse | `email` del formulario | `Hemos recibido tu solicitud de cita — SV-XXXXXX` | Saludo con el nombre, resumen de la solicitud (especialidad, médico, fecha a partir de la cual, franjas), código de referencia y aviso claro: **es un acuse de solicitud, no una cita confirmada**; recepción contactará para confirmar. Recordatorio de que Mutua SafeVita es ficticia y el correo es de una demo. |
| Aviso interno | `recepcion@mutuasafevita.es` | `Nueva solicitud de cita — SV-XXXXXX` | Datos completos necesarios para contactar: nombre y apellidos, teléfono, email, beneficiario, especialidad, médico, fecha, franjas y mensaje, más el código. |

- Remitente: `Mutua SafeVita <citas@mutuasafevita.es>`; `Reply-To: Safevita.info@mutuasafevita.es`.
- Se envían versión de texto plano y HTML. En HTML, **todos** los valores que provienen del
  formulario se escapan (`&`, `<`, `>`, `"`, `'`); no se inserta HTML sin escapar en ningún
  caso.
- Transporte local: Mailpit (`mailpit:1025`, sin autenticación ni TLS). Si algún día se
  publica se usaría un SMTP real con credenciales guardadas en n8n (no en el repo); no está
  previsto.
- Si falla cualquiera de los dos envíos → **502** con el mensaje genérico de error; no se
  responde éxito. En el informe F2 se documenta esta limitación (no hay transacción con el CSV).
- **Comprobado en la #5**: los nodos `Enviar acuse`, `Enviar aviso interno`, `Preparar
  escritura CSV` y `Escribir CSV` tienen `onError: continueErrorOutput` hacia `Responder 502`.
  - Mailpit parado (falla el acuse): 502 JSON genérico, sin correos y sin fila nueva en el CSV.
  - CSV en solo lectura (falla la escritura después de los correos): 502 JSON genérico y sin
    fila nueva en el CSV, pero los dos correos ya se habían enviado (no hay transacción; no se
    puede deshacer un correo enviado). Queda anotado para el informe de la #6.

### 4.6 Workflow de n8n y credenciales

- **Nodos (15, implementados en la #5)**:
  - `Webhook reserva` (`POST /webhook/reserva`, Header Auth, `responseMode: responseNode`) →
    `Validar solicitud` (Code) → `¿Es válida?` (IF) → `¿Es honeypot?` (IF).
  - Rama válida: `Crypto aleatorio` → `Leer CSV` → `Preparar reserva` (Code) → `Enviar acuse`
    → `Enviar aviso interno` → `Preparar escritura CSV` (Code) → `Escribir CSV` →
    `Responder OK` (200).
  - Rama honeypot: `Responder honeypot` (200 genérico sin código). Rama inválida:
    `Responder 400` (400 de validación).
  - `Crypto aleatorio`, `Preparar reserva`, `Enviar acuse`, `Enviar aviso interno`, `Preparar
    escritura CSV` y `Escribir CSV` tienen `onError: continueErrorOutput` hacia `Responder 502`
    (502 genérico). `Leer CSV` usa `continueRegularOutput`: si el CSV no existe, devuelve un
    error que `Preparar reserva` interpreta como "CSV vacío" y lo crea con cabecera.
  - `Escribir CSV` escribe el CSV completo que prepara `Preparar reserva` (las filas leídas más
    la nueva, enmascarada) en `/home/node/.n8n/safevita/reservas.csv`.
- El webhook de producción (`/webhook/reserva`) es el único que se usa a través de Nginx; los
  webhooks de prueba (`/webhook-test/...`) no se exponen.
- Credenciales creadas a mano en la interfaz de n8n y guardadas cifradas en `n8n_data`:
  - *Header Auth* `SafeVita - Reserva X-Api-Key`: nombre `X-Api-Key`, valor igual a
    `API_KEY_RESERVA`. Asignada a `Webhook reserva`.
  - *SMTP* `SafeVita - Mailpit local`: host `mailpit`, puerto `1025`, sin usuario ni contraseña
    (solo local). Asignada a `Enviar acuse` y `Enviar aviso interno`.
- El JSON exportado `n8n-workflows/reserva-cita.json` **no incluye** valores de credenciales,
  claves, tokens ni contraseñas: se quitan de cada nodo `credentials` (referencias e ids) y
  `webhookId`, y solo se conservan `name`, `nodes`, `pinData`, `connections`, `active: false`
  y `settings`. El README explica cómo reasignar las credenciales. La importación se probó en
  una instalación limpia de `n8nio/n8n:3.7.6` con `n8n import:workflow --input=...`
  (`Successfully imported 1 workflow`).
- Los datos de ejecución no se guardan ni en éxito (`EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`) ni
  con errores (`EXECUTIONS_DATA_SAVE_ON_ERROR=none`). Comprobado en la #5 que un fallo de
  escritura del CSV guardaba en `execution_data` el nombre y el email recibidos; con `none` ya
  no se guarda ninguna ejecución.
- **Ejecuciones en n8n 3.7.6 (corregido en la #6)**: con la poda activada
  (`EXECUTIONS_DATA_PRUNE=true`), una ejecución no guardada se marca como borrada
  (`deletedAt`) pero sus datos (incluida PII) siguen en `execution_data` hasta la siguiente
  poda periódica. Tras los fallos controlados aparecieron las ejecuciones 368 y 369 con
  nombre, apellidos, teléfono, email y mensaje ficticios completos. Por eso se pone
  `EXECUTIONS_DATA_PRUNE=false`: así n8n llama a `deleteInFlightExecution` y borra físicamente
  la ejecución en cuanto termina. Comprobado con `execution_entity`/`execution_data` en
  `(0,0)` tras los fallos (Mailpit parado y CSV en solo lectura) y tras una reserva válida
  (rotación). Residual: mientras la ejecución está en curso existe una fila temporal en la
  base interna de n8n; las ejecuciones manuales del editor sí se guardan y, al no haber poda,
  no se borran solas (ver informe F2, sección 4).
- Enmascarado (para CSV y logs):
  - Email: primera letra del usuario + `***@` + dominio (ej.: `a***@ejemplo.com`).
  - Teléfono: últimos 3 dígitos, el resto como `*` (ej.: `******098` para 9 dígitos).
  - Mensaje: `[omitido: N caracteres]` (no se guarda el texto; si está vacío, celda vacía).
  - Nombre y apellidos: no se guardan ni se registran en CSV/logs.

### 4.7 Comportamiento del frontend con estas respuestas

No requiere cambios en `web/js/app.js` (spec 01):

- Éxito con `ok: true`: muestra `mensaje`, enseña `codigo` si viene, limpia el formulario y
  restaura la fecha mínima. Con el honeypot, al no venir `codigo`, oculta la línea del código.
- Error HTTP (400, 413, 415, 429, 502…) o `ok !== true`: muestra `mensaje` (o uno genérico si
  no hay JSON) y añade el correo de contacto. Por eso los mensajes del servidor no deben
  incluir ya el correo de contacto.

## 5. Contrato de datos

### 5.1 `POST /api/reserva` — petición

Cabeceras del navegador: `Content-Type: application/json`, `Accept: application/json`. Sin
cookies.

```json
{
  "nombre": "Ana María",
  "apellidos": "Fernández Martínez",
  "telefono": "654 321 098",
  "email": "ana.fernandez@ejemplo.com",
  "beneficiario": "solicitante",
  "especialidad": "cardiologia",
  "especialidad_nombre": "Cardiología",
  "medico": "cardiologia-fernandez",
  "medico_nombre": "Dra. Fernández",
  "fecha": "2026-12-23",
  "franjas": ["manana"],
  "mensaje": "",
  "privacidad": true,
  "website": ""
}
```

Los nombres y valores son exactamente los que construye `datosReserva()` en `web/js/app.js`.
Los datos del ejemplo son ficticios.

### 5.2 Respuestas

Todas las respuestas son JSON UTF-8 con `Content-Type: application/json; charset=utf-8`.

| Caso | HTTP | Cuerpo | Cabeceras extra |
|---|---|---|---|
| Reserva válida | 200 | `{ "ok": true, "codigo": "SV-7K2M9Q", "mensaje": "Hemos recibido tu solicitud. Recepción te contactará para confirmar día y hora." }` | — |
| Honeypot relleno | 200 | `{ "ok": true, "mensaje": "Hemos recibido tu solicitud." }` (sin `codigo`) | — |
| Validación fallida | 400 | `{ "ok": false, "mensaje": "Revisa los datos del formulario." }` | — |
| Ruta `/api/...` desconocida | 404 | `{ "ok": false, "mensaje": "Recurso no encontrado." }` | — |
| Método distinto de POST | 405 | `{ "ok": false, "mensaje": "Método no permitido." }` | `Allow: POST` |
| Cuerpo demasiado grande (> 16 kB) | 413 | `{ "ok": false, "mensaje": "La solicitud es demasiado grande." }` | — |
| `Content-Type` no JSON | 415 | `{ "ok": false, "mensaje": "El formato de la solicitud no es válido." }` | — |
| Límite de peticiones superado | 429 | `{ "ok": false, "mensaje": "Demasiadas solicitudes. Espera un momento e inténtalo de nuevo." }` | `Retry-After: 60` |
| Fallo de n8n, SMTP o timeout | 502 | `{ "ok": false, "mensaje": "No hemos podido tramitar tu solicitud. Inténtalo de nuevo más tarde." }` | — |

- Ninguna respuesta incluye trazas, nombres de nodos, valores de `.env` ni detalles de n8n.
- Nunca se emite `Access-Control-Allow-*`.
- Códigos 404, 405, 413, 415, 429 y 502 los genera Nginx; 200, 400 y 502 de error interno de
  n8n los genera el workflow. Nginx convierte los errores del proxy (401, 403, 404, 500, 502,
  503, 504) en su 502 genérico, y el 400/422 del proxy en el 400 de validación.
- **Acceso directo al puerto de administración de n8n (127.0.0.1:5678, solo local)**: el
  webhook exige `X-Api-Key`; sin ella o con una incorrecta responde 403 en texto plano
  (`Authorization data is wrong!`), y si el cuerpo no es JSON válido responde 422 con un JSON
  propio de n8n antes de ejecutar el workflow. Nginx nunca deja pasar ese 403 (sobrescribe la
  cabecera con la clave correcta) y convierte el 422 en el 400 de la tabla. El navegador nunca
  habla con el puerto 5678.

## 6. Criterios de aceptación

> Los criterios se marcan `[x]` solo cuando se implementan y se prueban en las issues #3–#6.
> En cada PR solo se marca lo ejecutado y anotado; lo que no se pruebe se deja pendiente.

### 6.1 Docker Compose y configuración (issue #3)

- [x] `docker compose config` es válido y no hay variables sin definir.
- [x] `docker compose up -d` levanta `nginx`, `n8n` y `mailpit`, y los tres quedan saludables.
- [x] Las imágenes están fijadas por versión (no `latest`): `nginx:1.30.9-alpine` como base de
  `nginx/Dockerfile`, `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`.
- [x] `http://127.0.0.1:8080/` sirve `web/index.html` y los puertos de n8n y Mailpit solo
  escuchan en `127.0.0.1`.
- [x] Mailpit captura un correo de prueba enviado desde el contenedor de n8n (SMTP a
  `mailpit:1025` por la red interna; el flujo de n8n con nodos Send Email llega en la #5).
- [x] `.env` existe en local, está ignorado por git y no aparece en `git status`; solo se
  versiona `.env.example` con marcadores.
- [x] `n8n_data` persiste entre reinicios y el CSV de prueba se crea en
  `/home/node/.n8n/safevita/reservas.csv` (nunca dentro de `web/`).
  *Comprobado en la #5: si el CSV no existe, la primera reserva válida lo crea con cabecera y
  una fila enmascarada (se apartó el CSV, se lanzó una reserva por Nginx y se restauró el
  original); tras `docker compose down` + `up -d` conserva las mismas filas (14 en el momento
  de la prueba) y Mailpit sus 8 mensajes; `web/` no contiene el CSV.*

### 6.2 Nginx (issue #4)

- [x] La web carga con la CSP activa sin errores en consola (incluido el diálogo y los dos
  formularios) y `.webp` se sirve como `image/webp`.
- [x] `curl -I http://127.0.0.1:8080/` muestra CSP, `X-Content-Type-Options`,
  `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP y CORP, sin `Server` con
  versión.
- [x] `/.env`, `/.git/config`, `/legacy/indexMutuaB.html`, `/specs/00-seguridad.md`,
  `/docs/ai-log.md`, `/webhook/reserva`, `/rest/`, `/n8n/`, `/metrics` → 404/403.
- [x] Con `Origin: https://ejemplo.com` no aparece ninguna cabecera `Access-Control-Allow-*`.
- [x] `OPTIONS`, `GET`, `PUT` y `DELETE` a `/api/reserva` → 405 JSON con `Allow: POST`.
- [x] `POST` con `Content-Type: text/plain` → 415 JSON.
- [x] `POST` a `/api/reserva` de más de 16 kB → 413 JSON.
- [x] Una ráfaga de peticiones a `/api/reserva` recibe 429 con `Retry-After: 60` tras pasar
  como máximo 4; el resto de la web sigue respondiendo.
- [x] Una cabecera `X-Api-Key: falsa` enviada por el cliente se sobrescribe: n8n ve la clave
  correcta y responde según el cuerpo (400 si es inválido), no 403.
  *Comprobado en la #5: con `X-Api-Key: falsa` y cuerpo `{}` → 400 JSON de validación; con
  `X-Api-Key: falsa` y cuerpo válido → 200 con código `SV-...`, fila nueva en el CSV y dos
  correos en Mailpit (si n8n hubiera recibido la clave falsa habría respondido 403 → 502).*
- [x] `/api/otra` y `/api/reserva/` → 404 JSON.
- [x] Logs de Nginx sin query string, sin cuerpos y sin datos personales.

### 6.3 Workflow n8n y correos (issue #5)

- [x] Petición válida directa al webhook (con `X-Api-Key` correcta) → 200
  `{ "ok": true, "codigo": "SV-...", "mensaje": "..." }` y código con el formato acordado.
- [x] Petición válida a través de Nginx → igual, y Mailpit muestra el acuse al paciente y el
  aviso interno, con los datos correctos y el aviso de que no es cita confirmada.
- [x] El CSV tiene una fila nueva con las columnas acordadas, sin nombre ni apellidos, y con
  email, teléfono y mensaje enmascarados.
- [x] Webhook directo sin `X-Api-Key` o con una incorrecta → 403 (n8n rechaza la credencial).
- [x] Cuerpo no JSON, `null`, array o vacío → 400 `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`.
  *A través de Nginx, incluido JSON mal formado o texto plano → 400 (ver 4.2). En acceso
  directo al puerto 5678, `null`, array y vacío dan 400, pero JSON mal formado da 422 de n8n
  antes del workflow (documentado en 5.2).*
- [x] `nombre` o `apellidos` vacíos, de 1 carácter, con dígitos o con `<script>` → 400.
- [x] `telefono` con letras, menos de 9 dígitos o más de 15 dígitos → 400.
- [x] `email` sin `@`, con espacios o de más de 120 caracteres → 400.
- [x] `beneficiario` distinto de `solicitante`/`menor` → 400.
- [x] `especialidad` o `medico` fuera de la tabla 4.3, o `medico` de otra especialidad, o
  nombres que no coinciden con el canónico → 400.
- [x] `fecha` de ayer, `2026-02-30` o dentro de más de un año → 400; la fecha de hoy → 200.
- [x] `franjas` vacío, con repetidos o con un valor desconocido → 400.
- [x] `mensaje` de más de 500 caracteres o con tipo incorrecto → 400; `mensaje` vacío u
  omitido → 200.
- [x] `privacidad` `false`, `"true"` o ausente → 400.
- [x] `website` relleno → 200 genérico sin `codigo`, sin correos en Mailpit, sin fila nueva en
  el CSV y con un registro `warn` en el log de n8n sin datos personales.
- [x] `mensaje` con `<script>alert(1)</script>` → 200; en el HTML del aviso interno aparece
  escapado y no se ejecuta; en el CSV solo figura `[omitido: N caracteres]`.
  *El HTML del aviso se comprobó en Mailpit: contiene `&lt;script&gt;alert(1)&lt;/script&gt;`
  y ninguna etiqueta `<script` cruda; el CSV contiene `[omitido: N caracteres]`.*
- [x] Los correos de una solicitud válida no contienen HTML sin escapar de los campos del
  formulario.
  *Comprobado con apóstrofo (`&#39;`), comillas (`&quot;`), `&` (`&amp;`), `<`/`>` y un campo
  desconocido con `<b>` que no aparece en ningún correo.*
- [x] El log de n8n de una solicitud válida no contiene email, teléfono ni mensaje completos.
- [x] `n8n-workflows/reserva-cita.json` no contiene secretos ni valores de credenciales y el
  workflow se puede importar en otra instalación siguiendo el README.
  *Export comprobado sin ids ni referencias de credenciales, sin valores de `.env` ni
  contraseñas; importado en una instalación limpia de `n8nio/n8n:3.7.6` con
  `n8n import:workflow --input=...` → `Successfully imported 1 workflow`.*
- [x] JSON mal formado o cuerpo no JSON a través de Nginx → 400 JSON
  `{ "ok": false, "mensaje": "Revisa los datos del formulario." }` (sin detalles de n8n).
- [x] Si falla el envío de un correo o la escritura del CSV → 502 JSON genérico y ninguna fila
  nueva en el CSV. *Probado parando Mailpit (fallo del acuse: 0 correos, 0 filas) y con el CSV
  en solo lectura (fallo tras los correos: 2 correos enviados, 0 filas, 502; sin transacción).*
- [x] Las ejecuciones no se guardan ni en éxito ni con error: tras un fallo de SMTP o de
  escritura del CSV no queda ninguna ejecución nueva en la base de n8n ni datos personales en
  `execution_data` (`EXECUTIONS_DATA_SAVE_ON_SUCCESS=none` y `EXECUTIONS_DATA_SAVE_ON_ERROR=none`).

*En la #5 se ejecutó una batería de 90 comprobaciones sobre el workflow activo (90 OK, 0
fallos): peticiones válidas directas y por Nginx, CSV, correos en Mailpit, 33 casos inválidos
directos (más `null`, array, vacío y JSON mal formado), auth directa, casos por Nginx y
honeypot, y revisión de logs sin PII ni secretos.
Las pruebas manuales están en `scripts/prueba_reserva.sh` (modos `test`, `produccion` y `web`).*

### 6.4 Pruebas globales e informe (issue #6)

- [x] Se ejecutan y anotan todas las pruebas anteriores y las de la tabla de
  `specs/00-seguridad.md` aplicables a la fase 2.
  *Baterías: HTTP 76/0, validación directa 109/0, éxito/XSS 46/0, fallos controlados 16/0,
  rotación 17/0 y estáticas/secretos 24/0; resumen y comandos en el informe F2.*
- [x] Prueba de extremo a extremo en navegador: rellenar la reserva en `web/reservaOnline.html`
  a través de Nginx → alerta de éxito accesible con el código visible, formulario limpio, dos
  correos en Mailpit y fila enmascarada en el CSV.
  *Hecha el 28-dic-2026 con Edge real: código `SV-PNSDGS`, `#reserva-exito` con
  `role="status"`, foco y código visible, formulario limpio, CSV 25→26, Mailpit 30→32, CSP
  única, sin CORS, sin `X-Api-Key` en cabeceras del navegador y consola vacía.*
- [x] Un error del servidor (por ejemplo 400 forzado con `curl` o enviando un valor fuera de
  lista) se muestra en la alerta de error de la web sin detalles internos.
  *Forzado en el navegador con una opción falsa añadida solo en el DOM: 400 JSON,
  `#reserva-error` con `role="alert"`, foco, texto exacto con el correo de contacto, sin
  detalles internos, éxito oculto y formulario conservado; CSV y Mailpit sin cambios.*
- [x] `docs/informe-seguridad-fase-2.md` creado con resultados reales, fallos encontrados y
  corregidos, riesgos abiertos y pendientes.
- [x] La tabla de los 27 requisitos de `specs/00-seguridad.md` actualizada solo con lo probado.
- [x] Procedimiento de rotación de `API_KEY_RESERVA` probado y anotado (cambiar en `.env` y
  en n8n, reiniciar, comprobar que la clave antigua deja de servir).
  *Probado el 29-dic-2026: clave antigua directa → 403; reserva por Nginx con la nueva → 200
  (`SV-379TXS`), CSV 26→27, Mailpit 36→38 y ejecuciones `(0,0)→(0,0)`.*
- [x] Sin secretos ni datos personales reales en capturas, informes, commits o JSON exportados.
  *Comprobado con búsqueda propia e historial git; no se han hecho capturas y todos los datos
  de prueba son ficticios; `gitleaks` se pasó en la revisión final (issue #10): 0 hallazgos
  tras justificar los falsos positivos de `.env.example` en `.gitleaksignore`.*

## 7. Fuera de alcance

- Cambios de frontend, de la spec 01 o de `legacy/`.
- Automatización de empleo y CV (spec 03) y su clave `X-Api-Key`, que se concretará allí.
- Despliegue en producción real: proveedor, dominio, HTTPS, redirección 301, HSTS, correo
  real, secretos de producción y acceso restringido al editor de n8n fuera de localhost. No
  previsto; la revisión final de seguridad se hace en local (issue #10).
- Base de datos, colas, transacciones, antivirus de correo, autenticación de pacientes,
  confirmación automática de citas, consulta o cancelación por código y encuesta.
- Garantizar simultaneidad en la escritura del CSV (limitación aceptada y documentada).
- Cumplimiento legal real (RGPD, ENS, ISO 27001): la política de privacidad es una demo.
