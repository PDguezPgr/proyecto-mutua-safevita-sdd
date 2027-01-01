# Informe de seguridad — Fase 1 (frontend)

- **Fecha**: 23 de diciembre de 2026
- **Alcance**: frontend nuevo en `web/` (tres páginas HTML, `css/styles.css`, `js/app.js`,
  `assets/`). **No** incluye Nginx, Docker, n8n, correo ni producción, que todavía no existen.
- **Specs relacionadas**: [`00-seguridad.md`](../specs/00-seguridad.md),
  [`01-ui-ux.md`](../specs/01-ui-ux.md)
- **Entorno de prueba**: Windows, Python 3.12 (`python -m http.server 8123 --bind 127.0.0.1
  --directory web`), Microsoft Edge en modo headless (Chromium) y la auditoría Lighthouse
  integrada en el navegador de pruebas.

> **Nota de la revisión final (issue #10, 31-dic-2026)**: informe histórico, se conserva tal
> cual. La issue #10 se reenfocó como revisión final de seguridad en local, sin despliegue en
> producción; el resultado está en [`informe-revision-final.md`](informe-revision-final.md).

> Resumen honesto: la fase 1 deja un frontend estático **sin deuda evidente de XSS, sin
> secretos, sin dependencias externas y sin recursos de terceros**, con validación de cliente
> y accesibilidad comprobada. **Todavía no hay ninguna protección de servidor** (CSP, límite
> de peticiones, cabeceras, validación real, HTTPS): todo eso depende de las fases 2 y 3 y no
> debe darse por hecho.

## 1. Estado de los 27 requisitos en esta fase

La clasificación completa, con el cómo y el porqué de cada punto, está en
[`specs/00-seguridad.md`](../specs/00-seguridad.md). Resumen de lo que toca a la fase 1:

| # | Requisito | Estado real al terminar la fase 1 |
|---|---|---|
| 1 | Autenticación sólida | No aplica aún: sin login de usuarios ni panel publicado. n8n llega en F2. |
| 2 | Claves fuera del navegador | **Cumplido en lo que existe**: `web/` no contiene claves, tokens ni URLs de n8n; búsqueda de secretos sin resultados. |
| 3 | Proteger la base de datos | No aplica: no hay base de datos. |
| 4 | Forzar HTTPS | Pendiente (solo producción). |
| 5 | Hash de contraseñas | No aplica: no hay contraseñas de usuarios. |
| 6 | Validar en el servidor | **Pendiente**: F1 solo valida en el navegador; la validación real es de F2/F3. |
| 7 | XSS | **Parte de F1 hecha**: 0 `innerHTML`, 0 scripts inline, 0 manejadores inline, 0 `eval`, todo con `textContent`/`setAttribute`. CSP pendiente en F2. |
| 8 | Registrar y vigilar | Pendiente: sin backend no hay logs de aplicación (solo el log del servidor de pruebas). |
| 9 | Blindar administración | Pendiente de F2 (n8n no existe aún). |
| 10 | Consultas parametrizadas | No aplica: no hay SQL. |
| 11 | Variables de entorno | Pendiente de F2; `.gitignore` ya ignora `.env` y `.env.*` (salvo `.env.example`). |
| 12 | Límite de peticiones | Honeypot `website` presente en ambos formularios. Rate limit de Nginx pendiente en F2. |
| 13 | Restringir CORS | Pendiente de F2 (el frontend llama al mismo origen `/api/...`). |
| 14 | Cabeceras de seguridad | Pendientes de F2 (CSP, nosniff, X-Frame-Options, etc.). |
| 15 | Cookies de sesión | No aplica a la web: 0 cookies, 0 `document.cookie`. |
| 16 | CSRF | No aplica CSRF clásico (webhooks públicos sin sesión); mitigaciones en F2. |
| 17 | Caducidad de recuperación | No aplica: no hay cuentas. |
| 18 | Límite de archivos | **Cliente hecho**: extensión pdf/doc/docx, no vacío y ≤ 5 MB en JS y `accept`. **Servidor pendiente** en F3. |
| 19 | Precios y pagos | No aplica: no hay pagos. |
| 20 | Depuración apagada | Pendiente de F2/producción. |
| 21 | Dependencias vulnerables | La web no tiene dependencias. Imágenes Docker y Dependabot, pendientes de F2. |
| 22 | Quitar paquetes que no se usan | **Hecho**: sin Bootstrap, sin jQuery, sin CDN, sin fuentes externas. |
| 23 | Archivos expuestos | **Revisado en F1**: el servidor local sirve solo `web/`; `legacy/`, `specs/`, `.gitignore`, etc. no son accesibles. Bloqueos de Nginx pendientes en F2. |
| 24 | Secretos en el historial git | **Parcial**: el repositorio se inicializó en local (T-003) con un commit de importación sin `.env` ni secretos; falta subirlo, revisar el historial con `grep`/`git log -p` (y `gitleaks` si se instala) y comprobar el primer push. |
| 25 | Revocar claves comprometidas | No hay claves todavía; procedimiento documentado en la spec 00. |
| 26 | Revisión a fondo | **Parcial**: este informe. La revisión final será antes de publicar. |
| 27 | Probar protecciones e informe | **Parcial**: pruebas de F1 hechas y documentadas aquí; faltan pruebas negativas de servidor en F2/F3. |

## 2. Comprobaciones estáticas

Script propio (Python) sobre `web/`:

| Comprobación | Resultado |
|---|---|
| `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `new Function` en `app.js` | 0 de cada uno |
| `localStorage`, `sessionStorage`, `document.cookie` | 0 |
| `setTimeout` con cadena de código | 0 |
| Scripts inline, manejadores `on*` y atributos `style` en las tres páginas | 0 / 0 / 0 |
| `url()` o `@import` en `styles.css` | 0 |
| Recursos externos cargados (scripts, CSS, imágenes, fuentes) | 0 |
| URLs `https://` en el HTML | 17 por página, todas enlaces (`<a>`) a redes sociales y atribuciones de Flaticon, ninguna como recurso |
| Enlaces `target="_blank"` sin `rel="noopener noreferrer"` | 0 de 17 por página |
| Referencias locales a archivos | 59 distintas, 0 rotas |
| Assets en disco usados | 24 de 24 |
| Patrones de secretos (`api_key`, `secret`, `password`, `token`, claves privadas, `AKIA…`, `ghp_…`) fuera de `legacy/` y de imágenes | 1 coincidencia, en un comentario de `.gitignore` (ninguna clave) |
| Rutas locales del disco (`F:\…`) dentro de `web/` | 0 |

## 3. Pruebas funcionales y de accesibilidad

### 3.1. Portada (`index.html`)

- `lang="es"`, un `h1`, sin `id` duplicados, sin anclas rotas, sin desbordamiento horizontal
  (`scrollWidth = clientWidth = 985`).
- El botón de menú móvil está oculto en escritorio (`display: none`).
- El `<dialog>` de contacto se abre y se cierra con sus botones.
- El desplegable "Empresa" muestra su submenú al abrirse.
- Consola sin mensajes.
- Capturas revisadas: escritorio (cabecera, hero, secciones) y 500 px de ancho.

### 3.2. Reserva online (`reservaOnline.html`)

| Prueba | Resultado |
|---|---|
| Envío vacío | 9 errores visibles, foco en "Nombre", aviso "Revisa el formulario: hay 9 campos por corregir." |
| Corregir un campo | Al escribir en "Nombre" su error desaparece y el contador baja de 9 a 8. |
| Teléfono `abc` | "Escribe un teléfono válido: entre 9 y 20 cifras, sin letras." |
| Teléfono `+34 (93) 123 45 67` | Aceptado. |
| Fecha `2020-01-01` | "La fecha debe ser hoy o posterior." |
| `fecha.min` | Igual a la fecha de hoy (`2026-12-23`). |
| Datos válidos sin backend | POST `/api/reserva` → 501 del servidor de pruebas; alerta de error visible y enfocada; botón restaurado a "Enviar solicitud". |
| `?especialidad=cardiologia` | Selecciona `cardiologia-fernandez` (Dra. Fernández) y muestra "Hemos preseleccionado Cardiología (Dra. Fernández)…". |
| `?especialidad=noexiste` | No selecciona nada ni muestra aviso. |
| Estructura del desplegable | 21 `optgroup`, 50 médicos + placeholder = 51 opciones; Cardiología con 4 médicos. |
| Consola tras las correcciones | Solo el error de red esperado del POST (501). |

### 3.3. Trabaja con nosotros (`solicitudTrabajo.html`)

| Prueba | Resultado |
|---|---|
| Envío vacío | 8 errores visibles, foco en "Nombre". |
| CV `.txt` | "El currículum debe ser un archivo PDF, DOC o DOCX." |
| CV `.pdf` de 5,5 MB | "El archivo pesa 5.5 MB y el máximo es 5 MB." |
| Perfil `javascript:alert(1)` | "Escribe una dirección completa que empiece por https://" |
| Datos válidos + `cv.pdf` de 2 KB | POST `/api/empleo` (multipart) → 501 del servidor de pruebas; alerta de error visible; botón restaurado a "Enviar candidatura". |
| Puestos disponibles | 14. |
| Consola | Solo el error de red esperado del POST (501). |

Nota: el envío con éxito **no se ha podido probar** porque `/api/reserva` y `/api/empleo`
responden 501 en el servidor estático de Python; el frontend está preparado para el contrato
`{ ok: true, codigo?, mensaje }` de la spec 01.

### 3.4. Lighthouse (servidor local, HTTP)

| Página | Accesibilidad | Buenas prácticas | SEO |
|---|---|---|---|
| `index.html` | 100 | 100 | 100 |
| `reservaOnline.html` | 100 | 100 | 100 |
| `solicitudTrabajo.html` | 100 | 100 | 100 |

Lighthouse es una auditoría automática: no sustituye una prueba con lector de pantalla ni con
Firefox/Safari, que quedan pendientes.

## 4. Fallos encontrados durante la fase 1 y cómo se corrigieron

| # | Problema | Dónde | Corrección |
|---|---|---|---|
| 1 | El botón "Menú" se veía en escritorio: la regla `.js .nav-toggle { display: inline-flex }` estaba fuera de la media query | `web/css/styles.css` | Regla movida dentro de `@media (max-width: 900px)`. Comprobado que en escritorio queda `display: none`. |
| 2 | `style="margin-top: 1rem"` inline en el formulario de empleo | `web/solicitudTrabajo.html` | Sustituido por la clase `.form-grid-spaced` en el CSS. |
| 3 | `pattern="[0-9 +().\-]{9,20}"` no es una expresión válida en el modo `v` de Chromium: error en consola al leer `validity` y patrón sin efecto | Ambos formularios | Paréntesis escapados: `pattern="[0-9 +.\(\)\-]{9,20}"`. Probado con `abc` (rechazado) y con `+34 (93) 123 45 67` (aceptado); consola limpia. |
| 4 | Una fecha anterior a hoy mostraba "El valor es demasiado bajo." | `web/js/app.js` | Mensaje específico para `type="date"`: "La fecha debe ser hoy o posterior." Probado. |
| 5 | Imágenes originales de ~13 MB, con nombres inconsistentes; `VistaGralSafeVita.png` era en realidad un WebP | `web/assets/` | 24 archivos renombrados y optimizados (WebP/PNG), 0,55 MB. Todos referenciados. |
| 6 | Contenido original con errores: Cardiología duplicada, `value` repetidos entre especialidades, acentos perdidos, radios sin `value`, checkboxes sin `name`, etiquetas mal asociadas | `web/*.html` | Corregido en el rediseño (21 especialidades, 50 médicos con `value` único `especialidad-apellido`, acentos correctos, etiquetas asociadas). |

## 5. Riesgos y limitaciones que siguen abiertos

1. **No hay backend ni protecciones de servidor todavía.** Un POST a `/api/...` devuelve 501
   (servidor estático de Python). No hay CSP, ni cabeceras, ni rate limit, ni validación en
   servidor, ni HTTPS. Son los compromisos de las fases 2, 3 y producción.
2. **El servidor de pruebas no es representativo.** `python -m http.server` sirve los `.webp`
   como `application/octet-stream`, no aplica cabeceras y acepta cualquier ruta de `web/`. En
   F2, Nginx deberá declarar `image/webp` y restringir métodos y rutas.
3. **Sin prueba de éxito del envío.** El contrato con n8n está definido en la spec 01, pero no
   se ha ejecutado contra un webhook real.
4. **Navegadores y dispositivos.** Solo se ha probado en Edge/Chromium. Firefox, Safari, un
   móvil físico y un lector de pantalla quedan pendientes. Edge headless no permite ventanas
   de menos de ~500 px, así que 390 px no se ha podido verificar de forma fiable (la captura a
   500 px se ve correcta).
5. **Historial de git.** El repositorio se inicializó en local durante T-003 con un commit de
   importación limpio (sin `.env` ni secretos) en `main` y la rama `dev`; el trabajo nuevo va
   por ramas y PR. Antes de publicar falta subirlo a GitHub, revisar el historial con
   `grep`/`git log -p` (y `gitleaks` si se instala) y comprobar que no se cuela nada de
   `legacy/` que no se quiera publicar (es la versión antigua, sin secretos conocidos).
6. **Contenido.** La sección "Pruebas cardiológicas" de la portada lista pruebas de imagen
   (densitometría, mamografía, rayos X, resonancia, ultrasonido), tal como estaban en el
   original. No es un problema de seguridad, pero conviene corregirlo en contenido.

## 6. Qué se hará en las fases siguientes (compromisos)

- **Fase 2 (Docker Compose + reserva)**:
  - Nginx sirve solo `web/`, con CSP y cabeceras de seguridad, `server_tokens off`, bloqueo de
    dotfiles, `OPTIONS` no permitido en `/api/`, `limit_req` y `client_max_body_size` mínimo.
  - `POST /api/reserva` → webhook de n8n; Nginx inyecta una cabecera secreta `X-Api-Key` y
    elimina la que mande el cliente.
  - n8n: validación en servidor con listas blancas, honeypot, generación de código, correo de
    acuse al solicitante, aviso interno y registro mínimo; logs sin datos sensibles.
  - n8n y Mailpit no publicados; editor solo en local o protegido.
  - Pruebas negativas con `curl` (cabeceras, CORS, 405, 404, rate limit 429, honeypot, JSON
    inválido) y actualización de este informe como `informe-seguridad-fase-2.md`.
- **Fase 3 (CV)**: validación de archivo por extensión, MIME y firma mágica; límite de tamaño
  en Nginx y n8n; nunca guardar en `web/`; pruebas con `.exe`, PDF falso, 6 MB y nombres con
  `../`.
- **Producción**: HTTPS + redirección, HSTS, `N8N_SECURE_COOKIE=true`, secretos fuera del
  repo, `N8N_LOG_LEVEL=info`, Mailpit fuera, imágenes fijadas, Dependabot/scout, revisión de
  historial git y checklist final de los 27 puntos.

## 7. Cómo reproducir las comprobaciones de la fase 1

```powershell
# 1) Servir solo la carpeta web (no expone legacy, specs ni docs)
cd web
python -m http.server 8123 --bind 127.0.0.1

# 2) Comprobación rápida de archivos servidos / no servidos
Invoke-WebRequest http://127.0.0.1:8123/index.html -UseBasicParsing | Select-Object StatusCode
#   /.gitignore, /legacy/v1-bootstrap/indexMutuaB.html, /specs/00-seguridad.md -> 404

# 3) Búsquedas estáticas básicas
Select-String -Path web\js\app.js -Pattern 'innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function|document\.cookie|localStorage'
Select-String -Path web\*.html -Pattern '<script(?![^>]*src=)|\son[a-z]+\s*=|style='

# 4) Fecha mínima, validaciones y envío: abrir http://127.0.0.1:8123 en el navegador
#    y probar reservaOnline.html (vacío, datos válidos, ?especialidad=cardiologia)
#    y solicitudTrabajo.html (vacío, CV .txt, CV > 5 MB, URL javascript:).
```

Las comprobaciones de servidor (cabeceras, CORS, rate limit, archivos expuestos) se añadirán a
este procedimiento cuando exista `docker-compose.yml` en la fase 2.
