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

Leyenda de la columna **Estado**: `Hecho F1` (ya existe y se ha probado en la fase 1),
`Parcial F1` (hay una parte hecha y el resto tiene fase asignada), `F2`, `F3`,
`Prod` (puesta en producción) o `No aplica`. La columna **Tipo**: `Aplica`,
`Adaptado` (existe el riesgo pero se resuelve de otra forma) o `No aplica`.

| # | Requisito | Tipo | ¿Cómo se cumple / por qué no aplica? | Fase | Estado |
|---|---|---|---|---|---|
| 1 | Autenticación sólida | Adaptado | No hay login de usuarios. La única autenticación es el editor de n8n: contraseña larga, propietario único, `N8N_USER_MANAGEMENT_JWT_SECRET` propio y `N8N_SECURE_COOKIE=true` en producción. El editor no se publica en Nginx (solo accesible desde localhost o VPN/IP permitida). | F2, Prod | F2 |
| 2 | Claves API fuera del navegador | Aplica | `web/` no contiene ninguna clave, token ni URL de n8n. El frontend solo llama a `/api/...` del mismo origen. Los secretos viven en `.env` (ignorado por git) y los consume n8n/Nginx; el repo solo tendrá `.env.example`. | F1 (revisado), F2 | Parcial F1 |
| 3 | Proteger la base de datos | No aplica | No hay base de datos. El CSV de reservas de F2 vive en el volumen privado `n8n_data` (`/home/node/.n8n/safevita/reservas.csv`), fuera de `web/`, sin URL pública y con los datos enmascarados de la spec 02. Si en F3 se usa hoja o CSV, será privado, en un volumen privado (n8n o equivalente), fuera de `web/` y sin URL pública. | F2 (CSV), F3 si aplica | No aplica hoy |
| 4 | Forzar HTTPS | Aplica | En producción: redirección 301 de HTTP a HTTPS, HSTS (`max-age=31536000; includeSubDomains`), certificado gestionado por el proveedor o Let's Encrypt. En local se usa HTTP y se documenta que es solo desarrollo. | Prod | Prod |
| 5 | Hashear contraseñas | No aplica | No hay contraseñas de usuarios. La única contraseña (panel n8n) la gestiona n8n con bcrypt. Si algún día hay login propio, se usará argon2id o bcrypt con coste alto. | — | No aplica hoy |
| 6 | Validar en el servidor | Aplica | F1 valida en el navegador solo por comodidad; **la validación real va en n8n** (nodo Code): campos obligatorios, longitudes, formato de email/teléfono/fecha, listas blancas de especialidad, médico y puestos, coherencia entre campos y `privacidad === true`. Rechazo con HTTP 400 y `{ ok: false, mensaje }`. | F2, F3 | F2/F3 |
| 7 | Proteger del XSS | Aplica | F1: JS propio usando solo `textContent` y `setAttribute`; sin `innerHTML`, sin scripts inline, sin manejadores `on*`, sin `style` inline, sin `eval`. F2: CSP estricta en Nginx (`default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `connect-src 'self'`, `form-action 'self'`, `base-uri 'none'`, `frame-ancestors 'none'`, `object-src 'none'`), validación por lista blanca en n8n y escape de los datos del usuario al montar los correos HTML. | F1 (frontend), F2 (CSP + servidor) | Parcial F1 |
| 8 | Registrar y vigilar actividad sospechosa | Adaptado | F1 no tiene backend ni logs propios. F2: logs de Nginx (access/error) y de n8n a nivel `info`, sin cuerpos de petición ni datos personales completos (el flujo enmascara email/teléfono/mensaje antes de registrar). Vigilancia manual: revisar intentos con honeypot relleno, errores 400/429 y picos de peticiones. No hay SIEM ni alertas automáticas: se dice claramente. | F2 | F2 |
| 9 | Blindar rutas de administración | Aplica | Nginx solo expone `web/` y dos `location` POST (`/api/reserva`, `/api/empleo`). Todo lo demás (`/webhook/`, `/rest/`, `/n8n/`, `/metrics`...) responde 404 desde fuera. n8n escucha en la red interna (en local `127.0.0.1:5678`); en producción el editor se protege con IP permitida/VPN. | F2 | F2 |
| 10 | Consultas parametrizadas | No aplica | No hay SQL ni ORM. Si se añadiera una base de datos, se usarían consultas parametrizadas o un ORM; nunca concatenar cadenas. | — | No aplica hoy |
| 11 | Revisar variables de entorno | Aplica | `.env` en `.gitignore`; `.env.example` documenta cada variable con valores de ejemplo. En n8n: `N8N_BLOCK_ENV_ACCESS_IN_NODE=true` (sin acceso a variables desde expresiones), `N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true`, `N8N_DIAGNOSTICS_ENABLED=false`, `N8N_HIRING_BANNER_ENABLED=false`. Revisión en el informe final. | F2, Prod | F2 |
| 12 | Límite de peticiones | Aplica | Nginx: `limit_req_zone` por IP sobre `/api/` (valores concretos en la spec 02) y `limit_conn`; 429 con `Retry-After`. n8n Community no trae rate limit por webhook, por eso se limita en Nginx. F1 ya incluye honeypot `website` en ambos formularios. | F1 (honeypot), F2 (Nginx) | Parcial F1 |
| 13 | Restringir CORS | Aplica | No se emite ninguna cabecera `Access-Control-Allow-*`: la web y la API comparten origen. Nginx no atiende `OPTIONS` en `/api/` (405). Verificación con `curl -H "Origin: https://ejemplo.com"`. | F2 | F2 |
| 14 | Cabeceras de seguridad | Aplica | Nginx: CSP (ver #7), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` restrictiva, `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, `server_tokens off`. HSTS solo en producción. | F2 (salvo HSTS) / Prod (HSTS) | F2/Prod |
| 15 | Cookies de sesión seguras | No aplica | La web no usa cookies. Las cookies del panel n8n (fuera del alcance del usuario): `Secure` vía `N8N_SECURE_COOKIE=true` en producción, `HttpOnly` y `SameSite` por defecto de n8n. | Prod | Prod |
| 16 | Protección CSRF | Adaptado | Los webhooks son públicos y no hay sesión autenticada que robar, así que no hay CSRF clásico. Mitigaciones: mismo origen, CSP, honeypot, límite de peticiones y una cabecera secreta (`X-Api-Key`) que Nginx inyecta al reenviar a n8n (el navegador no la conoce). Opcional: comprobar `Origin`. | F2 | F2 |
| 17 | Caducidad de enlaces de recuperación | No aplica | No hay cuentas ni recuperación de contraseña. | — | No aplica hoy |
| 18 | Limitar tipo y tamaño de archivos | Aplica | F1 valida en el navegador extensión (pdf/doc/docx) y 5 MB. F2/F3: Nginx `client_max_body_size 6m` solo en `/api/empleo`; n8n comprueba extensión, MIME declarado, **firma mágica** (`%PDF-`, OLE `D0 CF 11 E0`, ZIP `PK` para DOCX), tamaño y nombre saneado; el archivo nunca se guarda en `web/`, ni se ejecuta, ni se publica. | F1 (cliente), F3 (servidor) | Parcial F1 |
| 19 | Verificar precios y pagos en el servidor | No aplica | No hay pagos ni precios. | — | No aplica hoy |
| 20 | Apagar el modo depuración en producción | Aplica | `N8N_LOG_LEVEL=info`, sin `NODE_ENV=development` en producción, Mailpit no se despliega en producción, `server_tokens off`, respuestas de error sin trazas ni detalles internos. | F2, Prod | F2/Prod |
| 21 | Actualizar dependencias vulnerables | Aplica | Imágenes Docker fijadas por versión (no `latest`); Dependabot para imágenes y GitHub Actions; revisión con `docker scout cves` o `trivy` en cuanto haya Docker. La web no tiene dependencias que actualizar. | F2, mantenimiento | F2 |
| 22 | Quitar paquetes que no se usan | Aplica | F1: cero librerías (ni Bootstrap, ni jQuery, ni fuentes externas). n8n Community sin nodos de terceros salvo que una spec lo justifique. | F1 | Hecho F1 |
| 23 | Buscar archivos expuestos | Aplica | Solo se sirve `web/`. `legacy/`, `specs/`, `docs/`, `n8n-workflows/` y `.env` quedan fuera de la raíz de Nginx. Bloqueo de dotfiles, `*.md`, `autoindex off`. En F1 se verificó que el servidor local (`--directory web`) no sirve nada fuera de `web/`. Pruebas con `curl` a `/.env`, `/.git/config`, `/legacy/...` → 404/403. | F1 (revisión), F2 (Nginx) | Parcial F1 |
| 24 | Buscar secretos en el historial de git | Aplica | El repositorio aún no se ha inicializado. Antes de publicar: primer commit limpio, `.env` y `.env.*` ignorados (salvo `.env.example`), búsqueda con `grep` y `git log -p`; si `gitleaks` está instalado, pasarlo también. Si se filtra un secreto: se rota y se limpia el historial. | Antes de publicar | Parcial (sin historial aún) |
| 25 | Revocar y cambiar claves comprometidas | Adaptado | Todavía no hay claves. El informe define el procedimiento: cambiar el secreto de cabecera en `.env` y reiniciar, cambiar la contraseña del panel n8n, revocar credenciales SMTP y de proveedor, y dejar constancia de la fecha. | F2, mantenimiento | F2 |
| 26 | Revisión de seguridad a fondo | Aplica | Revisión final antes de publicar con el checklist de los 27 puntos, más las revisiones de fase que produce cada informe. | Antes de publicar | Pendiente (F1 parcial) |
| 27 | Probar protecciones e informe | Aplica | `docs/informe-seguridad-fase-1.md` recoge lo hecho y probado en F1. En F2 y F3 se añaden pruebas negativas (cabeceras, CORS, rate limit, validación servidor, archivos maliciosos) y se actualiza el informe. | F1, F2, F3 | Parcial F1 |

### Resumen de la clasificación

- **Aplican tal cual (17)**: 2, 4, 6, 7, 9, 11, 12, 13, 14, 18, 20, 21, 22, 23, 24, 26, 27.
- **Adaptados a esta arquitectura (4)**: 1, 8, 16, 25.
- **No aplican hoy (6)**: 3, 5, 10, 15, 17, 19. Se revisarán si el proyecto cambia (por ejemplo, si algún día hay login o base de datos).

> Honestidad: en la fase 1 solo están cerrados los puntos 22 y parte de 2, 7, 12, 18, 23,
> 24 y 27. El resto son compromisos para las fases 2 y 3 y para la puesta en producción;
> no deben presentarse como hechos hasta que el informe los marque como probados.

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

### Fases 2 y 3 (previstas)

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

## 7. Fuera de alcance

- Cumplimiento legal real (RGPD, ENS, ISO 27001). La política de privacidad es una versión demo honesta, no un documento legal.
- Alta disponibilidad, antivirus de subidas, SIEM o alertas 24/7.
- Protección contra ataques de red (DDoS) más allá del rate limit de Nginx; en producción se confía en el proveedor.
