# Spec 00 — Seguridad y clasificación de los 27 requisitos

- **Estado**: aprobada (reglas permanentes del proyecto)
- **Fase**: transversal; se completa en las fases 2, 3 y puesta en producción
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
Navegador  ──►  Nginx (HTTPS en producción)  ──►  n8n (solo red interna)
   │              ├── sirve web/ (HTML, CSS, JS, assets)      │
   │              ├── POST /api/reserva  ──►  webhook n8n ─────┤──►  correo (SMTP / Mailpit)
   │              └── POST /api/empleo   ──►  webhook n8n ─────┤──►  registro (hoja/CSV si hace falta)
   │                                                          └──►  nada más expuesto
   └── mismo origen: el navegador nunca ve la URL ni las claves de n8n
```

- **Sin base de datos** (fase 1 y 2). El CSV de reservas de la fase 2 vive en el volumen
  privado `n8n_data` (`/home/node/.n8n/safevita/reservas.csv`), fuera de `web/`, sin URL
  pública y con email, teléfono y mensaje enmascarados (spec 02). Si en la fase 3 se necesita
  registro, será una hoja de cálculo privada o un CSV en un volumen privado de n8n (por
  ejemplo `n8n_data`), nunca dentro de `web/`.
- **Sin login de usuarios** ni contraseñas propias. El único panel autenticado es el
  editor de n8n, que es herramienta de administración.
- **Sin cookies propias** en la web. Sin analítica, sin fuentes ni CDN externos.

## 3. Clasificación de los 27 requisitos

Leyenda de la columna **Estado**: `Hecho F1` / `Hecho F2` (existe y se ha probado en esa
fase, en local), `Parcial F1` / `Parcial F2` (hay una parte hecha o probada y el resto tiene
fase asignada), `Pendiente Prod` (puesta en producción, issue #10), `Pendiente F3` o
`No aplica hoy`. La columna **Tipo**: `Aplica`, `Adaptado` (existe el riesgo pero se resuelve
de otra forma) o `No aplica`.

| # | Requisito | Tipo | ¿Cómo se cumple / por qué no aplica? | Fase | Estado |
|---|---|---|---|---|---|
| 1 | Autenticación sólida | Adaptado | No hay login de usuarios. La única autenticación es el editor de n8n: en local escucha solo en `127.0.0.1:5678`, Nginx no publica `/rest/`, `/n8n/` ni `/webhook/` (404 probado) y la API REST directa sin sesión responde 401. `N8N_USER_MANAGEMENT_JWT_SECRET` propio; en producción, contraseña larga, propietario único, `N8N_SECURE_COOKIE=true` y editor tras IP permitida/VPN. | F2, Prod | Parcial F2 (local probado; falta Prod) |
| 2 | Claves API fuera del navegador | Aplica | `web/` (29 archivos revisados) no contiene ninguna clave, token, cabecera `X-Api-Key` ni URL de n8n; solo llama a `/api/reserva` y `/api/empleo` del mismo origen. Los secretos viven en `.env` (ignorado por git) y en credenciales cifradas de n8n; la imagen Nginx no contiene la clave. Historial y árbol de trabajo sin los valores actuales de `.env`. | F1 (revisado), F2 | Hecho F2 (local) |
| 3 | Proteger la base de datos | No aplica | No hay base de datos tradicional. El CSV de reservas de F2 vive en el volumen privado `n8n_data` (`/home/node/.n8n/safevita/reservas.csv`), fuera de `web/` y de la imagen Nginx (0 CSV), sin URL pública y con los datos enmascarados de la spec 02. n8n no conserva ejecuciones con PII al terminar (con `EXECUTIONS_DATA_PRUNE=false` se borran físicamente; ver informe F2). Si en F3 se usa hoja o CSV, será privado, en un volumen privado, fuera de `web/` y sin URL pública. | F2 (CSV), F3 si aplica | No aplica hoy (CSV de F2 probado) |
| 4 | Forzar HTTPS | Aplica | En producción: redirección 301 de HTTP a HTTPS, HSTS (`max-age=31536000; includeSubDomains`), certificado gestionado por el proveedor o Let's Encrypt. En local se usa HTTP a propósito y no se envía HSTS (comprobado). | Prod | Pendiente Prod (issue #10) |
| 5 | Hashear contraseñas | No aplica | No hay contraseñas de usuarios. La única contraseña (panel n8n) la gestiona n8n con bcrypt. Si algún día hay login propio, se usará argon2id o bcrypt con coste alto. | — | No aplica hoy |
| 6 | Validar en el servidor | Aplica | F1 valida en el navegador solo por comodidad; **la validación real va en n8n** (nodo Code): campos obligatorios, longitudes, formato de email/teléfono/fecha, listas blancas de especialidad, médico y puestos, coherencia entre campos y `privacidad === true`. Rechazo con HTTP 400 y `{ ok: false, mensaje }`. Probado en F2: 109 comprobaciones directas al workflow y 46 de éxito por Nginx; Nginx valida método, `Content-Type` y tamaño. Queda F3 (`/api/empleo`). | F2, F3 | Parcial F2 (reserva probada; F3 pendiente) |
| 7 | Proteger del XSS | Aplica | F1: JS propio usando solo `textContent` y `setAttribute`; sin `innerHTML`, sin scripts inline, sin manejadores `on*`, sin `style` inline, sin `eval`. F2: CSP estricta en Nginx (`default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `connect-src 'self'`, `form-action 'self'`, `base-uri 'none'`, `frame-ancestors 'none'`, `object-src 'none'`) en todas las respuestas, una sola CSP en los 200 (se oculta la de n8n), validación por lista blanca en n8n y escape de los datos del usuario al montar los correos HTML. Probado con `<script>` en `mensaje`: HTML escapado y CSV con `[omitido: N caracteres]`. | F1 (frontend), F2 (CSP + servidor) | Hecho F2 (local) |
| 8 | Registrar y vigilar actividad sospechosa | Adaptado | F1 no tiene backend ni logs propios. F2: logs de Nginx (access/error) sin query string, User-Agent ni cuerpos, y de n8n a nivel `info` con `peticion`, campos fallidos y código de referencia, sin datos personales completos; honeypot deja `WARN`. Revisados logs de éxito, fallos, XSS y rotación sin PII ni secretos. Vigilancia manual de intentos con honeypot, 400/429 y picos; no hay SIEM ni alertas automáticas. | F2 | Parcial F2 (logs probados; sin SIEM) |
| 9 | Blindar rutas de administración | Aplica | Nginx solo expone `web/` y `location = /api/reserva` como proxy a n8n. Probadas 28 rutas internas (`/.env`, `/.git/config`, `/legacy/...`, `/specs/...`, `/docs/...`, `/nginx/...`, `/n8n-workflows/...`, `/scripts/...`, `/webhook/`, `/rest/`, `/n8n/`, `/metrics`, `/healthz`, etc.) → 404; `/api/otra`, `/api/reserva/` y `/api/empleo` → 404 JSON. n8n escucha solo en `127.0.0.1:5678`; en producción el editor se protege con IP permitida/VPN. | F2 | Hecho F2 (local) |
| 10 | Consultas parametrizadas | No aplica | No hay SQL ni ORM. Si se añadiera una base de datos, se usarían consultas parametrizadas o un ORM; nunca concatenar cadenas. | — | No aplica hoy |
| 11 | Revisar variables de entorno | Aplica | `.env` en `.gitignore` (no versionado); `.env.example` documenta cada variable con valores de ejemplo. En n8n: `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, `N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`, `N8N_HIRING_BANNER_ENABLED=false`, `N8N_LOG_LEVEL=info`. En F2 se cambió `EXECUTIONS_DATA_PRUNE` a `false` tras comprobar que con la poda activa n8n 3.x retenía ejecuciones con PII (informe F2). Revisión final en producción. | F2, Prod | Hecho F2 (local; revisión final en Prod) |
| 12 | Límite de peticiones | Aplica | Nginx: `limit_req_zone` por IP sobre `/api/` (5r/m, burst 3) y `limit_conn` 10; 429 JSON con `Retry-After: 60`. Probado en F2: ráfaga de 6 POST → `400,400,400,400,429,429`; `GET /` sigue 200. n8n Community no trae rate limit por webhook. Honeypot `website` presente en ambos formularios. | F1 (honeypot), F2 (Nginx) | Hecho F2 (local) |
| 13 | Restringir CORS | Aplica | No se emite ninguna cabecera `Access-Control-Allow-*` en web, API, errores, honeypot ni `OPTIONS` (405). En F2 se detectó que n8n añadía `Access-Control-Allow-Origin: *` en los 200 con `Origin`; Nginx oculta ahora todas las cabeceras CORS de n8n. Verificado con `Origin: https://ejemplo.com`. | F2 | Hecho F2 (local) |
| 14 | Cabeceras de seguridad | Aplica | Nginx: CSP (ver #7), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` restrictiva, `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, `server_tokens off`. Verificadas en HTML, CSS, JS, imágenes y respuestas de error; HSTS no se envía en local (pendiente de producción). | F2 (salvo HSTS) / Prod (HSTS) | Hecho F2 (local, sin HSTS); HSTS pendiente Prod |
| 15 | Cookies de sesión seguras | No aplica | La web no usa cookies (0 `document.cookie`) y Nginx limpia la cabecera `Cookie` al proxy. Las cookies del panel n8n (fuera del alcance del usuario): `Secure` vía `N8N_SECURE_COOKIE=true` en producción, `HttpOnly` y `SameSite` por defecto de n8n. | Prod | No aplica hoy en la web; pendiente Prod (n8n) |
| 16 | Protección CSRF | Adaptado | Los webhooks son públicos y no hay sesión autenticada que robar, así que no hay CSRF clásico. Mitigaciones probadas en F2: mismo origen, CSP, honeypot, límite de peticiones y una cabecera secreta (`X-Api-Key`) que Nginx inyecta y sobrescribe (el navegador no la conoce). Con `X-Api-Key: falsa` por Nginx: `{}` → 400 y válido → 200; directo sin clave o con la clave antigua → 403. | F2 | Hecho F2 (local) |
| 17 | Caducidad de enlaces de recuperación | No aplica | No hay cuentas ni recuperación de contraseña. | — | No aplica hoy |
| 18 | Limitar tipo y tamaño de archivos | Aplica | F1 valida en el navegador extensión (pdf/doc/docx) y 5 MB. F2: `/api/empleo` responde 404 JSON (aún no hay proxy ni endpoint); en F3, Nginx `client_max_body_size 6m` solo en `/api/empleo` y n8n comprobará extensión, MIME declarado, **firma mágica** (`%PDF-`, OLE `D0 CF 11 E0`, ZIP `PK` para DOCX), tamaño y nombre saneado; el archivo nunca se guarda en `web/`. Probado en F2 que `web/` y la imagen Nginx no contienen CSV ni datos. | F1 (cliente), F3 (servidor) | Parcial F1 (F3 pendiente) |
| 19 | Verificar precios y pagos en el servidor | No aplica | No hay pagos ni precios. | — | No aplica hoy |
| 20 | Apagar el modo depuración en producción | Aplica | `N8N_LOG_LEVEL=info`, sin `NODE_ENV=development` en producción, Mailpit no se despliega en producción, `server_tokens off`, respuestas de error JSON genéricas sin trazas ni nombres de nodos (probadas 400/405/413/415/429/502). En local Mailpit es imprescindible; en producción queda fuera. | F2, Prod | Parcial F2 (local); pendiente Prod (fuera Mailpit) |
| 21 | Actualizar dependencias vulnerables | Aplica | Imágenes Docker fijadas por versión (no `latest`): `nginx:1.30.9-alpine`, `n8nio/n8n:3.7.6`, `axllent/mailpit:v1.35.1`; n8n Community sin nodos de terceros; la web no tiene dependencias. **Pendiente**: Dependabot no está configurado en `.github/` y no se ha ejecutado `docker scout` ni `trivy` en F2. | F2, mantenimiento | Parcial F2 (fijadas; faltan Dependabot y escaneo) |
| 22 | Quitar paquetes que no se usan | Aplica | F1: cero librerías (ni Bootstrap, ni jQuery, ni fuentes externas); validador: 0 recursos externos. n8n Community sin nodos de terceros. | F1 | Hecho F1 |
| 23 | Buscar archivos expuestos | Aplica | Solo se sirve `web/` (29 archivos de frontend en la imagen). `legacy/`, `specs/`, `docs/`, `nginx/`, `n8n-workflows/`, `scripts/` y `.env` quedan fuera de la raíz de Nginx; bloqueo de dotfiles y `*.md`, `autoindex off`. Probado en F2: 28 rutas internas → 404; 0 CSV en la imagen; `legacy/` sin cambios. | F1 (revisión), F2 (Nginx) | Hecho F2 (local) |
| 24 | Buscar secretos en el historial de git | Aplica | `.env` y `.env.*` ignorados (salvo `.env.example`). En F2: `git log --all -p` y árbol de trabajo sin los valores actuales de `N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET` ni `API_KEY_RESERVA`; sin patrones evidentes de claves; JSON exportado sin credenciales. La clave antigua de `API_KEY_RESERVA` no estaba versionada y se rotó. **Pendiente**: `gitleaks` no está instalado y no se ha pasado; revisión final antes de publicar. | Antes de publicar | Parcial F2 (revisión local; falta herramienta y revisión final) |
| 25 | Revocar y cambiar claves comprometidas | Adaptado | Procedimiento probado en local el 29-dic-2026 con `API_KEY_RESERVA`: clave nueva, cambio en `.env` y en la credencial Header Auth de n8n (export/import cifrado, archivo temporal borrado), n8n reiniciado y Nginx recreado; clave antigua directa → 403; reserva por Nginx con la nueva → 200 (`SV-379TXS`, CSV +1, Mailpit +2). Queda pendiente para producción la contraseña del panel n8n y el SMTP real. | F2, mantenimiento | Hecho F2 (probado en local) |
| 26 | Revisión de seguridad a fondo | Aplica | Informe F2 con resultados reales; falta la revisión final antes de publicar (HTTPS/HSTS, IP/VPN del editor, SMTP real, Dependabot/escaneo, historial git con herramienta). | Antes de publicar | Parcial F2 (informe F2 hecho; revisión final pendiente) |
| 27 | Probar protecciones e informe | Aplica | `docs/informe-seguridad-fase-1.md` y `docs/informe-seguridad-fase-2.md` recogen lo hecho y probado. En F2 se ejecutaron y anotaron pruebas negativas y de éxito: HTTP 76/0, validación 109/0, éxito/XSS 46/0, fallos 16/0, rotación 17/0, estáticas 24/0 y extremo a extremo en navegador real. F3 (CV) pendiente. | F1, F2, F3 | Parcial F2 (F1 y F2 hechos; F3 pendiente) |

### Resumen de la clasificación

- **Aplican tal cual (17)**: 2, 4, 6, 7, 9, 11, 12, 13, 14, 18, 20, 21, 22, 23, 24, 26, 27.
- **Adaptados a esta arquitectura (4)**: 1, 8, 16, 25.
- **No aplican hoy (6)**: 3, 5, 10, 15, 17, 19. Se revisarán si el proyecto cambia (por ejemplo, si algún día hay login o base de datos).

> Honestidad: en la fase 2 están probados en local los puntos 2, 6 (reserva), 7, 9, 11,
> 12, 13, 14 (sin HSTS), 16, 23, 25 y 27, además del 22 que ya venía de F1. Quedan como
> parciales o pendientes los puntos 1, 3 (no aplica, con CSV probado), 4, 8, 15, 18, 20, 21,
> 24 y 26; no deben presentarse como cerrados hasta que se prueben en F3 y en producción
> (issue #10). El detalle de pruebas y fallos corregidos está en
> [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md).

## 4. Reglas permanentes para todas las fases

1. **Nada de secretos en el repositorio.** `.env` se ignora; solo se versiona `.env.example` con valores de ejemplo. Ninguna clave llega al HTML, CSS o JS.
2. **Datos del usuario siempre como texto.** En JS: `textContent` y `setAttribute`; nunca `innerHTML`, `insertAdjacentHTML`, `document.write` ni `eval`. Sin scripts inline ni manejadores `on*` para que la CSP pueda ser `script-src 'self'`.
3. **Listas blancas en servidor.** Especialidades, médicos, puestos y franjas se validan contra la lista real en n8n; lo que no esté, se rechaza.
4. **El navegador solo habla con `/api/`.** n8n no se publica; Nginx inyecta la cabecera secreta y descarta las que envíe el cliente.
5. **Archivos subidos son datos hostiles.** Extensión + MIME + firma mágica + tamaño; nunca dentro de `web/`.
6. **Logs sin datos personales completos.** Enmascarar email, teléfono y mensaje antes de registrar.
7. **Errores al cliente sin detalles internos.** Mensaje en español, claro, sin trazas ni nombres de nodos.
8. **Cada fase actualiza `docs/informe-seguridad-fase-N.md`.** Si algo no se probó, no se marca `[x]`.
9. **Antes de publicar**: revisar historial git, cabeceras, archivos expuestos, CORS, rate limit, HTTPS y actualizar el informe final.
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
fase 3 y sigue pendiente. El resumen de resultados está en la sección 2 del informe F2.

### Tabla de pruebas de servidor (fases 2 y 3)

| Prueba | Cómo | Resultado esperado |
|---|---|---|
| Cabeceras de seguridad | `curl -I https://...` | CSP, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy, COOP (y HSTS en prod) |
| CORS cerrado | `curl -i -H "Origin: https://ejemplo.com" .../api/reserva` | Sin `Access-Control-Allow-Origin`; `OPTIONS` → 405 |
| Rate limit | Ráfaga de peticiones con `curl`/`for` | 429 tras el límite |
| Solo POST en `/api/` | `curl` GET, PUT, DELETE a `/api/reserva` | 405 |
| Honeypot | Enviar `website` con valor | No se procesa (respuesta genérica), se registra el intento |
| Validación servidor | Enviar JSON inválido, tipos raros, valores fuera de lista | 400 con `{ ok: false, mensaje }`, sin efectos |
| Archivos | `.exe`, `.pdf` falso (sin firma), 6 MB, nombre con `../` | Rechazo en Nginx o n8n; nada guardado en `web/` |
| Rutas internas | `curl` a `/webhook/`, `/rest/`, `/n8n/`, `/.env`, `/.git/config`, `/legacy/` | 404/403 |
| Secretos en git | `grep` + `git log -p` (+ `gitleaks` si existe) | Sin secretos |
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

## 7. Fuera de alcance

- Cumplimiento legal real (RGPD, ENS, ISO 27001). La política de privacidad es una versión demo honesta, no un documento legal.
- Alta disponibilidad, antivirus de subidas, SIEM o alertas 24/7.
- Protección contra ataques de red (DDoS) más allá del rate limit de Nginx; en producción se confía en el proveedor.
