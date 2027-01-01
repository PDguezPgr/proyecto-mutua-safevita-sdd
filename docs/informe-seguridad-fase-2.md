# Informe de seguridad — Fase 2 (Docker Compose + reserva de cita)

- **Fecha**: 29 de diciembre de 2026 (pruebas ejecutadas el 28 y el 29 de diciembre de 2026)
- **Alcance**: `docker-compose.yml`, Nginx (`nginx/`), n8n 3.7.6 (workflow de reserva,
  credenciales y base interna), Mailpit y el frontend real de `web/` servido a través de
  Nginx. **No** incluye CV ni `/api/empleo` (fase 3), ni producción real (HTTPS, HSTS,
  proveedor, SMTP real, issue #10).
- **Specs relacionadas**: [`00-seguridad.md`](../specs/00-seguridad.md),
  [`02-reserva-cita.md`](../specs/02-reserva-cita.md)
- **Issue**: #6 (rama `test/6-pruebas-fase-2`).
- **Entorno de prueba**: Windows, Docker Desktop (Docker Compose v2), Python 3.12, Git Bash,
  Microsoft Edge en modo real para la prueba de extremo a extremo. Todo con datos ficticios.
  Los servicios se publican solo en `127.0.0.1` (`8080` Nginx, `5678` editor de n8n, `8025`
  Mailpit).

> **Nota de la revisión final (issue #10, 31-dic-2026)**: informe histórico, se conserva tal
> cual. La issue #10 se reenfocó como revisión final de seguridad en local, sin despliegue en
> producción; el resultado está en [`informe-revision-final.md`](informe-revision-final.md).

> Resumen honesto: la fase 2 funciona de principio a fin en local y las pruebas negativas y de
> éxito han pasado después de corregir **tres fallos reales** que no se veían en las pruebas
> de las issues anteriores: una **CSP duplicada** y un **CORS `*`** que añadía n8n en las
> respuestas 200, y ejecuciones de n8n que **quedaban guardadas con datos personales** pese a
> `EXECUTIONS_DATA_SAVE_ON_*=none`. Los tres están corregidos y vueltos a probar. Siguen
> abiertos riesgos y tareas de producción que se listan al final; no se presenta como
> terminado lo que no se ha probado.

## 1. Estado de los 27 requisitos al terminar la fase 2

La tabla completa, con el cómo y el porqué de cada punto, está en
[`specs/00-seguridad.md`](../specs/00-seguridad.md). Resumen de lo probado en la fase 2 (en
local; lo de producción y la fase 3 sigue pendiente):

| # | Requisito | Estado real al terminar la fase 2 |
|---|---|---|
| 1 | Autenticación sólida | **Parcial F2**: editor de n8n solo en `127.0.0.1:5678`; Nginx no publica `/rest/`, `/n8n/` ni `/webhook/` (404); la API REST directa sin sesión responde 401; `N8N_USER_MANAGEMENT_JWT_SECRET` propio. Pendiente en producción: `N8N_SECURE_COOKIE=true`, IP permitida/VPN y contraseña larga. |
| 2 | Claves API fuera del navegador | **Hecho F2 (local)**: `web/` (29 archivos) sin claves, cabeceras secretas ni URLs de n8n; solo referencia `/api/reserva` y `/api/empleo`; secretos en `.env` ignorado y en credenciales cifradas de n8n; historial y árbol sin los valores actuales de `.env`; imagen Nginx sin la clave. |
| 3 | Proteger la base de datos | **No aplica hoy (CSV de F2 probado)**: sin base de datos tradicional; CSV enmascarado en el volumen privado `n8n_data`, fuera de `web/` y de la imagen Nginx, sin URL pública. n8n no conserva ejecuciones con PII al terminar (ver sección 4). |
| 4 | Forzar HTTPS | **Pendiente de producción**: 301 + HSTS + certificado. En local se usa HTTP y no se envía HSTS (comprobado). |
| 5 | Hashear contraseñas | **No aplica hoy**: sin contraseñas de usuarios; la del editor de n8n la gestiona n8n. |
| 6 | Validar en el servidor | **Parcial F2 (reserva probada; F3 pendiente)**: 109 comprobaciones directas al workflow y 46 de éxito/XSS por Nginx; inválidos → 400 JSON sin correos ni filas; Nginx valida método, `Content-Type` y tamaño. |
| 7 | XSS | **Hecho F2 (local)**: CSP estricta en Nginx en todas las respuestas (una sola en los 200 tras ocultar la de n8n); `<script>` en mensaje → 200, HTML de correos escapado, CSV con `[omitido: N caracteres]`; frontend real sin ejecutar scripts. |
| 8 | Registrar y vigilar | **Parcial F2**: logs de Nginx sin query string, User-Agent ni cuerpos; logs de n8n con `peticion`, campos fallidos y código, sin PII completas; honeypot deja `WARN`. Sin SIEM ni alertas automáticas: vigilancia manual. |
| 9 | Blindar administración | **Hecho F2 (local)**: 28 rutas internas → 404; `/api/otra`, `/api/reserva/` y `/api/empleo` → 404 JSON; solo existe `location = /api/reserva` como proxy a n8n. En producción, editor tras IP/VPN. |
| 10 | Consultas parametrizadas | **No aplica hoy**: sin SQL ni ORM. |
| 11 | Variables de entorno | **Hecho F2 (local)**: `.env` ignorado, `.env.example` con marcadores, variables de n8n revisadas y `EXECUTIONS_DATA_PRUNE=false` tras el hallazgo de la sección 4. |
| 12 | Límite de peticiones | **Hecho F2 (local)**: `limit_req` 5r/m + burst 3; ráfaga de 6 POST → `400,400,400,400,429,429` JSON con `Retry-After: 60`; `GET /` sigue 200. |
| 13 | Restringir CORS | **Hecho F2 (local)**: sin `Access-Control-Allow-*` en web, API, errores, honeypot ni `OPTIONS` (405); las cabeceras CORS `*` de n8n se ocultan en Nginx (corregido en #6). |
| 14 | Cabeceras de seguridad | **Hecho F2 (local, sin HSTS)**: CSP, `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, COOP y CORP en HTML, CSS, JS, imágenes y errores; `Server: nginx` sin versión. HSTS pendiente de producción. |
| 15 | Cookies de sesión | **No aplica hoy en la web** (0 cookies; Nginx limpia `Cookie` al proxy); en producción, `N8N_SECURE_COOKIE=true` para el editor. |
| 16 | CSRF / secreto Nginx–n8n | **Hecho F2 (local)**: `X-Api-Key` la inyecta Nginx y sobrescribe la del cliente (`falsa` + `{}` → 400; `falsa` + válido → 200); directo sin clave o con la clave antigua → 403. |
| 17 | Caducidad de recuperación | **No aplica hoy**: sin cuentas ni recuperación de contraseña. |
| 18 | Límite de archivos | **Parcial F1 (F3 pendiente)**: el cliente valida extensión y 5 MB; `/api/empleo` responde 404 JSON (aún no existe); MIME/firma/tamaño en servidor es de la fase 3. |
| 19 | Precios y pagos | **No aplica hoy**: sin pagos. |
| 20 | Depuración apagada | **Parcial F2; pendiente de producción**: `N8N_LOG_LEVEL=info`, errores genéricos sin trazas ni nodos, `server_tokens off`, Mailpit solo en local; en producción hay que dejar Mailpit fuera. |
| 21 | Dependencias vulnerables | **Parcial F2**: imágenes fijadas por versión y sin nodos comunitarios; **Dependabot no está configurado** y no se ha pasado `docker scout` ni `trivy` en esta tarea. |
| 22 | Quitar paquetes que no se usan | **Hecho F1**: web sin librerías, CDN ni fuentes externas; n8n sin nodos de terceros. |
| 23 | Buscar archivos expuestos | **Hecho F2 (local)**: 28 rutas internas → 404; solo `web/` en la imagen Nginx (29 archivos de frontend + `50x.html` base); 0 CSV en la imagen; `legacy/` sin cambios. |
| 24 | Secretos en el historial git | **Parcial F2**: `git log --all -p` y árbol de trabajo sin los valores actuales de `.env`; sin patrones evidentes de claves; `gitleaks` no está instalado y no se ha pasado; falta revisión final antes de publicar. |
| 25 | Revocar y cambiar claves | **Hecho F2 (probado en local)**: rotación de `API_KEY_RESERVA` el 29-dic-2026 (sección 5): la clave antigua deja de servir (403) y la nueva funciona por Nginx (200). |
| 26 | Revisión a fondo | **Parcial F2**: este informe; falta la revisión final previa a publicar (HTTPS/HSTS, IP/VPN del editor, SMTP real, Dependabot/escaneo, historial). |
| 27 | Probar protecciones e informe | **Parcial F2**: informes F1 y F2 con pruebas reales; F3 (CV) y producción pendientes. |

## 2. Pruebas ejecutadas y resultados

Todas las baterías se ejecutaron con scripts temporales de Python en `%TEMP%` (fuera del
repositorio) contra los servicios reales; los datos fueron ficticios. Los recuentos son los
resultados reales de la última ejecución de cada batería.

| Batería | Fecha | Resultado | Qué cubre |
|---|---|---|---|
| HTTP por Nginx | 28-dic-2026 | **76 / 0 fallos** | MIME y cabeceras de seguridad en HTML, CSS, JS e imágenes; ausencia de HSTS local; CORS en web, API, errores, honeypot y `OPTIONS`; métodos `GET`, `OPTIONS`, `PUT`, `DELETE`, `PATCH` → 405 JSON con `Allow: POST`; 28 rutas internas → 404; `/api/otra`, `/api/reserva/`, `/api/empleo` → 404 JSON; JSON inválido/vacío/`null`/array/primitivos → 400 JSON; `text/plain` y formulario → 415; cuerpo de 17.008 B → 413; `X-Api-Key: falsa` + `{}` → 400; honeypot con `Origin` → 200 genérico sin CORS, sin fila, sin correos y sin PII en logs; ráfaga de 6 POST → 4 pasan y 2 reciben 429 con `Retry-After: 60`; `GET /` sigue 200. |
| Validación directa a n8n | 28-dic-2026 | **109 / 0 fallos** | Autenticación directa: sin clave o con clave falsa → 403 (`Authorization data is wrong!`); JSON mal formado directo → 422 propio de n8n (documentado); unos 90 casos inválidos de todos los campos (longitudes, tipos, listas blancas, coherencia especialidad/médico, fechas, franjas, `privacidad`, email con salto de línea interno, caracteres de control, etc.) → 400 exacto sin efectos. |
| Éxito y XSS por Nginx | 28-dic-2026 | **46 / 0 fallos** | Reserva válida con `X-Api-Key: falsa`, campo desconocido ignorado y franjas desordenadas normalizadas; código `SV-XXXXXX`; fila CSV de 10 columnas enmascarada; 2 correos (From, Reply-To, asuntos, texto y HTML, aviso de que no es cita confirmada y de mutua ficticia); XSS `<script>alert(1)</script>` en `mensaje`: HTML escapado (`&lt;script&gt;`, `&amp;`, `&quot;`, `&#39;`) y CSV con `[omitido: N caracteres]`; `mensaje` omitido, `null` y fecha de hoy → 200; logs de n8n y Nginx sin PII ni clave. |
| Fallos controlados | 29-dic-2026 | **16 / 0 fallos** | Mailpit parado → 502 JSON exacto con cabeceras, CSP única y sin CORS; CSV 26→26 y, al reiniciar Mailpit, 34→34 correos. CSV en solo lectura → 502 exacto, CSV sin cambios (26 líneas) y Mailpit 34→36 (los 2 correos ya habían salido). n8n parado → 502 exacto, `GET /` sigue 200, CSV 26 y Mailpit 36. Logs nuevos sin PII ni clave. Ejecuciones de n8n: `(0,0) → (0,0)` (ver sección 4). |
| Rotación de `API_KEY_RESERVA` | 29-dic-2026 | **17 / 0 fallos** | Exportar/importar la credencial Header Auth sin imprimir valores, actualizar `.env`, reiniciar n8n y recrear Nginx, `nginx -t`; clave antigua directa → 403; sin clave → 403; reserva por Nginx con la clave nueva → 200 (`SV-379TXS`), CSV 26→27, Mailpit 36→38 y ejecuciones `(0,0) → (0,0)`. |
| Comprobaciones estáticas y de secretos | 29-dic-2026 | **24 / 0 fallos** | `.env` no versionado y sí ignorado; sin CSV/BD/logs versionados; `legacy/` sin cambios; `git log --all -p` y árbol de trabajo sin los valores actuales de `N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET` y `API_KEY_RESERVA`; sin patrones evidentes de claves; `web/` sin claves ni URLs internas; JSON exportado sin credenciales ni secretos y **coincide con el workflow activo** (sin credenciales/`webhookId`); logs actuales sin secretos ni PII; imagen Nginx sin la clave ni CSV; CSV con cabecera de 10 columnas. |
| Extremo a extremo en navegador real | 28-dic-2026 | **OK** (2 escenarios) | Ver sección 3. |
| Validador del repo | 29-dic-2026 | **8 OK, 0 avisos, 0 fallos** | `python -X utf8 scripts/validar.py`; también `git diff --check` y `docker compose config --quiet` sin errores. |

Aclaraciones de resultados que conviene no malinterpretar:

- **Email con salto de línea final**: en la primera pasada de la batería de validación, un
  email con `\n` al final se aceptó porque el servidor aplica `trim` (la spec 02 lo pide así) y
  creó una reserva ficticia (`SV-FQXZY9`). No es un fallo: se cambió el caso a un salto de
  línea **interno**, que sí se rechaza, y la batería se repitió con 109/0 sin efectos.
- **CSV con slugs**: `especialidad` y `medico` se guardan como slug (`cardiologia`,
  `cardiologia-fernandez`), no como el nombre visible. Es lo acordado en la spec 02 y el
  contrato de datos.
- **JSON mal formado directo a n8n**: en `127.0.0.1:5678` n8n responde 422 antes de ejecutar
  el workflow; a través de Nginx se convierte en el 400 JSON del contrato. El navegador nunca
  llama al puerto 5678.
- **Códigos `SV-XXXXXX` en logs**: el workflow registra el código de referencia en sus avisos
  `INFO` por diseño (spec 02, 4.4); no es un dato personal. Los nombres, apellidos, emails,
  teléfonos y mensajes completos no aparecen en los logs.

## 3. Prueba de extremo a extremo en el navegador real

Se usó `http://127.0.0.1:8080/reservaOnline.html` (el frontend real servido por Nginx), con
datos ficticios.

### 3.1. Éxito

- Reserva ficticia de Dermatología con la Dra. Cervantes para el 30-dic-2026 → HTTP 200 y
  código `SV-PNSDGS`.
- La alerta `#reserva-exito` tiene `role="status"` y `tabindex="-1"`, recibe el foco, es
  visible y muestra el código.
- El formulario queda limpio y `fecha.min` vuelve a la fecha de hoy (`2026-12-28`).
- CSV: 25 → 26 líneas; Mailpit: 30 → 32 mensajes (acuse + aviso interno).
- En la pestaña de red: `POST /api/reserva` → 200, **una sola CSP**, sin cabeceras
  `Access-Control-Allow-*`, sin `X-Api-Key` en las cabeceras que ve el navegador y consola
  vacía.

### 3.2. Error del servidor mostrado en la web

- Se añadió solo en el DOM una opción falsa de médico (`cardiologia-falsa`) para que el
  cliente la aceptara y el servidor la rechazara.
- El servidor respondió 400 JSON y la web mostró `#reserva-error` con `role="alert"`, foco,
  visible y el texto exacto: «Revisa los datos del formulario. Si el problema continúa,
  escríbenos a Safevita.info@mutuasafevita.es.»
- Sin detalles internos (ni nodos, ni trazas, ni nombres de n8n); el bloque de éxito queda
  oculto y el formulario conserva lo escrito.
- CSV y Mailpit sin cambios (26 y 32); el único mensaje de consola es el
  `Failed to load resource: ... 400 (Bad Request)` esperado.

## 4. Fallos encontrados y corregidos

| # | Problema | Dónde | Por qué importaba | Corrección y comprobación |
|---|---|---|---|---|
| 1 | **CSP duplicada** en las respuestas 200: n8n añadía su propia CSP (`sandbox ... allow-scripts`) y Nginx la suya | `nginx/templates/default.conf.template`, `location = /api/reserva` | El navegador aplica las dos políticas a la vez; la respuesta no salía con la CSP única de la spec y la de n8n podía alterar el comportamiento esperado | Añadido `proxy_hide_header Content-Security-Policy;` en la location; Nginx reconstruido con `docker compose up -d --build nginx`. Comprobado que las respuestas 200 y 502 llevan exactamente una CSP (la de Nginx). |
| 2 | **CORS `*`** en las respuestas 200: si la petición llevaba `Origin`, n8n devolvía `Access-Control-Allow-Origin: *` y Nginx lo dejaba pasar | `nginx/templates/default.conf.template`, `location = /api/reserva` | Rompe el requisito de no emitir nunca `Access-Control-Allow-*` (spec 00 #13 y spec 02 4.2) | Añadidos `proxy_hide_header` para `Access-Control-Allow-Origin`, `-Credentials`, `-Headers`, `-Methods`, `-Expose-Headers` y `-Max-Age`; Nginx reconstruido. Comprobado 0 cabeceras CORS en web, API (200/400/405/413/415/429/502), honeypot y `OPTIONS`. |
| 3 | **Ejecuciones guardadas con PII en n8n** pese a `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none` y `EXECUTIONS_DATA_SAVE_ON_ERROR=none` | `docker-compose.yml` | Tras los fallos controlados, `execution_entity`/`execution_data` pasaron de `(15,15)` a `(17,17)`: las ejecuciones 368 (fallo de Mailpit) y 369 (fallo de CSV) tenían `status="success"`, `mode="webhook"` y en `execution_data` nombre, apellidos, teléfono, email y mensaje ficticios completos | En n8n 3.7.6, con la poda activada (`EXECUTIONS_DATA_PRUNE=true`), una ejecución no guardada se marca como borrada (`deletedAt`) pero sus datos siguen en `execution_data` hasta la siguiente poda periódica (por defecto cada 15 min). Con `EXECUTIONS_DATA_PRUNE=false`, n8n llama a `deleteInFlightExecution` y **borra físicamente** la ejecución en cuanto termina. Se cambió a `false` y se quitaron `EXECUTIONS_DATA_MAX_AGE`/`EXECUTIONS_DATA_MAX_COUNT` (ya no aplican). Recreado n8n; la batería de fallos dio `(0,0) → (0,0)` y la reserva de éxito de la rotación también. |

Notas del fallo 3:

- Antes de corregirlo se comprobó que las filas de esas ejecuciones desaparecieron de la base
  interna al pasar la poda periódica; aun así, durante ese rato los datos personales
  ficticios estuvieron almacenados, que es justo lo que se quiere evitar.
- Con `EXECUTIONS_DATA_PRUNE=false` **no hay poda automática de nada**: las ejecuciones que no
  se guardan se borran al terminar, pero si alguien ejecuta el workflow manualmente desde el
  editor de n8n, esa ejecución manual sí se guarda y ya no se poda sola. En local se usa
  siempre con datos ficticios; si se hacen pruebas manuales, conviene borrarlas a mano.
- Residual: mientras una ejecución está en curso, n8n 3.x la inserta en su base interna con
  los datos de entrada y la borra al terminar. Con la configuración actual esa ventana es la
  duración de la propia ejecución (no horas); no se ha medido ni eliminado esa ventana
  transitoria. Es una limitación de n8n que conviene revisar en producción.

## 5. Rotación de `API_KEY_RESERVA` (requisito 25)

Probada el **29 de diciembre de 2026** en local, sin imprimir ningún valor:

1. Se generó una clave nueva con `secrets.token_urlsafe(32)` (43 caracteres URL-safe) y se
   leyó la antigua de `.env` en memoria (48 caracteres).
2. Se exportó **solo** la credencial Header Auth `SafeVita - Reserva X-Api-Key`
   (`n8n export:credentials --id=... --decrypted --output=/tmp/cred_header.json`) a un archivo
   temporal dentro del contenedor, se cambió su `data.value` con un script que leyó la clave
   por la entrada estándar (sin argumentos de línea de comandos), se importó
   (`n8n import:credentials --input=...`) y se borraron tanto el JSON temporal como el script
   auxiliar.
3. Se actualizó la línea `API_KEY_RESERVA` de `.env` (sin tocar el resto), se reinició n8n
   (para descartar cachés de credenciales) y se recreó Nginx
   (`docker compose up -d --force-recreate nginx`) para que `envsubst` inyectara la clave
   nueva.
4. `nginx -t` correcto; n8n y Nginx en `healthy`.
5. Pruebas: `POST` directo al webhook de n8n con la clave **antigua** → 403; sin clave → 403;
   reserva válida a través de Nginx (`POST /api/reserva`, con `Origin` externo y
   `X-Api-Key: falsa` del cliente) → 200 con código `SV-379TXS`, CSP única y sin CORS;
   CSV 26→27 líneas; Mailpit 36→38 mensajes; ejecuciones `(0,0) → (0,0)`.
6. `.env` contiene la clave nueva y ya no la antigua; la clave antigua no estaba en ningún
   archivo versionado ni en el historial de git.

Queda pendiente para producción repetir el procedimiento con el SMTP real y la contraseña del
editor de n8n, y anotar fecha y causa si alguna vez hay que rotar por un incidente.

## 6. Riesgos y limitaciones que siguen abiertos

1. **No hay transacción entre correos y CSV.** Si falla la escritura del CSV después de enviar
   los correos, la persona recibe un 502 genérico y el CSV no cambia, pero los dos correos ya
   salieron (comprobado: Mailpit 34→36 con CSV en solo lectura). No se puede deshacer un
   correo enviado; se acepta y se documenta.
2. **Ventana transitoria de ejecución en n8n** (sección 4): mientras la ejecución está en
   curso existe una fila en la base interna de n8n con los datos de entrada; al terminar se
   borra físicamente. No se ha medido la duración exacta de esa ventana.
3. **Ejecuciones manuales del editor de n8n**: se guardan y, con la poda desactivada, no se
   borran solas. No usar datos reales nunca; borrarlas a mano si se hacen pruebas.
4. **Límite de peticiones por IP en memoria**: `limit_req`/`limit_conn` usan la IP de la
   conexión; un reinicio o recarga de Nginx reinicia los contadores. En producción, detrás de
   un proxy o CDN, habrá que configurar bien la IP real (`real_ip`/`X-Forwarded-For`).
5. **Sin HTTPS ni HSTS en local**: es HTTP a propósito en `127.0.0.1`; la redirección 301,
   HSTS, `N8N_SECURE_COOKIE=true`, el editor tras IP/VPN y el SMTP real son de la issue #10
   (producción).
6. **Dependencias**: imágenes fijadas por versión, pero **no hay Dependabot** configurado en
   `.github/` y no se ha ejecutado `docker scout` ni `trivy`; `gitleaks` no está instalado.
7. **Búsqueda de secretos**: se hizo con búsqueda propia y `git log --all -p`; falta repetirla
   con una herramienta dedicada antes de publicar.
8. **CSV**: guarda slugs de especialidad y médico, email enmascarado (primera letra y dominio),
   teléfono enmascarado (últimos 3 dígitos) y mensaje como `[omitido: N caracteres]`; no guarda
   nombre ni apellidos. Vive en `n8n_data` por decisión del autor. Dos escrituras simultáneas
   podrían pisarse (limitación aceptada para la demo).
9. **Navegadores**: el extremo a extremo se hizo en Edge/Chromium; no se ha probado Firefox,
   Safari, móvil físico ni lector de pantalla.
10. **Fase 3**: `/api/empleo` sigue devolviendo 404 JSON; la validación de archivos (extensión,
    MIME, firma mágica, tamaño, nombre) y su clave son de la fase 3.
11. **Aviso de privacidad**: sigue siendo una demo honesta, no un documento legal (RGPD, ENS,
    ISO 27001 fuera de alcance).

## 7. Cómo reproducir las comprobaciones de la fase 2

Desde la raíz del proyecto, con Docker Desktop arrancado y el `.env` local preparado:

```powershell
# 1) Levantar o reconstruir y comprobar salud
docker compose up -d --build
docker compose ps

# 2) Validador obligatorio
python -X utf8 scripts/validar.py

# 3) Cabeceras y CORS
curl.exe -I http://127.0.0.1:8080/
curl.exe -i -X OPTIONS http://127.0.0.1:8080/api/reserva -H "Origin: https://ejemplo.com"
curl.exe -i -X POST http://127.0.0.1:8080/api/reserva -H "Content-Type: application/json" -H "Origin: https://ejemplo.com" -d "{}"

# 4) Acceso directo a n8n sin clave (debe ser 403) y JSON mal formado por Nginx (400)
curl.exe -i -X POST http://127.0.0.1:5678/webhook/reserva -H "Content-Type: application/json" -d "{}"
curl.exe -i -X POST http://127.0.0.1:8080/api/reserva -H "Content-Type: application/json" -d "{"

# 5) Reserva válida por Nginx (con datos ficticios) y revisar CSV/Mailpit
& 'C:\Program Files\Git\bin\bash.exe' scripts/prueba_reserva.sh web
docker compose exec -T n8n cat /home/node/.n8n/safevita/reservas.csv
# Mailpit: http://127.0.0.1:8025

# 6) Rutas internas (deben ser 404)
foreach ($r in @("/.env","/.git/config","/webhook/reserva","/rest/login","/n8n/","/metrics","/legacy/v1-bootstrap/indexMutuaB.html","/specs/00-seguridad.md","/docs/ai-log.md")) {
  curl.exe -s -o NUL -w "$r -> %{http_code}`n" "http://127.0.0.1:8080$r"
}

# 7) Ejecuciones de n8n tras una reserva o un fallo (deben ser 0,0)
docker compose exec -T n8n node -e "const {DatabaseSync}=require('node:sqlite'); const db=new DatabaseSync('/home/node/.n8n/database.sqlite',{readOnly:true}); console.log(db.prepare('SELECT COUNT(*) AS n FROM execution_entity').get().n + ',' + db.prepare('SELECT COUNT(*) AS n FROM execution_data').get().n)"
```

- La prueba de extremo a extremo se hace abriendo `http://127.0.0.1:8080/reservaOnline.html`,
  rellenando una reserva ficticia y comprobando la alerta de éxito, el CSV y Mailpit; el error
  se puede forzar enviando un valor fuera de lista con `curl` o desde la consola del
  navegador.
- La rotación de `API_KEY_RESERVA` se reproduce siguiendo la sección 5 (sin imprimir valores)
  y comprobando que la clave antigua da 403 y la nueva funciona.
- Las baterías completas (76, 109, 46, 16 y 17 comprobaciones) se ejecutaron con scripts
  temporales de Python fuera del repositorio; no se versionan. El repositorio conserva
  `scripts/prueba_reserva.sh` y `scripts/validar.py`. Los resultados y los casos concretos
  quedan anotados en las secciones 2 y 3 y en `docs/ai-log.md`.
