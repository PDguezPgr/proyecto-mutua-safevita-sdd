# Demo de la fase 3 — guion y guía de capturas (opción A)

- **Fecha**: 31 de diciembre de 2026
- **Issue**: #34 (rama `docs/34-demo`)
- **Specs relacionadas**: [`03-solicitud-empleo.md`](../specs/03-solicitud-empleo.md) (fase 3) y
  [`00-seguridad.md`](../specs/00-seguridad.md); antecedente:
  [`informe-seguridad-fase-2.md`](informe-seguridad-fase-2.md)
- **Duración objetivo**: 2–4 minutos (el guion principal dura unos 3:15; hay una versión corta
  de 2:00 al final de la sección 4)
- **Estado**: guion, documentación, guía de capturas y script de apoyo listos. **Las capturas
  y el vídeo los graba el autor en su máquina**; el agente no los graba ni los simula.
- **Carpeta de capturas**: [`docs/demo/`](demo/README.md) (reglas, nombres y estado)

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
6. Un **error forzado**: se salta la validación del navegador y se envía `cv-malicioso.exe`;
   el servidor responde `415`, la web muestra la alerta de error del contrato sin detalles
   internos y conserva lo escrito.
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
4. **Ficheros ficticios listos** (PDF válido y `.exe` inerte para el error forzado):
   ```powershell
   python -X utf8 scripts/demo_empleo.py preparar
   ```
   Crea `demo-local/cv-ana-ficticio.pdf` (872 bytes, PDF válido de una página con la marca
   `MARCA-FICTICIA-DEMO-SAFEVITA-2026`) y `demo-local/cv-malicioso.exe` (27 bytes, cabecera
   `MZ` y texto ficticio; **no es un ejecutable real**). `demo-local/` está ignorado por git.
5. **Workflow de empleo publicado** (si `/api/empleo` diera 502, revisar la sección «Workflow
   de empleo en n8n» del [`README.md`](../README.md)). Tras un reinicio de n8n, esperar
   20–35 s a que el webhook se registre.
6. **El script de apoyo se puede repetir** tantas veces como haga falta: `limpiar` y
   `preparar` son idempotentes para estos datos de prueba.

### 2.2. Escritorio, navegador y terminal

- **Resolución**: 1920×1080 a escala 100 % es lo ideal. Vale 1366×768 si se amplía el texto
  de la terminal; el vídeo final será 1080p o 720p.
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
| CV | `demo-local/cv-malicioso.exe` (27 bytes, `.exe`, texto ficticio) |
| Enlace profesional | `https://www.linkedin.com/in/perfil-ficticio-error` |
| Hora de contacto | `10:15` |
| Franja | `Tardes` |
| Mensaje | `Prueba de error forzado E2E con CV no permitido.` |
| Privacidad | casilla marcada |

**Cómo se fuerza el error (solo en el DOM de la pestaña, sin tocar `web/`)**: el formulario
tiene `novalidate` y la validación del CV es JavaScript del cliente. En la pestaña
**Console** de DevTools, con la página del formulario abierta y rellena, pega y ejecuta:

```javascript
window.validarEmpleo = () => [];
const dt = new DataTransfer();
dt.items.add(new File(['MZ FICTICIO DEMO'], 'cv-malicioso.exe', { type: 'application/x-msdownload' }));
document.querySelector('#curriculum').files = dt.files;
```

(La última línea asigna el archivo al `input` del CV; el nombre `cv-malicioso.exe` aparece en
el campo. Es un fichero inerte, no un ejecutable real.)

**Resultado esperado**:

- Al pulsar «Enviar candidatura», `POST /api/empleo` → **HTTP 415** (~0,3 s), cuerpo
  `{"ok":false,"mensaje":"El formato de la solicitud no es válido."}`.
- La web muestra la alerta `#empleo-error` con el título «No se ha podido enviar la
  candidatura» y el texto exacto:
  «El formato de la solicitud no es válido. Si el problema continúa, escríbenos a
  Safevita.info@mutuasafevita.es.» (mensaje del contrato más el correo de contacto que añade
  el frontend; sin trazas ni detalles internos). Foco en la alerta, `role="alert"`.
- **El formulario conserva todo lo escrito** y el archivo `cv-malicioso.exe`; el botón vuelve
  a estar habilitado. La alerta de éxito sigue oculta.
- En la pestaña de red: **1 CSP**, **0 cabeceras CORS**, sin `X-Api-Key`, `Content-Type:
  application/json; charset=utf-8`. En la consola aparece **1 mensaje esperado**:
  `Failed to load resource: the server responded with a status of 415 (Unsupported Media Type)`.
- Sin correo nuevo en Mailpit, sin fila nueva en `empleo.csv`, sin archivos `CV-*` ni
  `*malicioso*` en disco, `storage` de n8n vacío.
- Log de n8n: `[empleo] WARN solicitud rechazada {"peticion":"<id>","http":415,"campos":["archivo_extension"]}`.
- Access log de Nginx: `"POST /api/empleo HTTP/1.1" 415 66` (el tamaño puede variar si cambia
  el mensaje, pero el estado es 415).

## 4. Guion minuto a minuto

Tiempos orientativos para la **versión principal (3:15)**. Se puede narrar con voz en off o
solo con subtítulos; el texto sugerido está en la sección 6.

| Momento | Escena | Qué se hace en pantalla | Qué se dice (resumen) | Captura prevista |
|---|---|---|---|---|
| 0:00–0:15 | 1. Presentación | Portada de la web en `http://127.0.0.1:8080/`; mover el ratón despacio por la cabecera y bajar un poco. | Qué es Mutua SafeVita (ficticia) y qué se va a enseñar: solicitud de empleo con CV de principio a fin en local. | `01-portada.png` (opcional) |
| 0:15–0:35 | 2. Entorno | Terminal: `docker compose ps` (tres servicios `running` + `healthy`). | Nginx sirve la web y hace de puerta; n8n orquesta; Mailpit captura el correo. El navegador solo habla con `/api/empleo` del mismo origen. | `02-servicios.png` |
| 0:35–1:25 | 3. Éxito: rellenar y enviar | Ir a «Trabaja con nosotros» (`/solicitudTrabajo.html`). Rellenar con los datos de Ana (sección 3.1), adjuntar `demo-local/cv-ana-ficticio.pdf`, marcar privacidad, pulsar «Enviar candidatura». | Formulario real con datos ficticios; el navegador valida por comodidad, el servidor validará de verdad. | `03-formulario-relleno.png` |
| 1:25–1:45 | 3. Éxito: resultado | Mostrar la alerta «Candidatura recibida» y el formulario limpio. Abrir DevTools → Network → `empleo` → Response (se ve `EMP-XXXXXX`); en Headers señalar 1 CSP, 0 CORS y ausencia de `X-Api-Key`. | Respuesta 200 con código; el navegador nunca ve la clave de Nginx; el formulario se limpia. Anota el código. | `04-exito.png`, `09-red-cabeceras.png` |
| 1:45–2:15 | 3. Éxito: correos y registro | Mailpit: abrir el aviso a RRHH (asunto con el código y las áreas) y su adjunto `CV-<32 hex>.pdf`; volver y abrir el acuse sin adjunto. Terminal: `docker compose exec -T n8n cat /home/node/.n8n/safevita/empleo.csv` y `docker compose logs --tail=8 n8n`. | Dos correos: aviso con el CV adjunto con nombre generado y acuse sin adjunto; CSV enmascarado y logs sin datos personales. | `05-mailpit-aviso.png`, `06-mailpit-acuse.png`, `07-csv.png`, `08-logs-n8n.png` |
| 2:15–2:55 | 4. Error forzado 415 | Recargar `/solicitudTrabajo.html`. Rellenar con los datos de Elena (sección 3.2) sin adjuntar nada aún. Abrir Console, pegar el snippet de la sección 3.2 (se ve `cv-malicioso.exe` en el campo del CV), pulsar «Enviar candidatura». | La validación del navegador es solo comodidad; forzamos un `.exe` y quien rechaza es el servidor. | `10-consola-error.png` (opcional), `11-error-415.png` |
| 2:55–3:05 | 4. Error forzado: prueba | Mostrar la alerta de error y que el formulario conserva los datos y el `.exe`. Terminal: `docker compose logs --tail=8 n8n` y `docker compose logs --tail=5 nginx` (se ve el `WARN` 415 y el access log 415). | Error genérico sin detalles internos; no se envía correo ni se escribe fila; el intento queda registrado sin datos personales. | `12-logs-415.png` |
| 3:05–3:15 | 5. Cierre | Terminal: `python -X utf8 scripts/validar.py` (resumen `8 OK, 0 avisos, 0 fallos`) y, si se quiere, los `curl` de la sección 7. Terminar en la portada o en el README. | Recordatorio honesto: queda producción (#10) y el hallazgo del residuo SQLite documentado en la fase 3; la web es ficticia y no se usan datos reales. | `13-validar.png`, `14-cierre.png` (opcional) |

**Versión corta (2:00)**: escena 1 (10 s), escena 3 completa (éxito: 65 s), escena 4 completa
(error forzado: 35 s) y cierre (10 s con `validar.py` y la frase honesta de pendientes). Sáltate
`docker compose ps`, la pestaña de red detallada y los `curl`.

**Consejos de ritmo**: una sola toma si es posible; si te equivocas, corta y repite la escena.
Deja 1–2 s de pausa al final de cada escena para que se lea el texto. El ratón, lento y sin
movimientos en círculo. Si algo falla (p. ej. 502 porque n8n aún no registró el webhook),
espera 20–35 s, limpia con `scripts/demo_empleo.py limpiar` y repite.

## 5. Guía muy detallada de capturas (Windows)

Las capturas son ligeras y sirven de apoyo al vídeo y al repositorio. **No las inventes ni
las simules**: se graban en tu máquina con la demo real. Si una captura no se puede hacer
con dignidad, sáltala; el vídeo es lo principal.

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
- **Peso**: cada captura **≤ 250 KB**; el conjunto de la carpeta `docs/demo/` **≤ 3 MB**. Un
  PNG recortado de interfaz suele pesar 60–200 KB; los PNG de terminal pesan poco.
- Si una captura supera 250 KB: ábrela en Paint, recorta un poco más o redúcela al 80–90 % y
  guarda como PNG; si sigue grande, guarda como **JPEG** (calidad 85) o **WebP** (calidad 80,
  por ejemplo desde <https://squoosh.app> en el navegador). Si cambias la extensión, usa el
  mismo nombre base (p. ej. `05-mailpit-aviso.webp`) y anótalo en `docs/demo/README.md` y en
  la tabla de la sección 5.4.
- No subas capturas de pantalla completa en BMP, ni vídeos, ni GIF pesados. El vídeo va
  **fuera del repositorio** (enlace externo).
- Los PNG con transparencia no hacen falta: fondo blanco o el de la app.

### 5.4. Lista de capturas previstas

Todas son **opcionales pero recomendadas**; con 8–10 bien hechas basta. El nombre del archivo
es el que se cita en el guion. Estado inicial: `pendiente` (lo marca el autor al añadirlas en
[`docs/demo/README.md`](demo/README.md)).

| # | Archivo previsto | Qué debe verse | Preparación y encuadre | Qué NO debe verse |
|---|---|---|---|---|
| 1 | `01-portada.png` | Portada de Mutua SafeVita con la cabecera y el aviso de que es una mutua ficticia (si cabe). | `F11` o ventana maximizada en `http://127.0.0.1:8080/`; recorta la parte superior con la cabecera o la portada completa a 1600 px de ancho. | Barra de marcadores, pestañas personales, notificaciones, avatar de cuenta. |
| 2 | `02-servicios.png` | Salida de `docker compose ps` con `nginx`, `n8n` y `mailpit` en `running` y `healthy`. | Terminal a 1400 px o menos, letra grande; ejecuta `cls` y luego `docker compose ps`; recorta desde el título de la ventana hasta la última línea de la tabla. | Prompt con `C:\Users\<tu_usuario>`; comandos anteriores con rutas personales. |
| 3 | `03-formulario-relleno.png` | Formulario de empleo con los datos de Ana, las dos casillas de puestos marcadas, `cv-ana-ficticio.pdf` en el campo del CV y la privacidad marcada; el botón «Enviar candidatura» visible. | Rellena sin enviar todavía; haz scroll para que se vea el bloque de privacidad y el botón, o captura dos mitades si hace falta (mejor una sola con zoom 80–90 % si el navegador lo permite sin perder legibilidad). | Datos reales, correo personal, notificaciones, DevTools abierto con cookies. |
| 4 | `04-exito.png` | Alerta «Candidatura recibida» con el texto «Hemos recibido tu candidatura. Te hemos enviado un correo de acuse.» y el formulario ya vacío (se vea que se limpió). | Justo después de enviar, sin tocar nada más; recorta la zona de la alerta y la parte superior del formulario vacío. | El código `EMP-XXXXXX` no está en la alerta: no lo dibujes ni lo pegues; se muestra en `09-red-cabeceras.png`. |
| 5 | `05-mailpit-aviso.png` | Mailpit con el correo «Nueva candidatura — EMP-XXXXXX — Sanitaria, Tecnológica» abierto: remitente, destinatario, asunto, cuerpo y el adjunto `CV-<32 hex>.pdf` visible. | En `http://127.0.0.1:8025/`, abre el primer correo; si el cuerpo es largo, recorta la cabecera, el inicio del cuerpo y el bloque del adjunto; no hace falta que se lea todo el texto. | Correos personales (Mailpit solo debe tener los 2 de la demo; si hay más, limpia antes con `limpiar`), direcciones reales. |
| 6 | `06-mailpit-acuse.png` | Mailpit con el acuse «Hemos recibido tu candidatura — EMP-XXXXXX» abierto: destinatario `ana.fernandez@ejemplo.com`, cuerpo de acuse y **sin adjunto**. | Abre el segundo correo; recorta cabecera, cuerpo y la zona donde se vea que no hay adjunto. | Datos personales, correos reales, notificaciones. |
| 7 | `07-csv.png` | Terminal con la cabecera y la fila de `empleo.csv`: código, fecha, `enfermeria;informatica`, `manana`, `09:30`, `a***@ejemplo.com`, `******098`, `[omitido: ...]`, `pdf`, `872`. | `cls` y luego `docker compose exec -T n8n cat /home/node/.n8n/safevita/empleo.csv`; si la línea es muy larga, usa una ventana ancha o letra algo menor (12–14 pt) para que se lea entera; recorta solo la salida. | Nombre completo, email/teléfono en claro, URL o mensaje completos (no deben estar; si aparecen, algo va mal: para y avisa). |
| 8 | `08-logs-n8n.png` | Salida de `docker compose logs --tail=8 n8n` con líneas `[empleo] INFO ...` del envío (id corto y código), sin datos personales. | `cls`; ejecuta el comando; recorta las últimas líneas del workflow de empleo. | Valores del formulario, nombres originales de archivo, `.env`, credenciales. |
| 9 | `09-red-cabeceras.png` | DevTools → Network → `empleo`: cabeceras de respuesta con una sola CSP, sin `Access-Control-Allow-*`, sin `X-Api-Key`; y en Response el JSON con `EMP-XXXXXX`. | Haz la captura justo tras el envío; si hace falta, dos capturas separadas (`09a-red-cabeceras.png` y `09b-red-respuesta.png`) y anótalo en `docs/demo/README.md`. Acopla DevTools a la derecha y recorta solo el panel de la petición. | Cookies del editor de n8n, tokens, pestañas de DevTools distintas de Network/Response, `Proxy-Authorization` si usas un proxy. |
| 10 | `10-consola-error.png` | Pestaña Console con el snippet de la sección 3.2 ejecutado y el campo del CV mostrando `cv-malicioso.exe` (opcional si ya se explica en el vídeo). | Hazla antes de pulsar «Enviar candidatura»; recorta el panel de Console y, si cabe, el campo del archivo. | Datos reales; mensajes de consola ajenos a la demo. |
| 11 | `11-error-415.png` | Alerta «No se ha podido enviar la candidatura» con el texto del contrato y el correo de contacto, el formulario conservando los datos de Elena y `cv-malicioso.exe`. | Justo después del 415; recorta la alerta y la zona del formulario con los datos y el archivo. | Datos reales; trazas o detalles internos (no los hay, pero compruébalo). |
| 12 | `12-logs-415.png` | Terminal con `[empleo] WARN solicitud rechazada {"peticion":"...","http":415,"campos":["archivo_extension"]}` y la línea de access log de Nginx `"POST /api/empleo HTTP/1.1" 415 66`. | `cls`; `docker compose logs --tail=8 n8n`; `docker compose logs --tail=5 nginx`; recorta solo esas líneas (pueden ser dos capturas o una si caben). | Datos personales, `.env`, `X-Api-Key`, query strings o User-Agent (no aparecen en el log propio). |
| 13 | `13-validar.png` | Salida de `python -X utf8 scripts/validar.py` con `Resultado: 8 OK, 0 avisos, 0 fallos` y la frase final. | `cls`; ejecuta el comando; recorta las 8 líneas `[OK]` y el resultado; evita que se vea el prompt con ruta personal. | Secretos, rutas de usuario, notificaciones. |
| 14 | `14-cierre.png` | Opcional: portada de cierre o `README.md` en el navegador/editor mostrando la sección «Estado» (sin pestañas personales). | Si no añade valor, sáltala. | Datos personales, notificaciones, correo personal en el editor. |

### 5.5. Vídeo: cómo grabarlo y dónde publicarlo

- **Duración**: 2–4 min (el guion principal son ~3:15). Resolución 1920×1080 o 1280×720,
  30 fps. Formato MP4 (H.264) o WebM.
- **Herramienta** (elige una):
  - **Xbox Game Bar** (ya viene en Windows): `Win+G` → botón *Grabar* o `Win+Alt+R`. Graba
    la ventana activa (y el micrófono si lo activas en *Configuración de captura*). Los
    vídeos se guardan en `Vídeos\Capturas`.
  - **PowerPoint**: *Insertar* → *Grabación de pantalla*; selecciona la zona y graba; luego
    *Guardar como* → MP4.
  - **OBS Studio**: si ya lo tienes; fuente *Captura de pantalla* o *Captura de ventana*,
    30 fps, salida MP4; comprueba que no se graba el escritorio con notificaciones.
- **Antes de grabar**: ensaya una vez sin grabar; activa *No molestar*; limpia con
  `scripts/demo_empleo.py limpiar` y prepara de nuevo con `preparar`; comprueba que Mailpit
  está vacío y que no hay `empleo.csv` de prueba (si lo hay, `limpiar` lo borra); sube el
  volumen de la terminal y prueba a grabar 15 s y verlos.
- **Durante**: habla despacio si narras, o deja pausas si añades subtítulos. No enseñes el
  teclado con contraseñas, ni `.env`, ni la pantalla de credenciales de n8n. Si tienes que
  mostrar la terminal, recuerda el prompt corto.
- **Al terminar**: reproduce el vídeo entero antes de subirlo y comprueba que no aparecen
  notificaciones, tu usuario de Windows, correos personales ni secretos.
- **Dónde subirlo**: **fuera del repositorio** (no se versiona el vídeo). Por ejemplo YouTube
  como *no listado*, Google Drive u OneDrive con permiso «cualquiera con el enlace». Copia el
  enlace y pégalo en el apartado «Vídeo» de este documento (sustituyendo el marcador) y en
  `docs/demo/README.md`; comprueba que el enlace abre en una ventana de incógnito.
- **Enlace en este documento** (lo pega el autor):
  - **Vídeo de la demo**: _(pendiente de grabar por el autor; pegar aquí el enlace externo)_
- No se sube el archivo de vídeo al repositorio ni a la carpeta `docs/demo/`.

### 5.6. Revisión final antes de commitear las capturas y el enlace

1. Revisa **una a una** las imágenes que vas a añadir: ¿aparece algún dato real, secreto,
   ruta personal, notificación, correo o pestaña ajena? Si sí, bórrala y repítela.
2. Comprueba los nombres y pesos:
   ```powershell
   Get-ChildItem docs\demo | Select-Object Name,Length | Format-Table -AutoSize
   ```
   Cada imagen ≤ 250 KB; suma total ≤ 3 MB; nombres como en la tabla 5.4 (o anotados en
   `docs/demo/README.md` si cambias la extensión).
3. Actualiza `docs/demo/README.md`: marca las capturas añadidas, anota las que falten o
   cambien de nombre y pega el enlace del vídeo.
4. Actualiza `docs/demo.md` si procede (por ejemplo, sustituir el marcador del vídeo; las
   capturas se citan por nombre y ya están en la tabla).
5. Ejecuta el validador y comprueba que solo cambian los archivos previstos:
   ```powershell
   python -X utf8 scripts/validar.py
   git status --short
   git diff --check
   ```
   No debe aparecer `demo-local/` (está ignorado), ni `.env`, ni vídeos.
6. Commit y push en la misma rama de la PR de la demo:
   ```powershell
   git add docs/demo docs/demo.md
   git commit -m "docs: anadir capturas y enlace del video de la demo (#34)"
   git push
   ```
   Si solo añades capturas pesadas o algo dudoso, mejor no commitearlo: la demo ya es
   completa con el guion y el vídeo.

## 6. Texto de narración sugerido

Texto para voz en off o subtítulos (unas 330 palabras; a ritmo tranquilo dura unos 2:30–3:00
sin contar las pausas de pantalla). Se puede acortar quitando las frases marcadas como
opcionales.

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
> **[Error forzado]** La validación del navegador es solo comodidad. La saltamos en la consola
> y forzamos un archivo `.exe` ficticio. Quien rechaza es el servidor: responde cuatrocientos
> quince, con un mensaje genérico, sin detalles internos. La web muestra la alerta de error y
> conserva todo lo escrito. No se envía ningún correo ni se escribe ninguna fila, y el intento
> queda registrado como aviso en el log, sin datos personales.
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

- [ ] `docs/demo.md` permite grabar sin mirar otras notas: preparación, datos ficticios,
      guion, capturas una a una y vídeo.
- [ ] `docs/demo/README.md` explica la carpeta, los nombres y el límite de peso.
- [ ] `scripts/demo_empleo.py preparar` crea los dos ficheros ficticios en `demo-local/` y
      `limpiar` deja Mailpit y `empleo.csv` de prueba limpios sin tocar `reservas.csv` ni la
      base de datos.
- [ ] Ninguna instrucción pide enseñar `.env`, claves, credenciales de n8n, notificaciones ni
      datos reales; todos los datos son ficticios.
- [ ] Las capturas y el vídeo los graba el autor en su máquina; el vídeo se enlaza fuera del
      repositorio y no se versiona.
- [ ] `python -X utf8 scripts/validar.py` termina sin fallos; `web/` y `legacy/` sin cambios.
- [ ] Antes de publicar el vídeo: reproducirlo entero y comprobar que no aparece ningún
      secreto, dato personal ni notificación.

## 10. Qué NO hacer

- No enseñes `.env`, claves, tokens, `docker compose config`, la pantalla de credenciales de
  n8n ni el correo/avatar del propietario del editor.
- No uses datos, correos, teléfonos, CV ni URLs reales; todo es ficticio.
- No simules la demo en el frontend ni publiques una demo pública: se graba el entorno real
  en local.
- No versiones el vídeo ni ficheros pesados; las capturas, ligeras y en `docs/demo/`.
- No conviertas la demo opción A en la opción B («un comando»): eso es fase 4 y va en otra
  issue si el autor la pide.
- No prometas producción cerrada: HTTPS/HSTS, IP/VPN del editor, SMTP real, Dependabot,
  `gitleaks` y el residuo SQLite siguen pendientes en la issue #10.
