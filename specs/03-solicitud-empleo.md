# Spec 03 — Solicitud de empleo con CV (fase 3)

- **Estado**: aprobada (PR #31). Implementación de Nginx/Compose y workflow de la issue #8
  hecha y probada en local (PR #32 mergeada, squash `5d2ceba`), pruebas de fase 3 e informe
  de la issue #9 hechos y probados en local (PR #33 mergeada, squash `a848eac`) y revisión
  final de seguridad en local hecha (issue #10). Sin despliegue en producción previsto
- **Fase**: 3
- **Depende de**: [`00-seguridad.md`](00-seguridad.md), [`01-ui-ux.md`](01-ui-ux.md) y
  [`02-reserva-cita.md`](02-reserva-cita.md)
- **Issues relacionadas**: #7 (esta spec), #8 (Nginx/Compose y workflow n8n de empleo),
  #9 (pruebas de fase 3 e informe), #10 (revisión final de seguridad en local)

## 1. Objetivo

Definir, antes de programar, cómo funciona la **solicitud de empleo con CV** de Mutua
SafeVita: el contrato `multipart/form-data` de `POST /api/empleo` que ya envía el frontend,
la configuración de Nginx y Docker Compose, las validaciones de campos y del archivo en
servidor, el manejo seguro del CV, las respuestas HTTP, los correos (acuse al candidato y
aviso interno a RRHH) y el registro enmascarado.

Para quién: personas que rellenan el formulario "Trabaja con nosotros" de la web ficticia y
el autor, que quiere demostrar con pruebas cada afirmación de seguridad.

> La implementación se reparte en las issues #8 y #9. Los criterios de la sección 6 solo se
> marcan `[x]` cuando se han probado de verdad: en la #8 se probaron y marcaron los de 6.1,
> 6.2 y 6.3, y en la #9 se repitieron esas pruebas y se marcaron los de 6.4 (E2E real,
> informe y actualización de `specs/00-seguridad.md`).

## 2. Contexto y alcance

### Incluido en la fase 3

- Contrato `POST /api/empleo` coherente con `web/js/app.js` y `web/solicitudTrabajo.html`
  (sin cambios en `web/`).
- Validación en servidor de todos los campos, listas blancas de puestos, `privacidad`,
  honeypot `website` y validación estricta del CV (extensión, MIME declarado, firma mágica,
  entradas mínimas del DOCX, tamaño máximo y nombre).
- Cambios de Nginx y Compose: nueva clave `API_KEY_EMPLEO`, `location = /api/empleo` con
  `client_max_body_size 6m` y `client_body_buffer_size 6m` solo ahí, límite de peticiones
  propio y proxy al webhook de empleo.
- Gestión del CV: el workflow lo procesa en memoria y nunca lo guarda en `web/` ni de forma
  permanente en `n8n_data` (n8n lo escribe de forma temporal en su `storage` y en `/tmp` y lo
  borra al terminar; ver 4.7); solo se adjunta al aviso interno de RRHH con un nombre
  generado.
- Workflow de n8n (se implementa en la #8 y se exporta sin credenciales a
  `n8n-workflows/solicitud-empleo.json`), con código de referencia, correos, registro CSV
  enmascarado y respuestas JSON.
- Pruebas negativas y de éxito de la fase 3 e informe en `docs/informe-seguridad-fase-3.md`
  (issue #9).

### Fuera de alcance de la fase 3

- Implementar el workflow o tocar Nginx, Compose o `.env.example` en la issue #7: esta issue
  solo redacta la spec. La implementación va en la #8 (los cambios de Nginx/Compose pueden ir
  en la #8 o en una issue propia si el autor lo decide al revisar).
- Cambios de diseño o comportamiento en `web/` o en [`01-ui-ux.md`](01-ui-ux.md); el contrato
  actual ya sirve para esta fase. Un bug del frontend sería otra issue.
- Antivirus real, sandbox o análisis de malware del CV; validación completa de PDF, DOC o
  DOCX; extracción de texto del CV.
- Base de datos, almacenamiento de candidaturas, ATS, gestión de procesos, entrevistas o
  respuestas de selección; cola de correo o garantía de transaccionalidad perfecta.
- Despliegue en producción real (proveedor, dominio, HTTPS/HSTS real, SMTP real, secretos):
  no previsto. La revisión final de seguridad se hace en local (issue #10).

## 3. Requisitos

### 3.1 Funcionales

- **Solicitud**: el frontend envía `POST /api/empleo` como `multipart/form-data` con los
  campos de la sección 5.1. El sistema valida primero el honeypot; si pasa, valida y procesa
  el CV y los campos; si todo es válido, genera un código de referencia `EMP-XXXXXX`, envía
  primero el aviso interno a RRHH con el CV adjunto, después el acuse al candidato sin
  adjunto, guarda una fila enmascarada en el CSV y responde con JSON de éxito.
- **Acuse de candidatura**: el correo y el mensaje dejan claro que es un acuse de recibo de
  la candidatura, no una oferta, contratación ni respuesta de un proceso de selección.
- **Honeypot**: si `website` llega con cualquier valor no vacío tras `trim`, no se valida el
  resto, no se procesa el CV, no se envía ningún correo, no se escribe en el CSV y se
  responde `200` genérico **sin código** (`{ "ok": true, "mensaje": "Hemos recibido tu
  candidatura." }`), con un registro `WARN` en el log de n8n sin datos personales.
- **Privacidad**: en `multipart/form-data` no hay booleanos; el formulario envía
  `privacidad=acepto` cuando la casilla está marcada. El servidor exige que el campo llegue
  exactamente como `acepto` (equivale al `privacidad === true` de la reserva). Cualquier otro
  valor (incluido `true`), ausente o repetido → `400`.
- **Listas blancas**: `puestos` se valida contra los 14 valores de la sección 4.3 (al menos
  uno, sin repetidos); `franjas` contra `manana`/`tarde` (opcional, sin repetidos). Cualquier
  valor fuera de lista → `400`.
- **CV flexible**: se admiten PDF, DOC y DOCX reales; si un archivo legítimo cumple extensión,
  MIME, firma y tamaño, se adjunta y se procesa con normalidad.
- **Errores para la persona usuaria**: siempre JSON `{ "ok": false, "mensaje": "..." }` en
  español, claro, sin trazas, nombres de nodos, valores de `.env` ni detalles internos. El
  frontend añade el correo de contacto.
- **Correos**: dos correos por solicitud válida (sección 4.5), con el aviso a RRHH primero
  (lleva el CV adjunto) y el acuse después (sin adjunto). Si falla cualquiera de los dos o la
  escritura del CSV, se responde `502` con el mensaje genérico; no hay transacción.
- **Registro mínimo**: una fila por solicitud válida en
  `/home/node/.n8n/safevita/empleo.csv` (volumen `n8n_data`, fuera de `web/`), con los datos
  enmascarados de la sección 4.7. Nunca se guarda el CV ni el nombre original del archivo.
- **Idioma**: todo el texto visible, los correos y los errores van en español.

### 3.2 No funcionales y de seguridad (según la spec 00)

La tabla cubre los requisitos mínimos del issue #7 (6, 7, 8, 12, 13, 16, 18, 23 y 27) y los
heredados de la fase 2 que la fase 3 debe mantener. Describe cómo se cumple y dónde se prueba.
La #8 probó en local la parte de servidor (sección 6.1–6.3). La #9 repitió esas seis baterías
de servidor (685 comprobaciones, 0 fallos), hizo el E2E real de éxito y el error forzado 415
en navegador, redactó `docs/informe-seguridad-fase-3.md` y actualizó la tabla de 27 puntos de
`specs/00-seguridad.md` con lo probado (sección 6.4).

| Requisito de `00-seguridad.md` | Cómo se cumple en la fase 3 | Dónde se prueba |
|---|---|---|
| #2 Claves fuera del navegador | `web/` no cambia y sigue sin secretos; el navegador solo llama a `/api/empleo` (mismo origen). `API_KEY_EMPLEO` vive en `.env` (ignorado) y en una credencial Header Auth cifrada de n8n; no está en `web/`, en `nginx/` ni en la imagen. | `scripts/validar.py`, revisión del diff, búsqueda de secretos, `curl` con `X-Api-Key` falsa |
| #6 Validar en servidor | Nodo(s) Code de n8n con todas las reglas de la sección 4.4 (campos, listas blancas, `privacidad=acepto`, honeypot y CV). Nginx valida método, `Content-Type` multipart con boundary y tamaño total. | Casos de las secciones 6.1 y 6.2 |
| #7 XSS | CSP estricta de Nginx (se oculta la CSP propia de n8n); correos HTML con todos los valores del usuario escapados; el frontend usa `textContent`; nombre, apellidos y población rechazan `<` y `>`; el nombre original del CV se muestra escapado solo como texto. | `<script>` en `mensaje` (200, escapado) y en `nombre` (400); revisión del HTML en Mailpit y de la CSP en respuestas 200 |
| #8 Registrar y vigilar | Logs de Nginx sin query string, User-Agent ni cuerpos; logs de n8n `[empleo]` solo con `peticion`, campos fallidos y código de referencia, nunca valores ni nombre del archivo; honeypot deja `WARN`; CSV enmascarado; ejecuciones no guardadas (`EXECUTIONS_DATA_SAVE_ON_SUCCESS/ERROR=none` y `EXECUTIONS_DATA_PRUNE=false`). Sin SIEM: vigilancia manual de 400/413/415/429 y honeypot. | Revisión de `docker compose logs`, del CSV y de `execution_entity`/`execution_data` `(0,0)` |
| #9 Rutas de administración | Nginx solo proxifica `= /api/reserva` y `= /api/empleo`; el resto de `/api/` → 404 JSON; `/webhook/`, `/rest/`, `/n8n/`, `/metrics`, `/healthz` → 404. El editor sigue solo en `127.0.0.1:5678`. | `curl` a rutas internas y a `/api/empleo/`, `/api/otra` |
| #11 Variables de entorno | `.env` ignorado; `.env.example` documenta `API_KEY_EMPLEO` con marcador. Se mantienen las variables de n8n de la fase 2 (`N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, `N8N_RESTRICT_FILE_ACCESS_TO=/home/node/.n8n/safevita`, ejecuciones no guardadas, `CODE_ENABLE_STDOUT=true`). | `git status`, `docker compose config`, revisión |
| #12 Límite de peticiones | Zona propia `api_empleo`: `limit_req` 5r/m, burst 3, `nodelay` y `limit_conn` 10 por IP; `429` JSON con `Retry-After: 60`. No afecta al límite de `/api/reserva`. | Ráfaga de 6 POST a `/api/empleo`; `GET /` sigue 200 |
| #13 Restringir CORS | Ninguna cabecera `Access-Control-Allow-*` en `/api/empleo` (200, errores, honeypot y `OPTIONS`); `OPTIONS` → 405; se ocultan con `proxy_hide_header` las que añade n8n. | `curl -i -H "Origin: https://ejemplo.com"` en éxito, error y honeypot; `OPTIONS` |
| #14 Cabeceras de seguridad | Se heredan las de Nginx (CSP, `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP, CORP, `server_tokens off`); en los 200 de `/api/empleo` se oculta la CSP de n8n y no se añade HSTS en local. | `curl -I` y respuestas 200/errores |
| #16 CSRF / secreto Nginx–n8n | El navegador no conoce `X-Api-Key`; Nginx inyecta `API_KEY_EMPLEO` y sobrescribe cualquier `X-Api-Key` del cliente; n8n exige Header Auth con la credencial `SafeVita - Empleo X-Api-Key`. Mitigaciones adaptadas: mismo origen, CSP, honeypot, límite de peticiones y tamaño acotado. | Directo a n8n sin clave, con la de reserva o falsa → 403; por Nginx con `X-Api-Key: falsa` → no 403 (400/415/200 según cuerpo) |
| #18 Limitar tipo y tamaño de archivos | Extensión + MIME declarado + firma mágica + entradas mínimas del DOCX + tamaño ≤ 5 MiB + nombre original validado tras el saneado previo de n8n (sección 4.4.1). Nginx: `client_max_body_size 6m` y `client_body_buffer_size 6m` solo en `/api/empleo`. El CV nunca se guarda en `web/` ni en `n8n_data`, no se ejecuta y el adjunto usa nombre generado `CV-<32 hex>.<ext>`. | `.exe`, `.txt`, PDF falso, DOC falso, ZIP renombrado a `.docx`, DOCX sin entradas, MIME cruzado, 0 bytes, 5 MiB, 5,5 MiB, 6 MiB, nombres con ruta (`../`, `..\`, `carpeta/`) que n8n reduce a `cv.pdf`, nombres con `..`, control, no UTF-8 o >255 (400) y doble archivo; búsqueda del CV en `web/`, `n8n_data` y `storage`/`/tmp` |
| #20 Modo depuración | `N8N_LOG_LEVEL=info`, sin `NODE_ENV=development`, `server_tokens off`, errores genéricos sin trazas ni nombres de nodos, Mailpit solo en local. | Revisión de Compose y respuestas de error |
| #21 Dependencias | Se mantienen las imágenes fijadas por versión y n8n Community sin nodos de terceros; no se añaden librerías a `web/`. Dependabot y el escaneo local con Trivy se hicieron en la revisión final (issue #10); las PRs de versión de Dependabot se desactivaron al cerrar el proyecto (issue #41). | Revisión de Compose y del diff |
| #23 Buscar archivos expuestos | Solo `web/` se copia en la imagen de Nginx; `empleo.csv` vive en `n8n_data` y el CV no se escribe en disco. Bloqueo de dotfiles y `*.md`; `legacy/`, `specs/`, `docs/`, `nginx/`, `n8n-workflows/` y `.env` fuera de la raíz de Nginx. | `curl` a rutas internas; 0 CSV/PDF/CV en la imagen y en `web/`; revisión tras las pruebas |
| #24 Secretos en git | `API_KEY_EMPLEO` solo en `.env` local (ignorado) y en la credencial cifrada de n8n; `.env.example` lleva marcador; el JSON exportado no lleva credenciales. Revisión del diff y del historial; `gitleaks` se pasó en la revisión final (issue #10) sin hallazgos reales (4 falsos positivos de `.env.example` justificados en `.gitleaksignore`). | `git diff`, `git log -p`, búsqueda de secretos, revisión del JSON exportado |
| #25 Rotación de claves | Mismo procedimiento de la spec 00, sección 6, para `API_KEY_EMPLEO`: cambiar en `.env` y en la credencial Header Auth de n8n, reiniciar n8n, recrear Nginx; la clave antigua deja de valer y la nueva funciona por Nginx. | Rotación probada en la #8 y repetida en la #9 (32/0: antigua directa → 403, sin clave → 403, nueva directa con cuerpo inválido → 400, nueva por Nginx con `X-Api-Key: falsa` → 200, CSV +1, +2 correos, BD `(0,0)`, `storage` vacío, logs sin claves); detalle en el informe F3, sección 5 |
| #27 Probar protecciones e informe | Pruebas negativas y de éxito de la fase 3 anotadas en `docs/informe-seguridad-fase-3.md`; actualización de la tabla de 27 puntos en `specs/00-seguridad.md` solo con lo probado. | Issue #9, sección 6.4 e informe F3 |

## 4. Diseño

### 4.1 Arquitectura y Docker Compose

```
Navegador ──► http://127.0.0.1:8080 (solo localhost)
                │
                ▼
           Nginx (puerto 80 en la red de Compose)
           ├── /                 → web/ copiado en la imagen (/usr/share/nginx/html)
           ├── POST /api/reserva → http://n8n:5678/webhook/reserva (+ X-Api-Key)
           └── POST /api/empleo  → http://n8n:5678/webhook/empleo (+ X-Api-Key, 6 MiB)
                                      │
                                      ▼
                                    n8n ──► Mailpit (mailpit:1025)
                                     │       ├── aviso a RRHH con CV adjunto
                                     │       └── acuse al candidato sin adjunto
                                     └──► CSV enmascarado en n8n_data
                                          (/home/node/.n8n/safevita/empleo.csv)
                                          (el workflow no escribe el CV en disco;
                                          n8n lo escribe temporalmente y lo borra, ver 4.7)
```

No se añaden servicios, volúmenes ni redes en Compose: se reutilizan `nginx`, `n8n`,
`mailpit`, `n8n_data` y `mailpit_data` de la fase 2 (ver
[`02-reserva-cita.md`](02-reserva-cita.md), sección 4.1). Cambios concretos:

- **Nginx** (`docker-compose.yml`): recibe `API_KEY_EMPLEO` desde `.env` y amplía el filtro
  de `envsubst` para sustituir las dos claves. La imagen se reconstruye con
  `docker compose up -d --build nginx` tras cambiar la plantilla.
- **n8n**: sin variables nuevas. Se mantienen `N8N_RESTRICT_FILE_ACCESS_TO=/home/node/.n8n/safevita`
  (cubre `reservas.csv` y `empleo.csv`), `CODE_ENABLE_STDOUT=true`,
  `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`, `EXECUTIONS_DATA_SAVE_ON_ERROR=none` y
  `EXECUTIONS_DATA_PRUNE=false`. La credencial SMTP de Mailpit se reutiliza; la credencial
  Header Auth del webhook de empleo se crea a mano en n8n (sección 4.6).
- **Mailpit**: sin cambios. En local guarda los correos (y el adjunto del aviso a RRHH) en el
  volumen `mailpit_data`; se vacía al terminar las pruebas.

Variable nueva de `.env` (`.env.example` versionado con valor de ejemplo; el `.env` real
sigue ignorado por git):

| Variable | Uso | Ejemplo en `.env.example` |
|---|---|---|
| `API_KEY_EMPLEO` | Valor de `X-Api-Key` que Nginx inyecta hacia el webhook de empleo y que n8n exige | `cambia-por-una-clave-aleatoria-de-32-o-mas` |

- En `docker-compose.yml`, servicio `nginx`:
  `API_KEY_EMPLEO: ${API_KEY_EMPLEO:?Falta API_KEY_EMPLEO en .env}` y
  `NGINX_ENVSUBST_FILTER: "API_KEY_RESERVA|API_KEY_EMPLEO"`. Si el filtro no cubre las dos
  claves, `envsubst` no sustituiría una de ellas en la plantilla.
- La clave se genera con el mismo comando de la fase 2
  (`python -c "import secrets; print(secrets.token_urlsafe(32))"`), solo con letras, números,
  `-` y `_` (sin `$`, comillas ni espacios), y debe ser **distinta** de `API_KEY_RESERVA`.
- Nunca se imprime el valor de la clave. Al comprobar la plantilla generada por Nginx se
  comprueba solo que la cabecera `X-Api-Key` existe y que su valor no está vacío, sin mostrar
  el secreto.

### 4.2 Nginx

Se añade `location = /api/empleo` como única ruta nueva proxificada, con estas reglas:

- **Límite de peticiones propio**: `limit_req_zone $binary_remote_addr zone=api_empleo:10m rate=5r/m;`
  y `limit_conn_zone $binary_remote_addr zone=api_empleo_conn:10m;` (zonas distintas de las
  de reserva para que una ráfaga a empleo no afecte a la reserva). En la location:
  `limit_req zone=api_empleo burst=3 nodelay;` y `limit_conn api_empleo_conn 10;`. En una
  ráfaga pasan como máximo 4 peticiones y las siguientes reciben `429` JSON con
  `Retry-After: 60`. El resto de la web (`GET /`, `/api/reserva`) no se ve afectado.
- **Tamaño del cuerpo**: `client_max_body_size 6m;` y `client_body_buffer_size 6m;` **solo**
  en esta location (el límite global del servidor sigue en `1m` y `/api/reserva` en `16k`).
  6 MiB dejan margen sobre los 5 MiB del CV para las partes de texto y las cabeceras
  multipart. El buffer de 6m evita que Nginx escriba el cuerpo en un archivo temporal en
  disco; si aun así se usara `client_body_temp_path` (por ejemplo en un cuerpo mayor antes
  de responder 413), está fuera de `web/` y Nginx lo borra al terminar la petición.
- **Solo POST**: cualquier otro método (`GET`, `PUT`, `DELETE`, `OPTIONS`…) → `405` JSON
  `{ "ok": false, "mensaje": "Método no permitido." }` con `Allow: POST`.
- **Solo `multipart/form-data` con boundary**: `Content-Type` debe empezar por
  `multipart/form-data` e incluir un parámetro `boundary=` no vacío. Si no → `415` JSON
  `{ "ok": false, "mensaje": "El formato de la solicitud no es válido." }`. Otros formatos
  (JSON, `application/x-www-form-urlencoded`, `text/plain`) se rechazan aquí sin llegar a n8n.
- **Proxy**: `proxy_pass http://n8n:5678/webhook/empleo;`, `proxy_http_version 1.1;`,
  cabeceras `Host`, `X-Real-IP`, `X-Forwarded-For` (con `$remote_addr`), `X-Forwarded-Proto`,
  `X-Api-Key: "${API_KEY_EMPLEO}"` (sobrescribe la del cliente) y `Cookie ""`.
  `proxy_connect_timeout 5s;`, `proxy_send_timeout 60s;`, `proxy_read_timeout 60s;`
  (margen para un CV de hasta 5 MiB y dos correos; las pruebas de la #9 lo mantuvieron sin
  cambios).
- **Cabeceras de n8n ocultas**: `proxy_hide_header Content-Security-Policy;` y todas las
  `Access-Control-Allow-*` (igual que en `/api/reserva`), para que el navegador reciba solo
  la CSP de Nginx y ninguna cabecera CORS en los 200, errores y honeypot.
- **Errores normalizados**: `proxy_intercept_errors on;` con los `error_page` repetidos en la
  location (un `error_page` en la location anula los heredados del servidor):
  `405 = @method_not_allowed`, `413 = @payload_too_large`, `415 = @unsupported_media_type`,
  `429 = @too_many_requests`, `400 422 = @datos_invalidos` y
  `401 403 404 500 502 503 504 = @bad_gateway`. Así, cualquier error de n8n se convierte en
  el JSON genérico de la tabla 5.2, sin páginas ni detalles de n8n. Los `error_page` y los
  mensajes son los mismos que los de `/api/reserva` (sección 4.2 de la spec 02): a través de
  Nginx, un `400`, `413` o `415` del workflow se normaliza a los mensajes genéricos del
  contrato.
- **Límite de 5 MiB y de 6 MiB**: Nginx corta con `413` si el cuerpo total supera 6 MiB
  (antes de llegar a n8n); n8n corta con `413` si el archivo `curriculum` supera 5 MiB
  (aunque el total quepa en 6 MiB). A través de Nginx ambos salen con el mismo JSON
  `{ "ok": false, "mensaje": "La solicitud es demasiado grande." }`.
- **Rutas**: `/api/empleo/` (con barra), `/api/otra`, `/api/empleo/algo` siguen cayendo en
  `location ^~ /api/` → `404` JSON. `/api/reserva` no se modifica.
- **Logs**: se mantiene el `log_format safevita` sin query string, User-Agent ni cuerpos; no
  se registra el nombre del archivo, las cabeceras `Content-Disposition` ni el contenido.
- **Cabeceras de seguridad**: las incluidas en `server` y en los `@` de error se heredan en
  todas las respuestas de `/api/empleo`.
- **Comprobado en la #8**: `nginx -t` válido; en una ráfaga de 6 POST pasan 4 y el 5.º y 6.º
  reciben `429` con `Retry-After: 60` (los `405`/`415`/`413` de Nginx no consumen cupo);
  `/api/reserva` mantiene su límite de 16k y su zona; tras las pruebas `/var/cache/nginx`
  queda sin archivos temporales (el cuerpo de hasta 6 MiB se queda en memoria).

### 4.3 Listas blancas de puestos

Fuente de verdad actual: el formulario de `web/solicitudTrabajo.html`. Si cambia el
formulario, se actualizan esta tabla y el workflow en la misma rama.

| Área | `puestos` (valor) | Nombre visible |
|---|---|---|
| Sanitaria | `medico-general` | Médico/a de Medicina General |
| Sanitaria | `medico-especialista` | Médico/a Especialista |
| Sanitaria | `enfermeria` | Enfermero/a |
| Sanitaria | `radiodiagnostico` | Técnico/a en Radiodiagnóstico |
| Sanitaria | `auxiliar-enfermeria` | Auxiliar de Enfermería |
| Sanitaria | `psicologia` | Psicólogo/a |
| Sanitaria | `farmacia` | Farmacéutico/a |
| Administrativa y de gestión | `recepcion` | Recepcionista |
| Administrativa y de gestión | `gestor-expedientes` | Gestor/a de Expedientes Médicos |
| Administrativa y de gestión | `administrativo` | Administrativo/a |
| Administrativa y de gestión | `rrhh` | Gestor/a de Recursos Humanos |
| Administrativa y de gestión | `marketing` | Técnico/a de Comunicación y Marketing |
| Tecnológica | `informatica` | Técnico/a en Informática y Sistemas |
| Tecnológica | `analista-datos` | Analista de Datos |

Valores cerrados:

- `puestos`: subconjunto **no vacío**, sin repetidos, de los 14 valores anteriores (mínimo 1).
  Para el CSV y los correos se normaliza en el orden de esta tabla.
- `franjas`: subconjunto **sin repetidos** y opcional de `manana` | `tarde`; vacío o ausente
  se normaliza a lista vacía.
- `privacidad`: exactamente `acepto`.
- `website`: vacío o ausente (honeypot).

### 4.4 Validación en servidor (nodo(s) Code de n8n)

La validación del navegador es solo comodidad; todas las reglas se aplican en n8n. El orden
de comprobación es:

1. **Honeypot** (`website`): si hay una parte de texto con valor no vacío tras `trim` →
   flujo honeypot (sección 3.1), sin validar el resto. Si `website` llega como archivo o con
   partes no textuales → `400`.
2. **Presencia y unicidad del archivo** `curriculum`: exactamente una parte de archivo. Si no
   llega ninguna o llegan dos o más → `400`.
3. **Tamaño del archivo**: 0 bytes → `400`; más de 5 MiB (5.242.880 bytes) → `413`. El tamaño
   se mide sobre el contenido real del archivo, no sobre cabeceras declaradas.
4. **Campos de texto y nombre original del CV** (sección 4.4.2): cualquier fallo → `400`.
5. **Extensión, MIME declarado, firma mágica y, si es DOCX, entradas del ZIP** (sección
   4.4.1): cualquier fallo → `415`.

Justificación del orden: el honeypot no debe gastar trabajo ni revelar validaciones; el
tamaño se comprueba antes de leer o validar el contenido; extensión, MIME y firma se
comprueban al final, cuando los campos ya son válidos.

Tabla de campos (todos los valores llegan como texto en multipart; los nombres deben
coincidir exactamente con `web/js/app.js` y `web/solicitudTrabajo.html`):

| Campo | Regla en servidor |
|---|---|
| Cuerpo | Debe ser `multipart/form-data` con boundary (ya garantizado por Nginx). Los campos y archivos desconocidos se ignoran y no se usan. |
| `website` | Honeypot; ver el orden de arriba. |
| `nombre`, `apellidos` | Cadena obligatoria; `trim`; longitud 2–60; solo letras Unicode (con tildes y `ñ`), espacios, apóstrofo, guion y punto; debe empezar por letra. Rechaza dígitos, `<`, `>`, `&`, etc. |
| `poblacion` | Cadena obligatoria; `trim`; longitud 2–80; misma regla de caracteres que `nombre`. |
| `telefono` | Cadena obligatoria; `trim`; longitud 9–20; solo `[0-9 +.()\-]`; contando solo dígitos debe tener entre 9 y 15. |
| `email` | Cadena obligatoria; `trim`; máximo 120; formato `usuario@dominio.ext` sin espacios ni caracteres de control; una sola `@`. |
| `puestos` | Al menos una parte con valor de la tabla 4.3; sin repetidos; cualquier otro valor → `400`. |
| `curriculum` | Una única parte de archivo; ver 4.4.1 y el orden de arriba. |
| `perfil_url` | Opcional; si falta o está vacío tras `trim` → `""`. Si no, máximo 300; debe empezar por `http://` o `https://` (sin distinguir mayúsculas), ser una URL válida con host, sin espacios, caracteres de control ni credenciales embebidas (`usuario:clave@`). Se rechazan `javascript:`, `data:`, `file:`, `ftp:` y cualquier otro esquema. |
| `hora` | Opcional; si falta o está vacío → `""`. Si no, `HH:MM` válido en 24 h (horas `00`–`23` y minutos `00`–`59`). |
| `franjas` | Opcional; cada parte debe ser `manana` o `tarde`, sin repetidos; si falta → lista vacía. |
| `mensaje` | Opcional; si falta o es `null`/vacío → `""`; `trim`; máximo 500 caracteres; se permiten saltos de línea y tabuladores, no otros caracteres de control. |
| `privacidad` | Exactamente una parte de texto con valor `acepto`. Ausente, vacío, `true`, otro valor o repetido → `400`. |

- Cualquier fallo de la tabla (excepto el honeypot) → `400`
  `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`.
- `hora` es opcional porque el campo del formulario no es obligatorio: vacía u omitida se
  acepta (`200`, celda `hora_contacto` vacía en el CSV y `(no indicada)` en el aviso);
  con valor debe ser `HH:MM` válido o → `400`. El criterio 6.2 se ha corregido para reflejar
  esto (antes incluía `hora` en la lista de campos vacíos que daban `400`).
- Un mismo valor repetido en un campo de texto que no sea lista (`nombre`, `email`, `hora`,
  etc.) se rechaza con `400`; en `puestos` y `franjas` los repetidos también → `400`; en
  `mensaje`, `perfil_url` o `franjas` vacíos se aplica lo indicado en la tabla. Los campos
  desconocidos se ignoran.
- Los rechazos se registran en el log de n8n sin valores: solo `peticion`, código HTTP y
  nombres de campos o de comprobaciones del CV (sección 4.6).

#### 4.4.1 Validación estricta del CV `curriculum`

El archivo es un dato hostil: se valida **antes** de usarlo y **nunca** se ejecuta, se
descomprime ni se escribe en disco **por el workflow**. El workflow lo maneja en memoria;
n8n 3.7.6 sí escribe el binario de forma temporal en su almacenamiento de ejecución y en
`/tmp` mientras dura la petición, y lo borra al terminar (comprobado y detallado en 4.7).

- **Presencia y unicidad**: exactamente una parte `curriculum`; ausente o más de una → `400`.
- **Tamaño**: 0 bytes → `400`; más de 5 MiB (`5 * 1024 * 1024` = 5.242.880 bytes) → `413`.
  Exactamente 5 MiB se acepta si el cuerpo multipart completo no supera los 6 MiB de Nginx.
- **Nombre original del archivo**:
  - Antes de que el workflow reciba la petición, n8n 3.7.6 procesa el `filename` del
    multipart con formidable 3.5.4 (corta por el último `\` y decodifica `%22` y `&#nnnn;`)
    y con `sanitizeFilename` de `n8n-workflow` (`path.posix.basename` tras cambiar `\` por
    `/`, elimina bytes NUL y, si queda vacío o solo puntos, pone `untitled`). Por eso el
    workflow nunca ve la ruta original. Comportamiento real comprobado por HTTP con n8n
    3.7.6:
    - `../cv.pdf`, `..\cv.pdf`, `carpeta/cv.pdf` y `..\..\cv.pdf` llegan como `cv.pdf` →
      `200`; el aviso muestra `cv.pdf` (sin ruta) como nombre informativo y el adjunto es
      `CV-<32 hex>.pdf`.
    - `cv.pdf\0.exe` llega como `cv.pdf.exe` → `415` `archivo_extension`; un nombre vacío o
      `...` con un PDF dentro llega como `untitled` → `415` `archivo_extension`; `cv\n.pdf`
      (salto de línea que rompe la cabecera multipart) → `415` `archivo_extension`.
    - `cv..pdf`, `cv\x01.pdf`, `cv\x7f.pdf`, un nombre con bytes no UTF-8 (se convierte en
      U+FFFD) y uno de más de 255 caracteres → `400` `archivo_nombre`.
  - El validador mantiene defensa en profundidad: rechaza con `400` `archivo_nombre` si el
    nombre contiene `/`, `\`, la secuencia `..`, caracteres de control (`\x00`–`\x1F`,
    `\x7F`), un byte nulo, U+FFFD (no UTF-8), si tras `trim` queda vacío o si supera 255
    caracteres. La extensión se comprueba aparte: si falta o no es `pdf`, `doc` o `docx`
    (sin distinguir mayúsculas) → `415` `archivo_extension` (no `400`). Ejemplos válidos:
    `cv-ana-ficticio.pdf`, `CV Ana (ficticio).docx`, `curriculum_2026.DOC`.
  - El nombre original **solo** se valida y se muestra escapado como texto informativo en el
    cuerpo del aviso interno a RRHH. **Nunca** se usa como ruta, nombre de archivo temporal,
    nombre de adjunto ni parte de una ruta del sistema.
- **Extensión, MIME declarado y firma mágica**: la terna debe ser coherente y exacta. El MIME
  declarado es el `Content-Type` de la parte `curriculum` que envía el navegador (se compara
  el tipo base en minúsculas, antes de `;`). `application/octet-stream` no se acepta.

| Extensión | MIME declarado permitido | Firma mágica (bytes al inicio) | Comprobación adicional |
|---|---|---|---|
| `pdf` | `application/pdf` | `%PDF-` (5 bytes: `25 50 44 46 2D`) | — |
| `doc` | `application/msword` | OLE2: `D0 CF 11 E0 A1 B1 1A E1` (8 bytes) | — |
| `docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | ZIP: `PK\x03\x04` (4 bytes: `50 4B 03 04`) | El ZIP debe contener, sin descomprimir, las entradas `[Content_Types].xml` y `word/document.xml` (se lee el directorio central del ZIP al final del archivo) |

- Cualquier fallo de extensión, MIME, firma o DOCX → `415`
  `{ "ok": false, "mensaje": "El formato de la solicitud no es válido." }`. Si la extensión
  no es válida, no se comprueban MIME, firma ni DOCX (solo `archivo_extension`); si la
  extensión es válida, se acumulan todos los fallos aplicables (`archivo_mime`,
  `archivo_firma`, `archivo_docx`): por ejemplo, un DOCX con MIME incorrecto y un ZIP sin
  las entradas obligatorias deja los dos nombres en el log.
- **Por qué se comprueba así**: la extensión la elige quien envía; el MIME declarado lo
  envía el navegador y se puede falsear; la firma mágica y las entradas del ZIP se leen del
  contenido real (5–8 bytes al inicio y el directorio central del ZIP, sin descomprimir). Un
  `.exe` renombrado a `.pdf` no empieza por `%PDF-`; un `.txt` renombrado a `.doc` no empieza
  por la firma OLE; un ZIP cualquiera renombrado a `.docx` no contiene
  `[Content_Types].xml` ni `word/document.xml`; un PDF con extensión `.doc` o MIME
  `application/msword` se rechaza por la incoherencia de la terna.
- **Límites honestos**: esto **no es un antivirus** ni valida la estructura completa de un
  PDF, DOC u OOXML. Un archivo que empiece por `%PDF-` y esté corrupto o contenga código
  pasaría la firma (aunque nunca se abre ni se ejecuta en el servidor). Las pruebas reales
  de la #9 en Chromium 152 (E2E con PDF; los `.doc` y `.docx` ficticios se probaron por
  servidor) no cambiaron la lista blanca de MIME; si otro navegador declara otro MIME para
  `.doc` o `.docx`, se anotará y se ajustará la tabla y esta spec antes de ampliarla.
- **Nombre del adjunto**: antes de enviar el aviso a RRHH, el archivo se renombra a
  `CV-<32 hex>.<ext>` (16 bytes aleatorios criptográficos en hexadecimal; extensión `pdf`,
  `doc` o `docx` en minúsculas). Ese nombre no depende del nombre original ni de ningún dato
  del candidato.

#### 4.4.2 Código de referencia y normalización

- **Código de referencia**: `EMP-` + 6 caracteres aleatorios de un alfabeto sin ambigüedad
  (`ABCDEFGHJKMNPQRSTUVWXYZ23456789`, 31 caracteres), con el mismo muestreo por rechazo de
  la fase 2 (64 caracteres hex aleatorios; de cada byte se aceptan 0–247 y se toma
  `byte % 31`; si el código ya existe en el CSV se siguen usando los bytes siguientes; si no
  cabe ningún candidato único → `502`). El código viaja en la respuesta JSON, en el asunto y
  el cuerpo de los dos correos y en el CSV.
- **El frontend actual no muestra `codigo` en empleo** (`mostrarExito` recibe `null` como
  elemento de código en `initEmpleo`); no se toca `web/`. El candidato ve el código en el
  correo de acuse y el aviso interno lo muestra a RRHH.
- **Normalización**: los campos se guardan sin espacios sobrantes (`trim`), `puestos` y
  `franjas` en el orden de la sección 4.3, `hora` y `mensaje` tal como se validaron.

### 4.5 Correos (SMTP de Mailpit)

| Orden | Correo | Para | Asunto | Contenido y adjunto |
|---|---|---|---|---|
| 1 | Aviso interno | `rrhh@mutuasafevita.es` | `Nueva candidatura — EMP-XXXXXX — <áreas>` | Datos completos para contactar: nombre y apellidos, población, teléfono, email, puestos de interés (valor y nombre visible, agrupados por área), enlace profesional, hora a partir de la cual se puede contactar, franjas, mensaje, código de referencia y nombre original del CV como texto informativo (escapado). **Adjunto**: el CV con nombre `CV-<32 hex>.<ext>` y su MIME oficial. |
| 2 | Acuse | `email` del formulario | `Hemos recibido tu candidatura — EMP-XXXXXX` | Saludo con el nombre, resumen de puestos de interés, código de referencia y aviso claro de que es un **acuse de candidatura** (no una oferta ni una contratación; si el perfil encaja, RRHH contactará). Indica que los datos y el CV se han reenviado a RRHH. Recordatorio de que Mutua SafeVita es ficticia y el correo es de una demo; para pedir el borrado, escribir a `Safevita.info@mutuasafevita.es`. **Sin adjunto.** |

- Remitente: `Mutua SafeVita <rrhh@mutuasafevita.es>`; `Reply-To: Safevita.info@mutuasafevita.es`.
- Se envían versión de texto plano y HTML. En HTML, **todos** los valores que provienen del
  formulario (incluidos nombre, apellidos, población, mensaje, enlace y nombre original del
  CV) se escapan (`&` → `&amp;`, `<` → `&lt;`, `>` → `&gt;`, `"` → `&quot;`, `'` → `&#39;`);
  no se inserta HTML sin escapar. El enlace profesional se muestra como texto escapado, no
  como `<a href>`; una URL con `&`, `<`, `>`, `"` o `'` en la ruta o la consulta se acepta
  en `perfil_url` y se muestra escapada en el HTML (comprobado en la #8).
- Si `hora`, `perfil_url`, `franjas` o `mensaje` van vacíos, el aviso muestra `(no indicada)`,
  `(no indicado)`, `(no indicadas)` o `(sin mensaje)` respectivamente.
- El asunto solo usa el código y nombres de área fijos de la lista blanca; no incluye datos
  del candidato ni el nombre del archivo.
- Transporte local: Mailpit (`mailpit:1025`, sin autenticación ni TLS), con la credencial
  `SafeVita - Mailpit local` de la fase 2. Si algún día se publica se usaría un SMTP real
  (issue #10); no está previsto.
- **Orden y fallos**: primero se envía el aviso a RRHH (con el CV) y después el acuse. Si
  falla el aviso a RRHH → `502` genérico, sin acuse y sin fila en el CSV. Si falla el acuse →
  `502`, el aviso a RRHH ya salió con el CV y no se escribe fila en el CSV. Si falla la
  escritura del CSV → `502` y ambos correos ya salieron. **No hay transacción**; un reintento
  del candidato tras un `502` puede duplicar el aviso en RRHH. Queda documentado como
  limitación aceptada para la demo.

### 4.6 Workflow de n8n y credenciales (issue #8)

- **Nombre**: `Mutua SafeVita - Solicitud de empleo` (15 nodos). Se exporta sin credenciales a
  `n8n-workflows/solicitud-empleo.json` (se quitan `credentials`, `webhookId` y valores
  sensibles; se conservan `name`, `nodes`, `pinData`, `connections`, `active: false` y
  `settings`, igual que en el workflow de reserva). La importación limpia en
  `n8nio/n8n:3.7.6` se ha probado en la #8 (`Successfully imported 1 workflow`, inactivo,
  15 nodos, `jsCode` intacto, sin credenciales); la reasignación de credenciales y la
  publicación están explicadas en el `README.md`.
- **Webhook**: `POST /webhook/empleo` con Header Auth (`X-Api-Key`) usando la credencial
  `SafeVita - Empleo X-Api-Key` (creada a mano en n8n con el valor de `API_KEY_EMPLEO`) y
  `responseMode: responseNode`. Los webhooks de prueba (`/webhook-test/...`) no se exponen.
- **`webhookId`**: n8n 3.7.6 necesita un `webhookId` en el nodo `Webhook empleo` para
  registrar el webhook productivo; si falta, el webhook no existe. No se versiona (se quita
  del export, igual que en la reserva): al importar el JSON en otra instalación hay que
  añadir un UUID en ese nodo antes de publicar (paso documentado en el `README.md`).
- **Nodos** (orden real):
  - `Webhook empleo` → `Validar solicitud de empleo` (Code; aplica el orden y las reglas de
    la sección 4.4 y devuelve estado `honeypot`, `invalida` con código `400`/`413`/`415` o
    `valida` con los campos normalizados) → `¿Es honeypot?` (IF) → `Responder honeypot`
    (`200` genérico sin código).
  - Rama no honeypot → `¿Es válida?` (IF) → falso → `Responder error` (`400`, `413` o `415`
    con el JSON del contrato) ; verdadero → `Crypto aleatorio` → `Leer CSV empleo` →
    `Preparar candidatura` (Code; genera `EMP-XXXXXX` único, enmascara, prepara correos y
    fila CSV) → `Enviar aviso RRHH` (con adjunto renombrado `CV-<32 hex>.<ext>`) →
    `Enviar acuse` (sin adjunto) → `Preparar escritura CSV` → `Escribir CSV` →
    `Responder OK` (`200` `{ ok: true, codigo, mensaje }`).
  - `Crypto aleatorio`, `Preparar candidatura`, `Enviar aviso RRHH`, `Enviar acuse`,
    `Preparar escritura CSV` y `Escribir CSV` llevan `onError: continueErrorOutput` hacia
    `Responder 502` (JSON genérico). `Leer CSV empleo` usa `continueRegularOutput` para que
    un CSV inexistente se interprete como vacío y se cree con cabecera.
- **Adjunto**: el binario del CV solo existe en memoria durante la ejecución; se renombra
  antes de `Enviar aviso RRHH`; el nodo `Enviar acuse` no recibe binario. Ningún nodo escribe
  el CV en disco ni lo ejecuta. Detalle de implementación comprobado: `Leer CSV empleo`
  (ReadWriteFile) devuelve solo su propio binario `data` y descarta los binarios previos; por
  eso `Validar solicitud de empleo` guarda el CV como `cvBase64` en el JSON de la ejecución
  (que no se guarda) y `Preparar candidatura` reconstruye el binario con
  `this.helpers.prepareBinaryData(Buffer.from(cvBase64, 'base64'), 'CV-<32 hex>.<ext>',
  mimeOficial)`.
- **Respuestas**: `Responder honeypot` y `Responder 502` devuelven cuerpos fijos; `Responder
  error` y `Responder OK` usan `responseBody: "={{ $json.respuesta }}"` con
  `options.responseCode` (400/413/415 o 200).
- **Logs** (`console.log`, visibles con `CODE_ENABLE_STDOUT=true`; prefijo `[empleo]`):
  - `[empleo] INFO solicitud validada {"peticion":"..."}` (nodo `Validar solicitud de empleo`).
  - `[empleo] INFO candidatura preparada {"peticion":"...","codigo":"EMP-XXXXXX"}` (nodo
    `Preparar candidatura`).
  - `[empleo] WARN solicitud rechazada {"peticion":"...","http":400,"campos":["..."]}` (solo
    nombres de campos o de comprobaciones del CV: `archivo`, `archivo_nombre`,
    `archivo_extension`, `archivo_mime`, `archivo_firma`, `archivo_docx`, `archivo_tamano`).
  - `[empleo] WARN intento honeypot {"peticion":"..."}`.
  - `peticion` es un identificador corto aleatorio (8 hex) que no se devuelve al navegador.
  - Nunca se escriben valores del formulario, el nombre original del archivo, el nombre del
    adjunto generado ni el contenido del CV.
- **Credenciales**: `SafeVita - Empleo X-Api-Key` (Header Auth, nombre `X-Api-Key`, valor
  igual a `API_KEY_EMPLEO`) asignada a `Webhook empleo`; `SafeVita - Mailpit local` (SMTP)
  reutilizada en los dos nodos de correo. Se guardan cifradas en `n8n_data`; el JSON
  exportado no las incluye.
- **Ejecuciones**: se mantiene `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`,
  `EXECUTIONS_DATA_SAVE_ON_ERROR=none` y `EXECUTIONS_DATA_PRUNE=false` de la fase 2; tras
  éxitos y fallos controlados, `execution_entity` y `execution_data` deben quedar en `(0,0)`.
  Las ejecuciones manuales del editor sí se guardan: usar solo datos ficticios y borrarlas
  a mano al terminar.

### 4.7 Registro enmascarado y política de retención

- **Archivo**: `/home/node/.n8n/safevita/empleo.csv`, dentro del volumen `n8n_data`, fuera
  de `web/` y de la imagen Nginx, sin URL pública y no versionado. Si no existe, se crea con
  cabecera. Misma limitación de concurrencia aceptada que `reservas.csv` (dos solicitudes
  simultáneas podrían pisarse).
- **Columnas**:

| Columna | Contenido |
|---|---|
| `codigo` | Código de referencia `EMP-XXXXXX` |
| `recibido_en` | Fecha y hora ISO 8601 en `Europe/Madrid` (p. ej. `2026-12-29T18:30:00+01:00`) |
| `puestos` | Valores (`slug`) de la lista blanca separados por `;`, en el orden de la tabla 4.3 |
| `franjas` | `manana`/`tarde` separadas por `;`; vacío si no marcó ninguna |
| `hora_contacto` | `HH:MM` o vacío |
| `email_enmascarado` | Primera letra del usuario + `***@` + dominio (p. ej. `a***@ejemplo.com`) |
| `telefono_enmascarado` | Últimos 3 dígitos, el resto como `*` (p. ej. `******098`) |
| `mensaje_enmascarado` | `[omitido: N caracteres]` o vacío |
| `perfil_url_enmascarado` | `[omitido: N caracteres]` o vacío (no se guarda la URL) |
| `archivo_extension` | `pdf`, `doc` o `docx` |
| `archivo_bytes` | Tamaño del CV en bytes (entero) |

- **No se guardan** en el CSV: nombre, apellidos, población, email o teléfono completos,
  mensaje, URL, nombre original del CV, nombre del adjunto generado, contenido del CV ni el
  archivo. Tampoco se registran en los logs.
- **Retención del CV**:
  - En n8n: el workflow lo maneja en memoria y la ejecución no se guarda; **no queda copia
    persistente**. Matiz comprobado en la #8 con n8n 3.7.6: mientras dura la petición n8n
    escribe el binario de forma temporal en su almacenamiento de ejecución
    (`/home/node/.n8n/storage/workflows/<id>/executions/temp/binary_data`, dentro del volumen
    `n8n_data`) y en `/tmp` (formidable), y lo borra al terminar. Tras la solicitud,
    `/home/node/.n8n/storage` queda con 0 archivos y no aparece ninguna copia en `n8n_data`,
    `/tmp`, `web/` ni en la imagen Nginx. `n8nEventLog.log` crece con eventos de ejecución
    (`n8n.workflow.success`) pero no contiene la marca del CV ni PII de la solicitud.
  - En Nginx: `client_body_buffer_size 6m` mantiene el cuerpo en memoria hasta 6 MiB; si
    Nginx usara su directorio temporal para un cuerpo mayor antes de responder `413`, está
    fuera de `web/` y se borra al terminar la petición. Tras las pruebas, `/var/cache/nginx`
    queda sin archivos temporales.
  - En correo: la única copia persistente es el adjunto del aviso a RRHH. En local queda en
    Mailpit (`mailpit_data`) hasta que se vacíe con `docker compose down -v` o desde la
    interfaz de Mailpit; en producción real (no prevista) la retención la definiría el buzón
    de RRHH (issue #10).
  - CSV: permanece en `n8n_data` hasta su borrado manual (o `docker compose down -v`).
  - **Hallazgo de la #9 (limitación abierta)**: aunque no queden filas vivas en
    `execution_entity`/`execution_data` (`(0,0)`) ni copia del CV, los campos de texto del
    formulario (nombre, apellidos, población, teléfono, email, perfil, mensaje y nombre
    original del CV) pueden quedar en páginas libres y en el WAL del `database.sqlite`
    interno de n8n 3.7.6 hasta que se reutilicen o se compacte la base; un `VACUUM` en una
    copia los elimina. El binario y la marca del PDF no aparecen. Es un riesgo para
    producción (issue #10), no un fallo del criterio 6.3; la revisión final en local lo acepta
    y documenta como limitación conocida de n8n 3.7.6 (con datos ficticios y sin despliegue).
    Detalle en [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md),
    sección 4.1, y en [`docs/informe-revision-final.md`](../docs/informe-revision-final.md).
  - Al terminar las pruebas se vacían Mailpit y los CSV de prueba; no se usan currículums ni
    datos reales.
- **Comprobado en la #8 y repetido en la #9** (informe F3, secciones 2 y 3): antes y después de una
  solicitud válida (y también tras fallos controlados: Mailpit parado, CSV en solo lectura,
  n8n parado y recuperación) con un PDF ficticio que lleva una marca única, se busca esa marca
  y cualquier archivo nuevo en `/home/node/.n8n` y `/tmp` de n8n, `/var/cache/nginx` y `/tmp`
  de Nginx, y `web/`; no aparece la marca (salvo en el correo de Mailpit cuando corresponde),
  `storage` queda vacío y no existe ningún archivo con el nombre original ni con
  `CV-<32 hex>.<ext>` en disco dentro de los contenedores.

### 4.8 Comportamiento del frontend con estas respuestas

No requiere cambios en `web/js/app.js` (spec 01):

- Éxito con `ok: true`: muestra `mensaje`, limpia el formulario y restaura el botón. En
  empleo el frontend no muestra `codigo` (no hay línea de código en `#empleo-exito`); el
  código se ve en el correo de acuse. Con el honeypot, la respuesta también es `ok: true` y
  el formulario se limpia igual.
- Error HTTP (400, 413, 415, 429, 502…) o `ok !== true`: muestra `mensaje` (o uno genérico
  si no hay JSON) y añade el correo de contacto. Por eso los mensajes del servidor no deben
  incluir ya el correo de contacto.

## 5. Contrato de datos

### 5.1 `POST /api/empleo` — petición

Cabeceras del navegador: `Content-Type: multipart/form-data; boundary=...` (lo genera el
navegador con `FormData`; `app.js` solo envía `Accept: application/json`) y sin cookies. El
cuerpo es el que construye `new FormData(formulario)` en `initEmpleo` a partir de
`web/solicitudTrabajo.html`: `FormData` envía todos los campos con `name` (vacían si no se
rellenan) y solo los `checkbox` marcados (`puestos`, `franjas`, `privacidad`); `curriculum`
es la única parte de archivo.

Ejemplo abreviado con datos ficticios (el contenido del PDF es solo un marcador; no hay que
usar archivos ni datos reales):

```http
POST /api/empleo HTTP/1.1
Host: 127.0.0.1:8080
Accept: application/json
Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryEjemploFicticio

------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="nombre"

Ana María
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="apellidos"

Fernández Martínez
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="poblacion"

San Lorenzo del Pinatar
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="telefono"

654 321 098
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="email"

ana.fernandez@ejemplo.com
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="puestos"

enfermeria
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="puestos"

informatica
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="curriculum"; filename="cv-ana-ficticio.pdf"
Content-Type: application/pdf

%PDF-1.4 ...(contenido de ejemplo, no un PDF real)...
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="perfil_url"

https://www.linkedin.com/in/perfil-ficticio
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="hora"

09:30
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="franjas"

manana
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="mensaje"

Candidatura ficticia de ejemplo.
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="privacidad"

acepto
------WebKitFormBoundaryEjemploFicticio
Content-Disposition: form-data; name="website"


------WebKitFormBoundaryEjemploFicticio--
```

Validación de los campos en servidor: sección 4.4. Validación del CV: sección 4.4.1.

### 5.2 Respuestas

Todas las respuestas son JSON UTF-8 con `Content-Type: application/json; charset=utf-8`.

| Caso | HTTP | Cuerpo | Cabeceras extra |
|---|---|---|---|
| Candidatura válida | 200 | `{ "ok": true, "codigo": "EMP-7K2M9Q", "mensaje": "Hemos recibido tu candidatura. Te hemos enviado un correo de acuse." }` | — |
| Honeypot relleno | 200 | `{ "ok": true, "mensaje": "Hemos recibido tu candidatura." }` (sin `codigo`) | — |
| Validación fallida (campos, CV ausente, CV vacío, doble archivo, nombre inválido, `privacidad`) | 400 | `{ "ok": false, "mensaje": "Revisa los datos del formulario." }` | — |
| Ruta `/api/...` desconocida (`/api/otra`, `/api/empleo/`) | 404 | `{ "ok": false, "mensaje": "Recurso no encontrado." }` | — |
| Método distinto de POST | 405 | `{ "ok": false, "mensaje": "Método no permitido." }` | `Allow: POST` |
| Cuerpo total > 6 MiB (Nginx) o CV > 5 MiB (n8n) | 413 | `{ "ok": false, "mensaje": "La solicitud es demasiado grande." }` | — |
| `Content-Type` no multipart o sin boundary (Nginx); CV con extensión, MIME, firma o DOCX no válidos (n8n) | 415 | `{ "ok": false, "mensaje": "El formato de la solicitud no es válido." }` | — |
| Límite de peticiones superado | 429 | `{ "ok": false, "mensaje": "Demasiadas solicitudes. Espera un momento e inténtalo de nuevo." }` | `Retry-After: 60` |
| Fallo de n8n, SMTP, generación de código, CSV o timeout | 502 | `{ "ok": false, "mensaje": "No hemos podido tramitar tu solicitud. Inténtalo de nuevo más tarde." }` | — |

- Ninguna respuesta incluye trazas, nombres de nodos, valores de `.env`, claves ni detalles
  de n8n. Nunca se emite `Access-Control-Allow-*`.
- Códigos 404, 405, 413, 415, 429 y 502 los genera Nginx; 200, 400 y 502 de error interno de
  n8n los genera el workflow. Nginx convierte los errores del proxy (401, 403, 404, 500, 502,
  503, 504) en su 502 genérico, y los 400/413/415/422 del proxy en los JSON de la tabla
  (sección 4.2).
- **Acceso directo al puerto de administración de n8n (`127.0.0.1:5678`, solo local)**: sin
  `X-Api-Key` o con una incorrecta responde `403` de n8n; el navegador nunca habla con el
  puerto 5678. Comportamiento con multipart mal formado comprobado en la #8: directo a n8n
  con la clave válida, un cuerpo vacío o solo con el cierre `--X--` llega al workflow y
  devuelve `400` `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`; un
  multipart truncado sin cierre o basura sin boundary real lo rechaza n8n antes del workflow
  con `400` `{ "code": 400, "message": "The submitted form data could not be parsed." }`.
  A través de Nginx los dos casos devuelven el `400` JSON del contrato: Nginx convierte el
  `400` del proxy (como indica la sección 4.2) y nunca deja pasar el error propio de n8n.
- ¿Por qué `400`, `413` y `415` comparten mensaje genérico a través de Nginx? Porque
  `proxy_intercept_errors` normaliza los errores del proxy; el frontend ya valida y muestra
  mensajes concretos por campo, y el servidor no revela detalles internos. Los mensajes son
  claros, en español y sin datos internos.

## 6. Criterios de aceptación

> Los criterios de 6.1, 6.2 y 6.3 están `[x]` porque se ejecutaron y probaron en local en la
> issue #8 y se repitieron en la #9 (evidencia en sus PR, en `docs/ai-log.md` T-017/T-018 y
> en [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md)). Los de 6.4
> están `[x]` porque se probaron en local en la issue #9. En cada PR se marca solo lo probado;
> lo que no se pruebe queda pendiente; producción real no está prevista (issue #10: revisión
> final en local). Dos criterios de 6.2 se
> corrigieron al implementar para reflejar el comportamiento real comprobado: `hora` es
> opcional si va vacía u omitida (como ya decía la sección 4.4) y los nombres con ruta se
> valoran después del saneado previo que hace n8n (sección 4.4.1). En la #9 no apareció
> ningún fallo nuevo del contrato; sí el hallazgo abierto del residuo SQLite (sección 4.7 e
> informe F3, sección 4.1).

### 6.1 Nginx, Compose y clave (issue #8)

- [x] `docker compose config` es válido con `API_KEY_EMPLEO` definida en `.env`; `.env.example`
      documenta `API_KEY_EMPLEO` con marcador y sin valor real; `.env` sigue ignorado por git.
- [x] `NGINX_ENVSUBST_FILTER` cubre `API_KEY_RESERVA` y `API_KEY_EMPLEO`; tras reconstruir
      Nginx, la plantilla generada contiene `X-Api-Key` no vacía en `/api/reserva` y en
      `/api/empleo` (comprobado sin imprimir el valor de las claves).
- [x] `nginx -t` es válido; `docker compose up -d --build nginx` deja los tres servicios
      sanos y `/api/reserva` sigue funcionando igual que antes.
- [x] `GET`, `PUT`, `DELETE` y `OPTIONS` a `/api/empleo` → `405` JSON con `Allow: POST` y sin
      `Access-Control-Allow-*`.
- [x] `POST` con `Content-Type: application/json`, `text/plain`, o `multipart/form-data` sin
      `boundary=` → `415` JSON `{ "ok": false, "mensaje": "El formato de la solicitud no es
      válido." }`.
- [x] Un cuerpo total mayor de 6 MiB en `POST /api/empleo` → `413` JSON
      `{ "ok": false, "mensaje": "La solicitud es demasiado grande." }` generado por Nginx
      (el límite global de 1m y el de `/api/reserva` de 16k siguen iguales).
- [x] Ráfaga de 6 `POST` a `/api/empleo` → como máximo 4 pasan (aunque respondan 400/415) y
      los siguientes reciben `429` JSON con `Retry-After: 60`; `GET /` y `/api/reserva`
      siguen respondiendo con normalidad.
- [x] `X-Api-Key: falsa` enviada por el cliente a `/api/empleo` a través de Nginx no provoca
      403: con cuerpo válido → `200`; con cuerpo inválido → `400`; directo a n8n sin clave, con
      clave falsa o con `API_KEY_RESERVA` → `403`.
- [x] Con `Origin: https://ejemplo.com` no aparece ninguna cabecera `Access-Control-Allow-*`
      en respuestas `200`, `400`, `413`, `415`, `429`, `502` ni en honeypot u `OPTIONS`.
- [x] En respuestas `200` de `/api/empleo` hay una sola CSP (la de Nginx), cabeceras de
      seguridad de Nginx y ninguna `Server` con versión; no se sirve `/api/empleo/`,
      `/api/otra`, ni rutas internas (`/webhook/`, `/rest/`, `/n8n/` → 404).
- [x] Rotación de `API_KEY_EMPLEO` probada en local: cambiar en `.env` y en la credencial
      Header Auth de n8n, reiniciar n8n y recrear Nginx; clave antigua directa → `403`,
      nueva por Nginx con cuerpo válido → `200`.

### 6.2 Validación de campos, CV y seguridad (issue #8)

- [x] `nombre`, `apellidos`, `poblacion`, `telefono` y `email` con valor vacío, de longitud
      incorrecta, formato incorrecto, dígitos donde no toca, caracteres prohibidos o repetidos
      → `400` sin correos ni fila en el CSV; `hora` con valor fuera de `HH:MM` (p. ej.
      `9:30`, `24:00`, `12:60`, con segundos o texto) o repetida → `400`; `hora` vacía u
      omitida → `200` (celda `hora_contacto` vacía y `(no indicada)` en el aviso).
- [x] `puestos` vacío, repetido, fuera de la lista blanca o con un valor inventado → `400`;
      subconjunto válido (incluidos los 14) → `200` y normalizado en el orden de la tabla 4.3.
- [x] `franjas` con un valor desconocido o repetido → `400`; ausente o vacío → `200` con
      celda vacía en el CSV.
- [x] `privacidad` ausente, `true`, `acepto ` (con espacio), `si` o repetida → `400`;
      exactamente `acepto` → `200`.
- [x] `perfil_url` con `javascript:alert(1)`, `ftp://...`, URL sin host, con espacios o de
      más de 300 caracteres → `400`; vacío u omitido → `200`; `http://`/`https://` válido →
      `200` y `[omitido: N caracteres]` en el CSV.
- [x] `mensaje` de más de 500 caracteres o con caracteres de control no permitidos → `400`;
      vacío u omitido → `200`; con `<script>alert(1)</script>` → `200`, HTML del aviso
      interno y del acuse escapado (sin `<script` crudo) y CSV con `[omitido: N caracteres]`.
- [x] `<script>alert(1)</script>` en `nombre` → `400` (la regex de letras no lo admite y no
      se refleja en ninguna respuesta, correo ni log).
- [x] `website` relleno → `200` genérico sin `codigo`, sin correos en Mailpit, sin fila
      nueva en el CSV, sin procesar el CV y con un `WARN` en el log de n8n sin datos
      personales; `website` vacío o ausente → flujo normal.
- [x] Sin `curriculum` o con dos partes `curriculum` → `400` sin efectos; archivo de 0 bytes →
      `400` sin efectos.
- [x] `curriculum` con extensión no permitida (`.exe`, `.txt`, `.zip`, `.sh`, `.html`) →
      `415`; extensión válida con MIME incorrecto o `application/octet-stream` → `415`.
- [x] `.pdf` falso sin firma `%PDF-` (por ejemplo, un `.exe`, un `.txt` o un HTML renombrado) →
      `415`; `.doc` falso sin firma OLE → `415`; `.docx` falso (ZIP sin `PK\x03\x04` o ZIP
      que no contiene `[Content_Types].xml` y `word/document.xml`) → `415`; extensión cruzada
      (PDF con extensión `.doc`, DOC con extensión `.docx`, etc.) → `415`.
- [x] PDF, DOC y DOCX ficticios válidos (creados solo para las pruebas) → `200`; un archivo de
      exactamente 5 MiB (5.242.880 bytes) se acepta si el cuerpo total no supera 6 MiB; uno de
      5,5 MiB → `413` por n8n; uno de 6 MiB o un cuerpo total > 6 MiB → `413` por Nginx.
- [x] Nombre original (comportamiento real de n8n 3.7.6, sección 4.4.1): `../cv.pdf`,
      `..\cv.pdf`, `carpeta/cv.pdf` y `..\..\cv.pdf` los reduce n8n a `cv.pdf` → `200`, el
      aviso muestra `cv.pdf` como texto informativo y el adjunto es `CV-<32 hex>.pdf`;
      `cv.pdf\0.exe`, nombre vacío, `...` o `cv\n.pdf` con un PDF dentro llegan como
      `cv.pdf.exe`, `untitled` o sin extensión → `415` `archivo_extension`; `cv..pdf`,
      control (`\x01`, `\x7f`), no UTF-8 o más de 255 caracteres → `400` `archivo_nombre`;
      nombre normal con espacios, paréntesis, tildes o mayúsculas (`CV Ana (ficticio).PDF`) →
      `200` y adjunto `CV-<32 hex>.pdf`.
- [x] En ninguna respuesta, correo, CSV, log o error aparece una ruta con el nombre original
      del CV; el adjunto de RRHH se llama siempre `CV-<32 hex>.<ext>` con extensión en
      minúsculas y su MIME oficial.
- [x] El CV no queda guardado en `web/` ni de forma persistente en `n8n_data`: tras una
      solicitud válida con un PDF ficticio con una marca única no aparece esa marca ni ningún
      archivo nuevo (salvo `empleo.csv` y `n8nEventLog.log`, que no contiene la marca ni PII)
      en `/home/node/.n8n` ni en `/tmp` de n8n, ni archivos con el nombre original o
      `CV-<32 hex>` en disco dentro de los contenedores; `/home/node/.n8n/storage` queda con 0
      archivos (n8n escribe el binario de forma temporal y lo borra) y `web/` no cambia.

### 6.3 Workflow, correos y registro CSV (issue #8)

- [x] `POST /api/empleo` válido por Nginx con un PDF ficticio real → `200`
      `{ "ok": true, "codigo": "EMP-XXXXXX", "mensaje": "Hemos recibido tu candidatura. Te
      hemos enviado un correo de acuse." }`, con código de 6 caracteres del alfabeto
      acordado y único en el CSV.
- [x] Mailpit recibe exactamente 2 correos por solicitud válida: primero el aviso a
      `rrhh@mutuasafevita.es` con el CV adjunto `CV-<32 hex>.<ext>` (tamaño y MIME
      correctos), datos completos, puestos con nombre visible y área, enlace, hora, franjas,
      mensaje escapado, código y nombre original escapado como texto; después el acuse al
      email del candidato sin adjunto, con saludo, puestos, código, aviso de que es un acuse
      de candidatura y aviso de mutua ficticia. Remitente y `Reply-To` correctos.
- [x] El HTML de los dos correos escapa `&`, `<`, `>`, `"` y `'` en todos los campos del
      usuario; el enlace profesional no se inserta como `<a href>`; los asuntos no contienen
      datos del candidato ni nombre de archivo.
- [x] `empleo.csv` existe en `/home/node/.n8n/safevita/empleo.csv` con la cabecera y una fila
      por solicitud válida, con las columnas de la sección 4.7 y los datos enmascarados
      (`a***@ejemplo.com`, `******098`, `[omitido: N caracteres]` en mensaje y URL); no
      contiene nombre, apellidos, población, email/teléfono completos, mensaje, URL, nombre
      original del CV, adjunto ni contenido. Si el archivo no existe, se crea con cabecera; el
      CSV persiste tras `docker compose down` y `up -d`.
- [x] Los logs de n8n `[empleo]` de éxito, rechazo y honeypot no contienen valores del
      formulario, nombre original del archivo, nombre del adjunto ni contenido del CV; los
      logs de Nginx no contienen query string, User-Agent, cuerpos ni nombre de archivo.
- [x] Fallos controlados: Mailpit parado → `502` genérico, 0 correos, 0 filas nuevas en el
      CSV y 0 copias del CV; CSV en solo lectura → `502`, el CSV no cambia y se anota que los
      correos ya habían salido; n8n parado → `502` y `GET /` sigue en `200`.
- [x] Tras éxito y fallos controlados, `execution_entity` y `execution_data` de n8n quedan en
      `(0,0)` y no queda ninguna copia del CV en `n8n_data` ni en `web/`.
- [x] `n8n-workflows/solicitud-empleo.json` no contiene credenciales, valores de `.env`,
      `webhookId` ni secretos; importa en una instalación limpia de `n8nio/n8n:3.7.6` y la
      reasignación de credenciales está explicada en el `README.md`.
- [x] `/api/reserva` sigue funcionando igual que antes (regresión: una reserva válida por
      Nginx → `200`, 2 correos, fila enmascarada en `reservas.csv`).

### 6.4 Pruebas de la fase 3 e informe (issue #9)

- [x] Se ejecutan y anotan todas las pruebas anteriores y las de la tabla de
      `specs/00-seguridad.md` aplicables a la fase 3 (incluida la fila de archivos: `.exe`,
      PDF falso, 6 MB, `../` en el nombre).
- [x] Prueba de extremo a extremo en navegador real (Edge/Chrome) con
      `web/solicitudTrabajo.html` a través de Nginx y un PDF ficticio: alerta de éxito
      accesible, formulario limpio, 2 correos en Mailpit, fila enmascarada en `empleo.csv`,
      una sola CSP, sin CORS, sin `X-Api-Key` en cabeceras del navegador y consola sin
      errores propios.
- [x] Error forzado (por ejemplo CV `.exe` o campo inválido enviado con `curl`/DOM) → la
      alerta de error de la web muestra el mensaje del contrato sin detalles internos y el
      formulario conserva lo escrito.
- [x] `docs/informe-seguridad-fase-3.md` creado con resultados reales, fallos encontrados y
      corregidos, riesgos abiertos y pendientes; `specs/00-seguridad.md` actualizada solo con
      lo probado (requisitos 6, 7, 8, 12, 13, 16, 18, 23, 27 y heredados).
- [x] Sin secretos ni datos personales reales en el informe, las capturas, los commits ni el
      JSON exportado; Mailpit y los CSV de prueba vaciados al terminar; `legacy/` y `web/` sin
      cambios; `python -X utf8 scripts/validar.py` sin fallos.

**Resultado (30-dic-2026, en local y con datos ficticios)**: repetidas las seis baterías de
servidor de la fase 3 (**685 comprobaciones, 0 fallos**: 114 de HTTP, 329 de validación y CV,
165 de éxito y fallos, 30 de importación limpia, 15 del one-liner del README y 32 de
rotación de `API_KEY_EMPLEO`); E2E real de éxito en Chromium 152 (**52 PASS / 0 FAIL / 5
hallazgos** del residuo SQLite) con `POST /api/empleo` 200 en 580,3 ms (`EMP-BFEWDG`), 2
correos en Mailpit con adjunto exacto, fila enmascarada en `empleo.csv`, una sola CSP, sin
CORS, sin `X-Api-Key` y consola vacía; E2E real de error forzado 415 (**44 PASS / 0 FAIL**)
con la alerta de error accesible, el formulario conservando lo escrito y `cv-malicioso.exe`,
sin correos ni fila nueva; comprobación de secretos (8/0); limpieza final (20/0); `python -X
utf8 scripts/validar.py` sin fallos y `git diff --check` sin errores. **Hallazgo abierto**: tras
un envío válido, los campos de texto pueden quedar en páginas libres/WAL del
`database.sqlite` interno de n8n aunque no haya filas vivas y la marca del PDF no aparezca
(0 coincidencias en filas vivas; `VACUUM` en copia lo elimina); no es fallo del criterio 6.3;
la revisión final en local (issue #10) lo acepta y documenta como limitación conocida de n8n
3.7.6, sin despliegue en producción. El detalle completo está en
[`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md) y en
[`docs/informe-revision-final.md`](../docs/informe-revision-final.md).

## 7. Fuera de alcance

- Implementar el workflow de n8n o tocar Nginx, Compose, `.env.example` o `web/` en la issue
  #7 (la implementación va en las issues #8 y #9).
- Antivirus real, sandbox de documentos, validación completa de PDF/OLE/OOXML, extracción de
  texto o análisis de contenido del CV; solo firma mágica, MIME, extensión, tamaño, entradas
  mínimas del DOCX y nombre.
- Guardar los CV para consultarlos después, gestión de candidaturas, ATS, entrevistas,
  respuestas de selección o bolsa de empleo.
- Firma de correo (SPF/DKIM/DMARC), SMTP real, proveedor de correo, HTTPS, HSTS y secretos
  de producción: no previsto (sin despliegue). La revisión final de seguridad se hace en
  local (issue #10).
- Transaccionalidad entre correos y CSV, garantía de simultaneidad en el CSV o alta
  disponibilidad; se aceptan y documentan las limitaciones.
- Cumplimiento legal real (RGPD, LOPDGDD, ENS, ISO 27001): la política de privacidad es una
  demo; la supresión se atiende por correo en la demo.
- Protección DDoS más allá del límite de peticiones por IP de Nginx.
