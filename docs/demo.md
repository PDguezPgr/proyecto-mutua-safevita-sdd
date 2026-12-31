# Demo de la fase 3 — guion, capturas y vídeo (opción A)

- **Fecha**: 31 de diciembre de 2026
- **Issues**: #34 (guion, guía y script; PR #35 mergeada) y #36 (capturas y vídeo; rama
  `docs/36-capturas-video-demo`, PR #37)
- **Specs relacionadas**: [`03-solicitud-empleo.md`](../specs/03-solicitud-empleo.md) (fase 3) y
  [`00-seguridad.md`](../specs/00-seguridad.md); antecedente:
  [`informe-seguridad-fase-2.md`](informe-seguridad-fase-2.md)
- **Duración del vídeo adjunto**: 3:05 (la guía original preveía 2–4 minutos; hay una versión
  corta de 2:00 al final de la sección 4)
- **Estado**: guion, guía y script listos (issue #34) y **15 capturas reales + vídeo adjunto**
  en [`docs/demo/`](demo/README.md) (issue #36). Las capturas las grabó el autor en su máquina
  con la demo real; el vídeo es un montaje del agente con esas capturas, voz sintética es-ES y
  rótulos, revisado y aceptado por el autor. No hay demo simulada en el frontend.
- **Vídeo adjunto**: [`demo/demo-fase-3-safevita.mp4`](demo/demo-fase-3-safevita.mp4)
  (2,89 MB; dentro del repositorio y sin alojamiento externo)
- **Carpeta de capturas y vídeo**: [`docs/demo/`](demo/README.md) (reglas, nombres, pesos y estado)

> Mutua SafeVita es una **mutua médica ficticia**. Todo lo que aparece en la demo (nombres,
> correos, teléfonos, URLs y currículums) es inventado. No se usan datos personales reales ni
> se enseña `.env`, claves, tokens, credenciales de n8n ni notificaciones del sistema.

## 1. Qué enseña la demo y qué no

La demo enseña el recorrido real de la **solicitud de empleo con CV** de la fase 3 en el
entorno local, con los servicios de verdad (Nginx + n8n + Mailpit) y el frontend real de
`web/`, sin cambios ni simulación en el frontend:

1. El formulario "Trabaja con nosotros" relleno con datos ficticios y un PDF ficticio.
2. El envío real a `POST /api/empleo` a través de Nginx: alerta de éxito accesible, formulario
   limpio y respuesta `EMP-XXXXXX`.
3. Los **dos correos** en Mailpit: aviso interno a RRHH con el CV adjunto como
   `CV-<32 hex>.pdf` y acuse al candidato sin adjunto.
4. La fila **enmascarada** en `empleo.csv` (sin nombre, email/teléfono completos, mensaje, URL
   ni CV) y los logs `[empleo]` sin datos personales.
5. La pestaña de red: una sola CSP de Nginx, sin cabeceras CORS y **sin `X-Api-Key`** en el
   navegador.
6. Un **error forzado**: se envía `cv-falso.pdf` (extensión `.pdf`, pero cabecera `MZ` de
   ejecutable y 27 bytes); el navegador lo acepta por extensión y tamaño, y el servidor lo
   rechaza con `415` (`archivo_firma`). La web muestra la alerta de error del contrato sin
   detalles internos y conserva lo escrito. En las capturas y el vídeo el error se provoca
   con ese archivo, sin tocar el formulario ni usar la consola.
7. Comprobaciones de seguridad con `curl` (405, 415, 403 directo a n8n) y el validador del
   repositorio.

**Lo que la demo no debe aparentar**:

- No es producción: HTTPS/HSTS, editor tras IP/VPN, SMTP real y revisión final están
  pendientes en la issue #10.
- No hay antivirus ni validación completa de PDF/DOC/DOCX: solo extensión, MIME, firma,
  entradas mínimas del DOCX, tamaño y nombre.
- La validación del navegador es comodidad; la de verdad está en Nginx y n8n. Por eso el
  error forzado llega al servidor y lo rechaza él.
- En la issue #9 se documentó un **hallazgo abierto** (residuo de campos de texto en páginas
  libres/WAL del `database.sqlite` interno de n8n, sin copia del CV ni filas vivas). Está en
  [`docs/informe-seguridad-fase-3.md`](informe-seguridad-fase-3.md), sección 4.1. Si se
  menciona en el vídeo, hacerlo con honestidad: es una limitación conocida que pasa a
  producción (#10), no algo resuelto.

## 2. Antes de grabar: preparación

### 2.1. Checklist previo (5 minutos)

1. **Docker Desktop arrancado** y servicios sanos. En PowerShell, desde la raíz del repo:
   ```powershell
   docker compose ps
   ```
   Deben aparecer `nginx`, `n8n` y `mailpit` en `running` y `healthy`.
2. **Validador en verde**:
   ```powershell
   python -X utf8 scripts/validar.py
   ```
   Debe terminar con `8 OK, 0 avisos, 0 fallos`.
3. **Entorno limpio** antes de empezar (vacía Mailpit, borra `empleo.csv` de prueba y el
   `/tmp/n8nDataTableUploads` de n8n; **no toca `reservas.csv` ni la base de datos**):
   ```powershell
   python -X utf8 scripts/demo_empleo.py limpiar
   ```
4. **Ficheros ficticios listos** (PDF válido y `.exe` inerte; para el error forzado se usa una
   copia con extensión `.pdf`):
   ```powershell
   python -X utf8 scripts/demo_empleo.py preparar
   Copy-Item demo-local\cv-malicioso.exe demo-local\cv-falso.pdf
   ```
   `preparar` crea `demo-local/cv-ana-ficticio.pdf` (872 bytes, PDF válido de una página con
   la marca `MARCA-FICTICIA-DEMO-SAFEVITA-2026`) y `demo-local/cv-malicioso.exe` (27 bytes,
   cabecera `MZ` y texto ficticio; **no es un ejecutable real**). La copia
   `demo-local/cv-falso.pdf` tiene el mismo contenido inerte con extensión `.pdf`: es la que
   usaron las capturas y el vídeo para provocar el `415` real por firma. `demo-local/` está
   ignorado por git.
5. **Workflow de empleo publicado** (si `/api/empleo` diera 502, revisar la sección «Workflow
   de empleo en n8n» del [`README.md`](../README.md)). Tras un reinicio de n8n, esperar
   20–35 s a que el webhook se registre.
6. **El script de apoyo se puede repetir** tantas veces como haga falta: `limpiar` y
   `preparar` son idempotentes para estos datos de prueba.

### 2.2. Escritorio, navegador y terminal

- **Resolución**: 1920×1080 a escala 100 % es lo ideal. Vale 1366×768 si se amplía el texto
  de la terminal; las capturas incluidas se tomaron a escala nativa y el vídeo adjunto se
  montó a 1920×1080 y 15 fps.
- **Sin notificaciones**: activa *No molestar* (Win+N → *No molestar*) o desactiva las
  notificaciones en Configuración → Sistema → Notificaciones. Cierra correo, mensajería,
  Teams, actualizaciones y cualquier ventana personal.
- **Escritorio limpio**: oculta iconos (clic derecho en el escritorio → Ver → desactivar
  *Mostrar iconos del escritorio*), cierra ventanas que no se usen y deja solo lo necesario.
- **Navegador**: perfil limpio o ventana de incógnito **sin iniciar sesión** en cuentas
  personales; oculta la barra de marcadores (`Ctrl+Shift+B`); zoom al 100 % (`Ctrl+0`); una
  sola pestaña con la web y otra con Mailpit, y DevTools acoplado a la derecha o abajo cuando
  toque (`F12`). No enseñes la barra de pestañas con correos o cuentas personales.
- **Ventanas**: coloca lado a lado navegador (izquierda) y terminal (derecha) cuando se vean
  las dos a la vez. La terminal con letra grande (16–20 pt), fondo oscuro y título claro
  (`$Host.UI.RawUI.WindowTitle = "Demo Mutua SafeVita"`).
- **Terminal sin rutas personales**: al abrir PowerShell, limpia la pantalla (`cls`) y, si
  quieres evitar que se vea tu usuario de Windows en el prompt, define un prompt corto solo
  para esa ventana:
  ```powershell
  function prompt { "demo> " }
  ```
  No enseñes el historial de comandos ni abras `.env` en ningún momento.
- **No enseñes nunca**: `.env`, `docker compose config`, salidas que muestren claves,
  `docker compose logs` de credenciales, la pantalla de *Credentials* de n8n, la cuenta
  propietaria del editor de n8n (correo/avatar), tokens, cookies, `git config` con tu correo
  personal, la carpeta de usuario en el Explorador ni notificaciones.
- **Pestaña de red**: en DevTools → *Network* → filtra por `Fetch/XHR`; se verá la petición
  `empleo`. Ten cuidado de no dejar abierta la pestaña *Application* de DevTools (podría
  mostrar cookies del editor de n8n si la abriste antes).

## 3. Datos ficticios fijos de la demo

Usa **exactamente estos datos** para que el guion, las capturas y el CSV esperado coincidan.
No los cambies por datos reales.

### 3.1. Escena de éxito (Ana)

| Campo | Valor |
|---|---|
| Nombre | `Ana María` |
| Apellidos | `Fernández Martínez` |
| Población | `San Lorenzo del Pinatar` |
| Teléfono | `654 321 098` |
| Correo | `ana.fernandez@ejemplo.com` |
| Puestos | `Enfermero/a` y `Técnico/a en Informática y Sistemas` (2 casillas) |
| CV | `demo-local/cv-ana-ficticio.pdf` (872 bytes, `application/pdf`) |
| Enlace profesional | `https://www.linkedin.com/in/perfil-ficticio` |
| Hora de contacto | `09:30` |
| Franja | `Mañanas` |
| Mensaje | `Candidatura ficticia de prueba E2E en navegador real.` |
| Privacidad | casilla marcada (`acepto`) |
| Honeypot `website` | vacío (no se ve en el formulario) |

**Resultado esperado (30-dic-2026, en Chromium 152 real automatizado con `web/` sin cambios)**:

- La web muestra la alerta `#empleo-exito` con el título «Candidatura recibida» y el texto
  «Hemos recibido tu candidatura. Te hemos enviado un correo de acuse.». **El código no sale
  en la alerta**: el frontend actual muestra el mensaje y limpia el formulario; el código
  `EMP-XXXXXX` se ve en la respuesta de red, en Mailpit y en el CSV. Anota el código real
  que salga (es aleatorio; en la documentación se escribe como `EMP-XXXXXX`).
- Formulario limpio: todos los campos vacíos, casillas desmarcadas, sin archivo y botón
  habilitado otra vez con «Enviar candidatura».
- `POST /api/empleo` → **HTTP 200** (~0,6 s), cuerpo
  `{"ok":true,"codigo":"EMP-XXXXXX","mensaje":"Hemos recibido tu candidatura. Te hemos enviado un correo de acuse."}`,
  `Content-Type: application/json; charset=utf-8`.
- **Mailpit** (`http://127.0.0.1:8025/`) recibe **2 correos**, en este orden:
  1. **Aviso a RRHH** a `rrhh@mutuasafevita.es`, asunto
     `Nueva candidatura — EMP-XXXXXX — Sanitaria, Tecnológica`, con **1 adjunto**
     `CV-<32 hex>.pdf` (`application/pdf`, 872 bytes con el PDF del script) y el cuerpo con
     los datos completos, el perfil como texto (sin `<a href>`) y el mensaje.
  2. **Acuse** a `ana.fernandez@ejemplo.com`, asunto
     `Hemos recibido tu candidatura — EMP-XXXXXX`, **sin adjunto**, con el texto de acuse y el
     aviso de mutua ficticia.
- **`empleo.csv`** (1 fila de datos; cabecera de 11 columnas y fila con este aspecto, con la
  fecha real y el código real):
  ```text
  codigo,recibido_en,puestos,franjas,hora_contacto,email_enmascarado,telefono_enmascarado,mensaje_enmascarado,perfil_url_enmascarado,archivo_extension,archivo_bytes
  EMP-XXXXXX,2026-XX-XXT..:..:..+01:00,enfermeria;informatica,manana,09:30,a***@ejemplo.com,******098,[omitido: 53 caracteres],[omitido: 43 caracteres],pdf,872
  ```
  Sin nombre, apellidos, población, email/teléfono completos, mensaje, URL ni nombre
  original del CV. La fecha es ISO 8601 en `Europe/Madrid` (`+01:00` en invierno).
- **Logs de n8n** (`[empleo]`): líneas `INFO` con un id corto de petición, el código
  `EMP-XXXXXX` y los nombres de etapa; **sin valores del formulario, sin nombre original del
  CV, sin adjunto y sin contenido**. Líneas esperadas del estilo
  `[empleo] INFO solicitud validada {...}` y `[empleo] INFO candidatura preparada {...}`.
- **Red (DevTools)**: una sola `Content-Security-Policy` (la de Nginx), ninguna cabecera
  `Access-Control-Allow-*`, **sin `X-Api-Key`** en la petición ni en la respuesta, y las
  cabeceras de seguridad de Nginx (`X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, etc.).
  Consola sin mensajes.

### 3.2. Escena de error forzado (Elena)

| Campo | Valor |
|---|---|
| Nombre | `Elena Ficticia` |
| Apellidos | `Mora de Prueba` |
| Población | `San Lorenzo del Pinatar` |
| Teléfono | `600 111 222` |
| Correo | `elena.ficticia@ejemplo.com` |
| Puestos | `Enfermero/a` y `Técnico/a en Informática y Sistemas` |
| CV | `demo-local/cv-falso.pdf` (27 bytes, copia de `cv-malicioso.exe`: cabecera `MZ`, extensión `.pdf`, texto ficticio) |
| Enlace profesional | `https://www.linkedin.com/in/perfil-ficticio-error` |
| Hora de contacto | `10:15` |
| Franja | `Tardes` |
| Mensaje | `Prueba de error forzado E2E con CV no permitido.` |
| Privacidad | casilla marcada |

**Cómo se fuerza el error (sin tocar `web/`)**: `cv-falso.pdf` es una copia del `.exe`
inerte con extensión `.pdf` (sección 2.1). El navegador solo mira extensión y tamaño, así que
lo acepta; Nginx lo reenvía a n8n, que comprueba la firma mágica y lo rechaza por firma. En
las capturas y el vídeo se usa este archivo; no hace falta abrir la consola ni manipular el
DOM de la página.

> La alternativa antigua (pegar un snippet en DevTools → Console y forzar un `.exe` con
> `DataTransfer`) sigue sirviendo para probar el rechazo por extensión (`archivo_extension`),
> pero **no** es lo que muestran las capturas ni el vídeo adjuntos.

**Resultado esperado**:

- Al pulsar «Enviar candidatura», `POST /api/empleo` → **HTTP 415** (~0,3 s), cuerpo
  `{"ok":false,"mensaje":"El formato de la solicitud no es válido."}`.
- La web muestra la alerta `#empleo-error` con el título «No se ha podido enviar la
  candidatura» y el texto exacto:
  «El formato de la solicitud no es válido. Si el problema continúa, escríbenos a
  Safevita.info@mutuasafevita.es.» (mensaje del contrato más el correo de contacto que añade
  el frontend; sin trazas ni detalles internos). Foco en la alerta, `role="alert"`.
- **El formulario conserva todo lo escrito** y el archivo `cv-falso.pdf`; el botón vuelve a
  estar habilitado. La alerta de éxito sigue oculta.
- En la pestaña de red: **1 CSP**, **0 cabeceras CORS**, sin `X-Api-Key`, `Content-Type:
  application/json; charset=utf-8`. En la consola aparece **1 mensaje esperado**:
  `Failed to load resource: the server responded with a status of 415 (Unsupported Media Type)`.
- Sin correo nuevo en Mailpit, sin fila nueva en `empleo.csv`, sin archivos `CV-*` ni copias
  de `cv-falso.pdf` en el servidor (el original de `demo-local/` es local), `storage` de n8n
  vacío.
- Log de n8n: `[empleo] WARN solicitud rechazada {"peticion":"<id>","http":415,"campos":["archivo_firma"]}`.
- Access log de Nginx: `"POST /api/empleo HTTP/1.1" 415 66` (el tamaño puede variar si cambia
  el mensaje, pero el estado es 415).

## 4. Guion del vídeo montado (3:05)

El vídeo adjunto es un montaje de 17 diapositivas a partir de las 15 capturas reales y de dos
paneles con salida real del entorno local (la fila enmascarada de `empleo.csv` y los logs del
`415`). La voz es sintética en español (Microsoft Helena, es-ES), con rótulos de apoyo en
pantalla; no hay narración humana. Si se regraba con voz humana, se puede seguir esta tabla.

| Momento | Diapositiva | Qué se ve | Captura o panel |
|---|---|---|---|
| 0:00–0:11 | 01. Solicitud de empleo con CV | Portada del vídeo con la portada real de la web y el aviso de proyecto ficticio; se indica que el montaje usa capturas reales y voz sintética. | `01-portada.png` |
| 0:11–0:22 | 02. La web: Mutua SafeVita | Portada de la web y rótulo: HTML, CSS y JavaScript propios, sin librerías externas y con datos inventados. | `01-portada.png` |
| 0:22–0:36 | 03. Entorno local | Tres terminales reales: `docker compose ps` (tres servicios sanos), `scripts/validar.py` (8 OK, 0 avisos, 0 fallos) y `scripts/demo_empleo.py limpiar`. | `02-servicios.png`, `03-validar.png`, `04-limpiar.png` |
| 0:36–0:44 | 04. Trabaja con nosotros | Página real «Trabaja con nosotros»; rótulo de que la solicitud se envía a `/api/empleo`, en el mismo origen. | `05-trabaja-con-nosotros.png` |
| 0:44–0:54 | 05. Datos ficticios de Ana | Formulario con los datos inventados de Ana y los puestos Enfermería y Tecnología marcados. | `06-formulario-relleno.png` |
| 0:54–1:06 | 06. CV ficticio y envío | Formulario con `cv-ana-ficticio.pdf`, enlace profesional, hora, franja, mensaje y privacidad marcada. | `07-cv-adjunto.png` |
| 1:06–1:16 | 07. Candidatura recibida | Alerta «Candidatura recibida»; se explica que el código no sale en la alerta, sino en la respuesta, los correos y el CSV. | `08-exito.png` |
| 1:16–1:26 | 08. Mailpit: dos correos | Bandeja de Mailpit con los dos correos de la demo y el código `EMP-ATYQX7` de esta ejecución local. | `09-mailpit-bandeja.png` |
| 1:26–1:37 | 09. Aviso interno a RRHH | Aviso a RRHH con los datos ficticios, el código y el adjunto renombrado `CV-<32 hex>.pdf`. | `10-mailpit-aviso.png` |
| 1:37–1:42 | 10. Acuse al candidato | Acuse al candidato sin adjunto y aviso de que no es una oferta ni una contratación. | `11-mailpit-acuse.png` |
| 1:42–1:57 | 11. Flujo de trabajo en n8n | Workflow de empleo en n8n; se enumeran la validación de campos y CV, los correos, el registro enmascarado y la respuesta. | `12-workflow-empleo.png` |
| 1:57–2:06 | 12. Registro enmascarado | Panel de código con la salida real de `empleo.csv`: fila `EMP-ATYQX7`, email y teléfono enmascarados, mensaje y URL omitidos, `pdf`, `872`. | Panel con salida real (no es captura) |
| 2:06–2:19 | 13. Error forzado: Elena | Formulario con los datos ficticios de Elena y los puestos marcados; se explica que se usará un PDF falso con cabecera `MZ`. | `13-error-formulario.png` |
| 2:19–2:27 | 14. `cv-falso.pdf` listo para enviar | Formulario de Elena con `cv-falso.pdf`, hora, franja, mensaje y privacidad; el navegador solo mira extensión y tamaño. | `14-error-cv-falso.png` |
| 2:27–2:37 | 15. Respuesta 415 | Alerta de error del contrato; se indica que la web conserva los datos y el archivo, y que no hay correo ni fila nueva. | `15-error-415.png` |
| 2:37–2:49 | 16. Logs reales del rechazo | Panel de código con la salida real: `[empleo] WARN ... http:415 ... archivo_firma` y `"POST /api/empleo HTTP/1.1" 415 66`. | Panel con salida real (no es captura) |
| 2:49–3:05 | 17. Probado en local | Cierre con lo probado en local (685 comprobaciones, E2E de éxito y error 415), pendientes (#10 y residuo SQLite) y aviso de proyecto ficticio. | Diapositiva de cierre |

**Versión corta (2:00)**: si se regraba, puede hacerse con presentación (10 s), éxito completo
(65 s), error forzado completo (35 s) y cierre (10 s). El vídeo adjunto mantiene el recorrido
completo de 3:05.

**Consejos si se regraba**: una sola toma si es posible; si te equivocas, corta y repite la
escena. Deja 1–2 s de pausa al final de cada escena para que se lea el texto. El ratón, lento
y sin movimientos en círculo. Si algo falla (p. ej. 502 porque n8n aún no registró el webhook),
espera 20–35 s, limpia con `scripts/demo_empleo.py limpiar` y repite.

## 5. Guía muy detallada de capturas (Windows)

Las capturas son ligeras y sirven de apoyo al vídeo y al repositorio. **No las inventes ni
las simules**: las 15 incluidas se grabaron en la máquina del autor con la demo real. Esta
guía queda para rehacerlas o ampliarlas; si una captura no se puede hacer con dignidad,
sáltala.

### 5.1. Preparar la sesión de capturas

1. Ejecuta la preparación de la sección 2.1 (`docker compose ps`, `validar.py`, `limpiar`,
   `preparar`) y abre estas dos ventanas:
   - Navegador en `http://127.0.0.1:8080/solicitudTrabajo.html` (sin sesión personal, sin
     barra de marcadores, zoom 100 %).
   - Terminal PowerShell en la raíz del proyecto, letra grande, título
     `Demo Mutua SafeVita`, prompt corto (`function prompt { "demo> " }`) y `cls` antes de
     cada captura.
2. DevTools (`F12`) cerrado hasta que haga falta; cuando se abra, acoplado a la derecha o
   abajo y con la pestaña *Network* o *Console* limpia (icono 🚫 para limpiar).
3. Comprueba el escritorio: *No molestar* activado, sin notificaciones, sin iconos, sin
   ventanas personales y sin barra de tareas con aplicaciones raras (puedes ocultar la barra
   de tareas o usar el modo de pantalla completa del navegador `F11` para las capturas de la
   web; para las de terminal, recorta solo la ventana).
4. **Revisa cada captura antes de guardarla**: que no aparezcan `.env`, claves, tokens,
   credenciales, correos personales, tu nombre de usuario en rutas (`C:\Users\...`), avatares
   de cuentas, notificaciones ni pestañas ajenas.

### 5.2. Cómo capturar con Recortes (paso a paso)

1. Deja en pantalla solo lo que quieres capturar y espera a que la interfaz esté estable
   (sin animaciones ni tooltips a medias).
2. Pulsa `Win+Shift+S`. La pantalla se oscurece y aparece la barra de Recortes.
3. Elige **Rectangular** (primer icono). Arrastra desde la esquina superior izquierda de la
   zona útil hasta la inferior derecha, con un pequeño margen (8–12 px). No hace falta
   capturar toda la pantalla.
4. Suelta el ratón. Aparece una notificación «Captura de pantalla guardada»; haz clic en
   ella para abrir la captura en **Recortes** (si la notificación desaparece, abre la app
   *Recortes* y verás la captura en la lista).
5. En Recortes, pulsa **Guardar como** (icono de disquete o `Ctrl+S`), elige la carpeta
   `docs/demo/` del repositorio y escribe el nombre exacto de la tabla de la sección 5.4
   (por ejemplo `03-formulario-relleno.png`). Formato: **PNG**.
6. Si quieres señalar algo, usa el bolígrafo de Recortes con moderación (un círculo o una
   flecha en el dato importante) y guarda. No tapónes datos con recuadros opacos que parezcan
   censura rara: es mejor recortar o no mostrar esa parte.
7. Para tooltips que desaparecen o menús que se cierran, usa el **retraso** de Recortes
   (botón *Retrasar* → 3 s), prepara la pantalla y espera; o haz `Win+PrtScn` (guarda la
   pantalla completa en `Imágenes\Capturas de pantalla`), ábrela en Paint, recorta y guarda
   como PNG en `docs/demo/`.

### 5.3. Tamaño, formato y compresión

- **Tamaño**: recorta siempre a la zona útil. Ancho recomendado 1200–1600 px como máximo
  (nunca más de 1920 px). Las capturas de terminal, a 1400 px de ancho o menos.
- **Peso de las capturas**: cada captura **≤ 250 KB** (250.000 bytes) y el conjunto de
  capturas PNG de `docs/demo/` **≤ 3 MB** (3.000.000 bytes). El vídeo se mide aparte. Un PNG
  recortado de interfaz suele pesar 60–200 KB; los PNG de terminal pesan poco.
- Si una captura supera 250 KB: ábrela en Paint, recorta un poco más o redúcela al 80–90 % y
  guarda como PNG; si sigue grande, guarda como **JPEG** (calidad 85) o **WebP** (calidad 80,
  por ejemplo desde <https://squoosh.app> en el navegador), o cuantiza el PNG a 256 colores.
  Si cambias la extensión, usa el mismo nombre base (p. ej. `10-mailpit-aviso.webp`) y
  anótalo en `docs/demo/README.md` y en la tabla de la sección 5.4. Las capturas
  `01-portada.png` y `05-trabaja-con-nosotros.png` se optimizaron así (PNG de 256 colores).
- **Vídeo**: se adjunta en `docs/demo/demo-fase-3-safevita.mp4` con **≤ 4 MB** (4.000.000
  bytes), por decisión del autor y sin alojamiento externo; ver la sección 5.5. No añadas
  otros vídeos ni GIF pesados, ni capturas de pantalla completa en BMP.
- Los PNG con transparencia no hacen falta: fondo blanco o el de la app.

### 5.4. Capturas incluidas y capturas no incluidas

De las 27 capturas PNG originales de la carpeta del autor se incluyeron **15** en `docs/demo/`
con numeración secuencial `01`–`15`; las otras 12 se descartaron con los motivos de la segunda
tabla. Los nombres de la tabla son los archivos reales del repositorio y los que cita el vídeo.

| # | Archivo en `docs/demo/` | Qué muestra | Origen en `Capturas/` | Peso |
|---|---|---|---|---|
| 1 | `01-portada.png` | Portada de la web: cabecera, aviso de mutua ficticia y centros. | `2-Portada-1.png` | 187.557 B (optimizada a PNG de 256 colores; original 696.060 B) |
| 2 | `02-servicios.png` | `docker compose ps`: `nginx`, `n8n` y `mailpit` en `running` y `healthy`. | `1-Preparacion-1.png` | 13.818 B |
| 3 | `03-validar.png` | Salida de `scripts/validar.py` en la rama `docs/34-demo`: 8 OK, 0 avisos, 0 fallos. | `1-Preparacion-2.png` | 18.036 B |
| 4 | `04-limpiar.png` | Salida de `scripts/demo_empleo.py limpiar`: Mailpit vaciado, `empleo.csv` eliminado y aviso de que no se toca `reservas.csv` ni la base de datos. | `1-Preparacion-3.png` | 13.891 B |
| 5 | `05-trabaja-con-nosotros.png` | Página «Trabaja con nosotros»: cabecera, presentación y tres pasos. | `3-Trabaja con nosotros-1.png` | 67.383 B (optimizada a PNG de 256 colores; original 260.016 B) |
| 6 | `06-formulario-relleno.png` | Formulario con los datos ficticios de Ana y los puestos Enfermero/a y Técnico/a en Informática y Sistemas marcados. | `4-Trabaja con nosotros-exito-1.png` | 95.401 B |
| 7 | `07-cv-adjunto.png` | Bloque del CV con `cv-ana-ficticio.pdf`, enlace profesional, hora 09:30, franja Mañanas, mensaje, privacidad marcada y botón «Enviar candidatura». | `4-Trabaja con nosotros-exito-2.png` | 64.903 B |
| 8 | `08-exito.png` | Alerta «Candidatura recibida» con el texto de acuse; el código no aparece en la alerta. | `4-Trabaja con nosotros-exito-3.png` | 48.891 B |
| 9 | `09-mailpit-bandeja.png` | Bandeja de Mailpit con los dos correos de la demo y el código `EMP-ATYQX7`. | `5-Trabaja con nosotros-exito mailpit-1.png` | 24.908 B |
| 10 | `10-mailpit-aviso.png` | Aviso a RRHH abierto: datos ficticios, código, mensaje, CV adjunto renombrado `CV-<32 hex>.pdf`. | `5-Trabaja con nosotros-exito mailpit-3.png` | 78.738 B |
| 11 | `11-mailpit-acuse.png` | Acuse a Ana abierto: cuerpo del acuse, código y sin adjunto. | `5-Trabaja con nosotros-exito mailpit-2.png` | 62.935 B |
| 12 | `12-workflow-empleo.png` | Workflow «Mutua SafeVita - Solicitud de empleo» publicado en n8n, con sus 15 nodos. | `8-n8n-Workflows-2.png` | 106.062 B |
| 13 | `13-error-formulario.png` | Formulario de Elena con datos ficticios y los dos puestos marcados, antes de adjuntar el CV. | `6-Trabaja con nosotros-error-1.png` | 92.337 B |
| 14 | `14-error-cv-falso.png` | Formulario de Elena con `cv-falso.pdf`, enlace, hora 10:15, franja Tardes, mensaje, privacidad y botón. | `6-Trabaja con nosotros-error-2.png` | 65.954 B |
| 15 | `15-error-415.png` | Alerta «No se ha podido enviar la candidatura» con el mensaje del contrato y el correo de contacto. | `6-Trabaja con nosotros-error-3.png` | 245.249 B |

**Total de capturas**: 15 archivos, 1.186.063 bytes (1,19 MB); la mayor es `15-error-415.png`
con 245.249 bytes. Todas cumplen ≤250 KB y el conjunto ≤3 MB. El desglose y las instrucciones
para añadir o sustituir capturas están en [`docs/demo/README.md`](demo/README.md).

**Capturas originales no incluidas** (12):

| Origen no incluido | Motivo |
|---|---|
| `1-Preparacion-4.png` | Su salida menciona `cv-malicioso.exe`; la demo final usa `cv-falso.pdf` y no se quiere mezclar. |
| `2-Portada-2.png` a `2-Portada-5.png` | Otras zonas de la portada; no aportan al recorrido y el vídeo ya usa `01-portada.png`. `2-Portada-3.png` además pesa 422.200 B (>250 KB). |
| `3-Trabaja con nosotros-2.png` a `3-Trabaja con nosotros-4.png` | Otras zonas de la página de empleo; no se usaron para mantener el vídeo ligero. |
| `7-Trabaja con nosotros-error en terminal-1.png` | Es `docker compose logs` con un error de certificado autofirmado de n8n; no muestra el `415`. |
| `7-Trabaja con nosotros-error en terminal-2.png` | Es `GET /index.html` con 200; no muestra el `415`. |
| `8-n8n-Workflows-1.png` | Lista de ejecuciones/workflows; no aporta al recorrido de empleo. |
| `8-n8n-Workflows-3.png` | Workflow de reserva (fase 2), fuera del alcance de la demo de empleo. |

El vídeo adjunto usa además **dos paneles con salida real** del entorno local (no son capturas
de pantalla ni imágenes inventadas): la fila enmascarada de `empleo.csv` y los logs del `415`
(`[empleo] WARN ... archivo_firma` y `"POST /api/empleo HTTP/1.1" 415 66`). Se hicieron así
porque las capturas `7-*` de terminal no mostraban el rechazo.

### 5.5. Vídeo de la demo: montaje adjunto y cómo rehacerlo

- **Vídeo adjunto en el repositorio**:
  [`docs/demo/demo-fase-3-safevita.mp4`](demo/demo-fase-3-safevita.mp4)
  - **Peso**: 2.893.624 bytes (2,76 MiB / 2,89 MB); SHA-256
    `36DFDE3EB257C029C1D95805FFF89295E8E5DAE7341E256266BD04D6FE128711`.
  - **Formato**: 3:05.00 de duración, 1920×1080, 15 fps, H.264 High (`yuv420p`) y audio AAC
    mono a 44,1 kHz.
  - **Contenido**: 17 diapositivas con las 15 capturas reales y dos paneles con salida real
    del entorno local (`empleo.csv` y logs del `415`).
  - **Voz y rótulos**: voz sintética en español (Microsoft Helena, es-ES) y rótulos de apoyo;
    sin narración humana. El autor lo ha visto y lo ha dado por bueno (la voz es mejorable,
    pero válida).
  - **Honestidad**: es un montaje de diapositivas a partir de capturas reales, no una
    grabación de pantalla con ratón; no se simuló el frontend ni se inventaron imágenes.
- **Decisión del autor**: el vídeo se adjunta al repositorio, **sin alojamiento externo**.
  Esta decisión sustituye la regla inicial de la issue #34 («vídeo fuera del repositorio»).
- **Límite**: el MP4 no debe superar **4 MB** (4.000.000 bytes) y se mide aparte de las
  capturas (≤250 KB cada una; ≤3 MB en total). No añadas más vídeos ni ficheros pesados.
- **Si se rehace o se sustituye** (por ejemplo, con voz humana o una grabación real):
  - Mantén el nombre `docs/demo/demo-fase-3-safevita.mp4` y actualiza todas las referencias,
    pesos y descripciones de `docs/demo.md`, `docs/demo/README.md`, `README.md` y el ai-log.
  - Mantén MP4 H.264/AAC, entre 2 y 4 minutos, 1920×1080 o 1280×720, 15–30 fps y ≤4 MB. Si
    la voz no es sintética, indícalo en `docs/demo/README.md` y en esta sección.
  - Para regrabar con captura de pantalla: Xbox Game Bar (`Win+G`), PowerPoint (*Insertar* →
    *Grabación de pantalla*) u OBS; ensaya antes, activa *No molestar*, limpia con
    `scripts/demo_empleo.py limpiar` y prepara de nuevo con `preparar`; comprueba que Mailpit
    está vacío y que no hay `empleo.csv` de prueba; no enseñes `.env`, credenciales de n8n
    ni notificaciones.
  - Reproduce el vídeo entero y comprueba que no aparecen secretos, datos personales,
    notificaciones ni ventanas ajenas; después pasa el validador.
- **Enlace externo**: no hay. El vídeo va adjunto en el repositorio y no se sube a servidores
  externos.

### 5.6. Revisión final antes de commitear capturas y vídeo

1. Revisa **una a una** las imágenes y el vídeo que vas a añadir o sustituir: ¿aparece algún
   dato real, secreto, ruta personal, notificación, correo o pestaña ajena? Si sí, bórralo y
   repítelo.
2. Comprueba nombres y pesos (las capturas y el vídeo se miden aparte):
   ```powershell
   $c = Get-ChildItem docs\demo -File -Filter *.png
   $c | Select-Object Name, Length | Format-Table -AutoSize
   "Capturas: {0}; maxima: {1} bytes; total: {2} bytes" -f $c.Count, ($c | Measure-Object Length -Maximum).Maximum, ($c | Measure-Object Length -Sum).Sum
   Get-Item docs\demo\demo-fase-3-safevita.mp4 | Select-Object Name, Length
   ```
   Cada captura ≤250 KB (250.000 bytes); total de capturas ≤3 MB (3.000.000 bytes); vídeo
   ≤4 MB (4.000.000 bytes); nombres como en la tabla 5.4 y en `docs/demo/README.md`.
3. Actualiza `docs/demo/README.md`: capturas incluidas y no incluidas, pesos, vídeo y
   decisión del autor.
4. Actualiza `docs/demo.md` si cambian el vídeo, los nombres o las reglas.
5. Ejecuta el validador y comprueba que solo cambian los archivos previstos:
   ```powershell
   python -X utf8 scripts/validar.py
   git status --short
   git diff --check
   ```
   No debe aparecer `demo-local/` (está ignorado) ni `.env`. Los PNG y el MP4 de `docs/demo/`
   sí deben estar versionados; el validador no los escanea como texto.
6. Commit y push en la rama de la issue correspondiente, sin mezclar otros temas. Ejemplo
   para esta tarea:
   ```powershell
   git add docs/demo docs/demo.md README.md specs/README.md docs/ai-log.md
   git commit -m "docs: anadir capturas y video de la demo de la fase 3 (#36)"
   git push
   ```
   Si añades capturas pesadas, con datos dudosos o un vídeo que supere el límite, no lo
   commitees: corrige o recorta antes.

## 6. Texto de narración sugerido para regrabar

Texto base para una narración con voz humana o subtítulos (unas 330 palabras; a ritmo
tranquilo dura unos 2:30–3:00 sin contar las pausas de pantalla). No es la transcripción
literal del vídeo adjunto, que usa una versión más corta con voz sintética es-ES y rótulos.
Si se usa para regrabar, enseña la pestaña de red o quita la frase correspondiente.

> **[Presentación]** Mutua SafeVita es una mutua médica ficticia: no existe y todo lo que
> vamos a ver usa datos inventados. Este es un proyecto de aprendizaje guiado por
> especificaciones, con Docker, Nginx, n8n y un frontend propio sin librerías.
>
> **[Entorno]** Aquí están los tres servicios en local: Nginx sirve la web y hace de puerta
> hacia n8n; n8n ejecuta el workflow; Mailpit captura los correos. El navegador solo habla
> con `/api/empleo`, en el mismo origen, y nunca ve la clave interna.
>
> **[Éxito]** Rellenamos el formulario «Trabaja con nosotros» con datos ficticios y adjuntamos
> un PDF inventado. Al enviar, el navegador manda un `multipart/form-data` a `/api/empleo`.
> Nginx valida método, tipo y tamaño, añade la cabecera secreta y lo reenvía a n8n. n8n
> valida todos los campos, las listas blancas y el currículum: extensión, tipo MIME, firma
> del PDF, tamaño y nombre. Si todo es correcto, genera un código `EMP-` y responde doscientos.
> La web muestra «Candidatura recibida» y limpia el formulario.
>
> En la pestaña de red se ve una sola política CSP, ninguna cabecera CORS y ninguna
> `X-Api-Key`. En Mailpit hay dos correos: primero el aviso a Recursos Humanos, con el CV
> adjunto renombrado como `CV-` más un identificador aleatorio; después el acuse al
> candidato, sin adjunto. En el CSV solo queda una fila enmascarada: sin nombre, sin correo ni
> teléfono completos, sin mensaje, sin URL y sin currículum. Los logs tampoco llevan datos
> personales.
>
> **[Error forzado]** La validación del navegador es solo comodidad. Usamos un PDF falso:
> `cv-falso.pdf`, un archivo inerte de veintisiete bytes con cabecera de ejecutable pero
> extensión `.pdf`. El navegador lo acepta porque solo mira extensión y tamaño; quien rechaza
> es el servidor, que comprueba la firma mágica: responde cuatrocientos quince con un mensaje
> genérico, sin detalles internos. La web muestra la alerta de error y conserva todo lo
> escrito. No se envía ningún correo ni se escribe ninguna fila, y el intento queda
> registrado como aviso en el log, sin datos personales.
>
> **[Cierre]** El validador del repositorio pasa sin fallos. *(Opcional: también podemos
> comprobar que un `GET` a la API responde 405, que un JSON responde 415 y que el webhook
> directo sin clave responde 403.)* La fase 3 está probada en local, con un hallazgo abierto
> documentado con honestidad: los campos de texto pueden quedar en páginas libres de la base
> interna de n8n, aunque no haya filas vivas ni copia del CV. Eso, junto con HTTPS, el correo
> real y la revisión final, queda para producción. Gracias.

## 7. Comprobaciones de seguridad para enseñar en terminal (opcional)

Si quieres añadir 20–30 segundos de comprobaciones en el cierre (o hacerlas después de
grabar, sin enseñar secretos):

```powershell
# 1) Método no permitido: 405 JSON con Allow: POST
curl.exe -i -X GET http://127.0.0.1:8080/api/empleo

# 2) Content-Type no válido: 415 JSON del contrato
curl.exe -i -X POST http://127.0.0.1:8080/api/empleo -H "Content-Type: application/json" -d "{}"

# 3) Webhook directo a n8n sin clave: 403 (el navegador nunca usa este puerto)
curl.exe -i -X POST http://127.0.0.1:5678/webhook/empleo -H "Content-Type: application/json" -d "{}"

# 4) Validador del repositorio
python -X utf8 scripts/validar.py
```

- No ejecutes `docker compose config` en pantalla: muestra los valores del entorno.
- No hace falta enseñar el límite de peticiones (429): una ráfaga de POST consume el cupo de
  la zona `api_empleo` durante un minuto y obligaría a esperar o reiniciar Nginx. Si quieres
  probarlo, hazlo **después** de grabar y con `curl` como en el informe F3.
- `curl.exe` es el de Windows; en PowerShell no uses el alias `curl` (apunta a
  `Invoke-WebRequest`). En Git Bash, usa `curl` normal.

## 8. Limpieza después de la demo

Cuando termines de grabar (o antes de repetir):

```powershell
python -X utf8 scripts/demo_empleo.py limpiar
```

Esto vacía Mailpit, borra `empleo.csv` de prueba y borra `/tmp/n8nDataTableUploads` de n8n.
**No** toca `reservas.csv`, **no** hace `VACUUM` de la base de datos de n8n y **no** borra
`demo-local/` (puedes borrar `demo-local/` a mano si ya no lo necesitas; está ignorado por
git). Si quieres dejar el entorno como estaba antes de la demo, ejecuta también
`docker compose ps` para confirmar que los tres servicios siguen `running` y `healthy`.

> Nota de honestidad: la limpieza borra los datos de prueba de Mailpit y del CSV, pero los
> campos de texto ficticios de la demo pueden permanecer en páginas libres/WAL del
> `database.sqlite` interno de n8n, igual que en las pruebas de la fase 3 (ver
> [`docs/informe-seguridad-fase-3.md`](informe-seguridad-fase-3.md), sección 4.1). Son datos
> inventados y en local; no se hace `VACUUM` de la base real.

## 9. Checklist de aceptación de la demo (opción A)

- [x] `docs/demo.md` permite reproducir la demo sin mirar otras notas: preparación, datos
      ficticios, guion, capturas una a una y vídeo.
- [x] `docs/demo/README.md` explica la carpeta, los nombres, los límites de peso y el vídeo
      adjunto.
- [x] `scripts/demo_empleo.py preparar` crea los dos ficheros ficticios en `demo-local/` y
      `limpiar` deja Mailpit y `empleo.csv` de prueba limpios sin tocar `reservas.csv` ni la
      base de datos (comprobado en la issue #34; en la #36 se añadió a mano
      `cv-falso.pdf` como copia de `cv-malicioso.exe`).
- [x] Ninguna instrucción pide enseñar `.env`, claves, credenciales de n8n, notificaciones ni
      datos reales; todos los datos son ficticios.
- [x] Las 15 capturas reales las grabó el autor en su máquina; el vídeo lo montó el agente
      con esas capturas, voz sintética es-ES y rótulos, está adjunto en `docs/demo/`
      (2,89 MB; ≤4 MB), sin alojamiento externo, y el autor lo revisó y aceptó.
- [x] `python -X utf8 scripts/validar.py` termina sin fallos; `web/` y `legacy/` sin cambios.
- [x] Pesos y contenido revisados: cada captura ≤250 KB (máximo 245.249 B), total de
      capturas 1.186.063 B (≤3 MB); las 17 diapositivas y los fotogramas del MP4 se
      revisaron y el autor vio el vídeo completo.

## 10. Qué NO hacer

- No enseñes `.env`, claves, tokens, `docker compose config`, la pantalla de credenciales de
  n8n ni el correo/avatar del propietario del editor.
- No uses datos, correos, teléfonos, CV ni URLs reales; todo es ficticio.
- No simules la demo en el frontend ni publiques una demo pública: se graba el entorno real
  en local.
- No añadas vídeos adicionales ni ficheros pesados ni alojes el vídeo en servidores externos:
  el vídeo adjunto de la demo (`docs/demo/demo-fase-3-safevita.mp4`, ≤4 MB) y las capturas
  ligeras (≤250 KB cada una; ≤3 MB en total) son la excepción aprobada por el autor.
- No conviertas la demo opción A en la opción B («un comando»): eso es fase 4 y va en otra
  issue si el autor la pide.
- No prometas producción cerrada: HTTPS/HSTS, IP/VPN del editor, SMTP real, Dependabot,
  `gitleaks` y el residuo SQLite siguen pendientes en la issue #10.
