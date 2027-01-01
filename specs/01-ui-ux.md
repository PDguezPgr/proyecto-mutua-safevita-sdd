# Spec 01 — UI/UX del frontend (fase 1)

- **Estado**: implementada (fase 1); los criterios que dependían de las fases 2 y 3 se comprobaron en local en esas fases (ver más abajo)
- **Fase**: 1
- **Depende de**: [`00-seguridad.md`](00-seguridad.md)

## 1. Objetivo

Rehacer las tres páginas de la web original (portada, reserva online y "Trabaja con nosotros")
con HTML semántico, CSS propio y JavaScript sin dependencias, de forma que sean accesibles,
seguras, rápidas y fáciles de mantener. La web nueva se sirve desde `web/` y deja la versión
original intacta en `legacy/v1-bootstrap/` como referencia.

Para quién: visitantes de la mutua ficticia (personas que buscan información y rellenan
los formularios) y el propio autor, que quiere aprender buenas prácticas.

## 2. Contexto y alcance

### Incluido en la fase 1

- Tres páginas nuevas en `web/`: `index.html`, `reservaOnline.html`, `solicitudTrabajo.html`.
- Hoja de estilos propia `web/css/styles.css` con variables y diseño responsive.
- JavaScript propio `web/js/app.js` (menú, desplegables, panel de contacto, validación y envío).
- Imágenes optimizadas y renombradas en `web/assets/` (24 archivos, 0,55 MB; antes ~13 MB).
- Formularios preparados para la fase 2: llaman a `POST /api/reserva` y `POST /api/empleo`.
  Sin backend todavía, muestran una alerta de error accesible con el correo de contacto.
- Verificación en navegador (Edge/Chromium) y con Lighthouse.

### Decisiones tomadas con el autor

- **CSS propio, sin Bootstrap.** Se eliminan también jQuery y cualquier CDN.
- **Sin tarjeta ni contraseña** en el formulario de reserva. Tampoco se piden datos de salud.
- Se mantiene el aviso de **mutua ficticia** y se reescribe la política de privacidad como
  "versión demo" honesta (qué datos se recogen, para qué, dónde van y durante cuánto tiempo).
- El carrusel original se sustituye por un *hero* con una imagen y **tres tarjetas de centros**
  (Barcelona, Madrid, Málaga), sin necesidad de JavaScript.
- Los iconos de redes sociales se descargan y se sirven en local (sin peticiones a terceros).
- **Sin cookies, sin analítica, sin almacenamiento local.**

### Fuera de alcance de la fase 1

- Backend, Nginx, Docker y workflows de n8n (fases 2 y 3).
- Pasarela de pago, área de usuario, login y solicitud directa de pruebas diagnósticas.
- Versión en otros idiomas.

## 3. Requisitos

### Funcionales

- **Portada**: hero con propuesta y dos llamadas a la acción; presentación de los tres centros;
  sección de empresa (quiénes somos, localización, instalaciones con galería, certificaciones);
  especialidades como chips que enlazan a la reserva con la especialidad preseleccionada
  (`reservaOnline.html?especialidad=cardiologia`); pruebas diagnósticas agrupadas por área;
  llamada final a la reserva; pie con contacto, horarios, redes y atribuciones.
- **Reserva online**: formulario en tres bloques (datos personales, tu solicitud, privacidad y
  envío), política de privacidad desplegable (`<details>`), panel lateral con los pasos y
  teléfono/correo de contacto. Sin contraseña ni tarjeta.
- **Trabaja con nosotros**: tres pasos ilustrados, formulario en tres bloques, 14 puestos en
  tres áreas, currículum obligatorio (PDF/DOC/DOCX, máx. 5 MB), enlace profesional opcional,
  hora y franja de contacto opcionales.
- **Comportamiento común**: menú hamburguesa en móvil, submenús desplegables con `<details>`,
  panel de contacto con `<dialog>` nativo, enlace "saltar al contenido", botón "volver arriba".

### No funcionales

- **Accesibilidad**: HTML semántico con `lang="es"`, un solo `h1` por página, jerarquía de
  encabezados sin saltos, etiquetas asociadas a todos los campos, `fieldset`/`legend` en grupos,
  mensajes de error con `role="alert"`/`aria-describedby`, foco visible, contraste AA,
  áreas táctiles de al menos ~44 px, `prefers-reduced-motion`.
- **Seguridad** (ver spec 00): sin HTML construido con datos (`textContent` y `setAttribute`),
  sin scripts ni estilos inline, sin recursos de terceros, enlaces externos con
  `rel="noopener noreferrer"`, honeypot `website` en ambos formularios.
- **Rendimiento**: sin dependencias; imágenes WebP optimizadas y con `loading="lazy"` (salvo la
  imagen principal del hero); ancho y alto declarados para evitar saltos de maquetación.
- **Responsive**: puntos de ruptura en 900 px y 620 px.

## 4. Diseño

### Paleta y tipografía

Tipografía del sistema (`system-ui`, Segoe UI, Roboto, Arial…). Colores definidos como
variables CSS en `:root`:

| Uso | Variable | Valor |
|---|---|---|
| Azul petróleo principal | `--color-primary` | `#0b4a63` |
| Azul petróleo oscuro (cabecera de pie, títulos) | `--color-primary-900` | `#07364a` |
| Verde agua (acentos, bordes, tarjetas) | `--color-teal` | `#0f766e` |
| Fondo suave verde agua | `--color-accent-soft` | `#e6f4f1` |
| Fondo general / superficies | `--color-bg` / `--color-surface` | `#f4f8f9` / `#ffffff` |
| Texto principal / secundario | `--color-text` / `--color-muted` | `#12232e` / `#4a5f6b` |
| Error / éxito | `--color-danger` / `--color-success` | `#b42318` / `#05603a` |
| Aviso "Novedad" | `--color-warn-text` sobre `--color-warn-bg` | `#7a3e00` sobre `#ffe8c2` |
| Foco sobre fondos oscuros | `--color-focus-light` | `#ffd166` |

Contrastes calculados con un script (WCAG 2.1):

| Combinación | Ratio | Requisito | Resultado |
|---|---|---|---|
| Texto sobre superficie | 16,08:1 | AA texto ≥ 4,5:1 | OK |
| Texto secundario sobre superficie / fondo | 6,69 / 6,25:1 | AA texto | OK |
| Texto secundario sobre verde agua suave | 5,91:1 | AA texto | OK |
| Blanco sobre azul principal / oscuro / verde agua | 9,66 / 12,84 / 5,47:1 | AA texto | OK |
| Verde agua sobre superficie / fondo / verde suave | 5,47 / 5,12 / 4,84:1 | AA texto | OK |
| Error sobre superficie / fondo de error | 6,57 / 6,05:1 | AA texto | OK |
| Éxito sobre fondo de éxito | 7,26:1 | AA texto | OK |
| Aviso sobre fondo de aviso | 6,98:1 | AA texto | OK |
| Foco amarillo sobre azul principal | 6,70:1 | AA texto | OK |
| Borde de campos sobre superficie / fondo | 3,68 / 3,45:1 | AA componentes UI ≥ 3:1 | OK |

### Estructura de archivos

```
web/
├── index.html
├── reservaOnline.html
├── solicitudTrabajo.html
├── css/styles.css        (~600 líneas, 8 bloques comentados)
├── js/app.js             (menú, diálogo, validación y envío)
└── assets/               24 imágenes (13 WebP de fotos/logo, 11 PNG de iconos)
```

La cabecera, el panel de contacto y el pie se repiten en las tres páginas (no hay plantillas ni
build). Si se cambia un enlace del menú, hay que cambiarlo en las tres.

### Imágenes

- Originales: ~13 MB, muchas de 1024×1024 o 512×512 sin optimizar, nombres con espacios y
  mayúsculas; `VistaGralSafeVita.png` era en realidad un WebP.
- Nuevas: fotos en WebP a 1280 px (portada) u 800 px, calidad 80–82; logo a 180 px; iconos PNG
  de 128 px; iconos sociales de 64 px descargados de Flaticon a local. Total 24 archivos y
  0,55 MB.
- Pie de página con las atribuciones de todos los iconos.

### Reserva online: campos de `#form-reserva`

`method="post" action="/api/reserva" novalidate`

| Campo (`name`) | Control | Obligatorio | Reglas en cliente | Notas |
|---|---|---|---|---|
| `nombre` | `text` | Sí | 2–60 caracteres, `autocomplete="given-name"` | |
| `apellidos` | `text` | Sí | 2–60, `autocomplete="family-name"` | |
| `telefono` | `tel` | Sí | patrón `[0-9 +.\(\)\-]{9,20}`, `inputmode="tel"` | Los paréntesis van escapados porque Chromium evalúa `pattern` en modo `v` |
| `email` | `email` | Sí | máx. 120, `autocomplete="email"` | |
| `beneficiario` | radio | Sí | `solicitante` \| `menor` | "Para mí" / "Para un menor a cargo" |
| `medico` | `select` | Sí | 21 `optgroup` (uno por especialidad), 50 médicos | `value` = `especialidad-apellido`; `data-especialidad` en el `optgroup`; Cardiología unificada con 4 médicos |
| `fecha` | `date` | Sí | `min` = hoy (lo fija JS); no anterior a hoy | Etiqueta "Disponible a partir de" |
| `franjas` | checkbox | Sí (≥1) | `manana`, `tarde` | |
| `mensaje` | `textarea` | No | máx. 500 | "Otra información relevante" |
| `privacidad` | checkbox | Sí | valor `acepto` | Fuera del desplegable de la política |
| `website` | `text` | No | honeypot oculto (`tabindex="-1"`, `aria-hidden`, `autocomplete="off"`) | Debe llegar vacío |

Especialidades (21): Alergología, Cardiología, Clínica del dolor, Cirugía, Vascular y Angiología,
Dermatología, Digestivo, Endocrinología, Ginecología, Medicina general, Medicina estética,
Neumología, Neurología, Oftalmología, Otorrinolaringología, Pediatría, Podología, Psicología,
Reumatología, Traumatología y Urología.

### Trabaja con nosotros: campos de `#form-empleo`

`method="post" action="/api/empleo" enctype="multipart/form-data" novalidate`

| Campo (`name`) | Control | Obligatorio | Reglas en cliente | Notas |
|---|---|---|---|---|
| `nombre` | `text` | Sí | 2–60 | |
| `apellidos` | `text` | Sí | 2–60 | |
| `poblacion` | `text` | Sí | 2–80 | |
| `telefono` | `tel` | Sí | mismo patrón que en reserva | |
| `email` | `email` | Sí | máx. 120 | |
| `puestos` | checkbox ×14 | Sí (≥1) | valores en lista blanca | Tres áreas: sanitaria (7), administrativa y de gestión (5), tecnológica (2) |
| `curriculum` | `file` | Sí | extensión pdf/doc/docx, no vacío, ≤ 5 MB | `accept` con extensiones y MIME; se reenvía como `FormData` |
| `perfil_url` | `url` | No | si se escribe, debe empezar por `http://` o `https://` y ser URL válida; máx. 300 | Se rechaza `javascript:` |
| `hora` | `time` | No | — | "Hora a partir de la cual podemos contactarte" |
| `franjas` | checkbox | No | `manana`, `tarde` | |
| `mensaje` | `textarea` | No | máx. 500 | |
| `privacidad` | checkbox | Sí | valor `acepto` | |
| `website` | `text` | No | honeypot oculto | Debe llegar vacío |

Puestos (14): `medico-general`, `medico-especialista`, `enfermeria`, `radiodiagnostico`,
`auxiliar-enfermeria`, `psicologia`, `farmacia`, `recepcion`, `gestor-expedientes`,
`administrativo`, `rrhh`, `marketing`, `informatica`, `analista-datos`.

### Comportamiento de `app.js`

- `document.documentElement.classList.add('js')`: solo con JS se muestra el botón de menú móvil y
  se oculta el panel de navegación en pantallas pequeñas (sin JS, el menú queda visible).
- Menú móvil: alterna `aria-expanded`, la clase `is-open` y el texto "Menú"/"Cerrar"; se cierra
  al pulsar un enlace o `Escape`. Los `.nav-group` (`<details>`) se cierran entre sí, al hacer
  clic fuera o con `Escape`.
- Panel de contacto: `showModal()` / `close()` sobre `<dialog>`; clic en el fondo cierra; si el
  navegador no soporta `<dialog>`, el botón lleva al pie (`#contacto`).
- Validación en `submit` (con `novalidate` para mostrar mensajes propios en español): marca cada
  bloque con `.has-error`, escribe el mensaje con `textContent`, enfoca el primer campo con error y
  anuncia el total en una región `role="alert"` visualmente oculta. Al corregir un campo se limpia
  su error. El botón se desactiva y muestra "Enviando…" mientras dura la petición.
- Preselección por URL: `?especialidad=<slug>` selecciona el primer médico de ese `optgroup` y
  muestra un aviso; si el slug no existe, no hace nada.

## 5. Contrato de datos con n8n (fases 2 y 3)

El frontend envía siempre al mismo origen, con `Accept: application/json` y sin cookies.

### `POST /api/reserva` — `application/json`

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

### `POST /api/empleo` — `multipart/form-data`

Campos de texto: `nombre`, `apellidos`, `poblacion`, `telefono`, `email`, `perfil_url`, `hora`,
`mensaje`, `privacidad`, `website`; campos repetidos: `puestos`, `franjas`; archivo:
`curriculum` (un solo archivo).

### Respuestas

| Caso | HTTP | Cuerpo |
|---|---|---|
| Reserva creada | 200 o 201 | `{ "ok": true, "codigo": "SV-XXXXXX", "mensaje": "Hemos recibido tu solicitud..." }` |
| Candidatura recibida | 200 o 201 | `{ "ok": true, "mensaje": "Hemos recibido tu candidatura..." }` (el frontend oculta la línea de código si no viene `codigo`) |
| Error de validación o del servidor | 400, 413, 429, 500… | `{ "ok": false, "mensaje": "texto en español para la persona usuaria" }` |

Si la respuesta no es JSON, el servidor no está disponible o `ok !== true`, el frontend muestra
la alerta de error (`role="alert"`) con el mensaje recibido (o uno genérico) y añade el correo de
contacto. Los detalles internos nunca deben viajar en `mensaje`.

En la fase 1, con el servidor estático de Python, un POST devuelve 501 y la alerta de error se
muestra correctamente; el camino de éxito no se puede probar hasta la fase 2.

## 6. Criterios de aceptación

### Comprobados en la fase 1 (Edge/Chromium headless y script de servidor local)

- [x] Las tres páginas están en español (`lang="es"`), tienen un único `h1` y ningún `id` duplicado (portada comprobada en navegador; las tres con Lighthouse).
- [x] No se carga ningún recurso externo (fuentes, scripts, CSS, imágenes): todo sale del mismo origen.
- [x] CSS propio sin Bootstrap: no hay clases ni scripts de Bootstrap; las únicas URLs `https://` son enlaces de redes sociales y atribuciones, no recursos incrustados.
- [x] Contraste AA de la paleta comprobado con script (tabla de la sección 4).
- [x] Sin desbordamiento horizontal: `scrollWidth === clientWidth` en portada a 985 px de ancho de ventana; captura revisada a 500 px (Edge headless no permite ventanas más estrechas, así que 390 px no se ha podido comprobar de forma fiable).
- [x] Menú de escritorio completo con los desplegables de Empresa y Pruebas diagnósticas; el botón hamburguesa está oculto en escritorio (`display: none` comprobado).
- [x] Aspecto móvil de la portada revisado en captura a 500 px: cabecera con botón "Menú" visible, hero apilado, tarjetas a una columna. (La interacción táctil real no se ha probado en un móvil físico.)
- [x] `<dialog>` de contacto: se abre con el botón, se cierra con el botón de cerrar (comprobado en navegador).
- [x] Las tres páginas cargan sin errores de consola propios; el único error de red esperado es el POST sin backend (501).
- [x] Reserva, envío vacío: 9 errores visibles, foco en "Nombre" y aviso "Revisa el formulario: hay 9 campos por corregir".
- [x] Reserva: al escribir en un campo con error se limpia solo; teléfono `abc` muestra el mensaje del patrón; un teléfono con paréntesis y `+` se acepta; una fecha anterior a hoy muestra "La fecha debe ser hoy o posterior.".
- [x] Reserva con datos válidos: `POST /api/reserva` sin backend → alerta de error visible y enfocada, botón restaurado a "Enviar solicitud".
- [x] Preselección `?especialidad=cardiologia`: selecciona `cardiologia-fernandez` (Dra. Fernández) y muestra el aviso; un slug inexistente no selecciona nada ni muestra aviso.
- [x] Se han corregido los datos de origen: Cardiología unificada (4 médicos), 21 especialidades, 50 médicos, valores `especialidad-apellido` únicos, acentos correctos. (Verificado por conteo en el DOM: 51 opciones contando el placeholder.)
- [x] Empleo, envío vacío: 8 errores visibles y foco en "Nombre"; 14 puestos disponibles.
- [x] Empleo: CV `.txt` → "El currículum debe ser un archivo PDF, DOC o DOCX."; CV `.pdf` de 5,5 MB → "El archivo pesa 5.5 MB y el máximo es 5 MB."; URL `javascript:alert(1)` → "Escribe una dirección completa que empiece por https://".
- [x] Empleo con datos válidos y CV `cv.pdf` de 2 KB: `POST /api/empleo` sin backend → alerta de error visible, botón restaurado.
- [x] Ambas páginas de formulario muestran la alerta de error de forma accesible (`role="alert"`, `tabindex="-1"`, foco).
- [x] Honeypot `website` presente en los dos formularios, oculto con CSS, `tabindex="-1"`, `aria-hidden="true"`, `autocomplete="off"`; no aparece en las capturas.
- [x] Revisión estática: 0 `innerHTML`/`outerHTML`/`insertAdjacentHTML`/`document.write`/`eval`/`new Function`, 0 scripts inline, 0 manejadores `on*`, 0 atributos `style`, 0 `url()`/`@import` en CSS.
- [x] Todos los enlaces y recursos locales referenciados existen (59 referencias distintas, 0 rotas); los 24 assets de disco se usan.
- [x] Los 17 enlaces `target="_blank"` de cada página llevan `rel="noopener noreferrer"`.
- [x] Lighthouse en las tres páginas (servidor local, HTTP): Accesibilidad 100, Buenas prácticas 100, SEO 100.
- [x] Imágenes optimizadas: 24 archivos, 0,55 MB totales.

### Pendientes (no se marcan hasta probarlos)

- [x] Envío real con éxito contra los webhooks de n8n (fases 2 y 3), incluida la recepción del correo de acuse y la visualización del código de referencia. *Probado en local en la fase 2 (reserva, E2E real) y en la fase 3 (empleo, E2E real con 52 PASS / 0 FAIL; en empleo el frontend oculta la línea de código, que sí aparece en Mailpit y en el CSV); detalle en [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md) y [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md).*
- [x] Peticiones limitadas, CSP y cabeceras de seguridad en Nginx (fases 2 y 3): la CSP no rompe nada en el navegador real (consola vacía en el E2E de éxito de la fase 3, una sola CSP, sin CORS y con el resto de cabeceras de Nginx). *Probado en local; detalle en [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md) y [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md).*
- [ ] Prueba en Firefox y Safari reales (solo se ha usado Edge/Chromium).
- [ ] Prueba con lector de pantalla (NVDA/VoiceOver) y navegación completa por teclado en móvil.
- [ ] Vista a 390 px y en móvil físico (la captura de Edge headless se recorta por debajo de ~500 px).
- [ ] Prueba de `prefers-reduced-motion` y de zoom al 200 %.
- [x] Confirmación de tipos MIME en Nginx: `curl -I http://127.0.0.1:8080/assets/centro-barcelona.webp` → `Content-Type: image/webp` y `curl -I http://127.0.0.1:8080/js/app.js` → `text/javascript` (comprobado en la revisión final, issue #10, con el entorno local arrancado).

## 7. Observaciones de contenido

- Las **"pruebas cardiológicas"** de la portada original listan Densitometría ósea, Mamografía,
  Rayos X, Resonancia magnética y Ultrasonido. No son pruebas cardiológicas, pero se han dejado
  tal cual estaban en el original para no cambiar el contenido sin pedirlo; conviene corregirlo
  o moverlas a "Radiología/Imagen" en una futura revisión de contenido.
- Los datos de contacto, direcciones, teléfonos, redes y certificaciones son ficticios o
  genéricos (las redes enlazan a la portada de cada plataforma).
- La política de privacidad indica de forma explícita que es una versión demo dentro de una
  empresa ficticia.
