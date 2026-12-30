# Mutua SafeVita — web + automatizaciones (SDD)

> Proyecto personal de aprendizaje. **Mutua SafeVita es una mutua médica ficticia**: no existe, no presta servicios reales y no debe usarse con datos personales reales.

Este repositorio muestra cómo una web estática hecha años atrás (HTML + CSS + Bootstrap) se va actualizando poco a poco con desarrollo guiado por especificaciones (SDD), Docker y n8n. La idea es que las specs, el registro de tareas y el historial de commits cuenten la evolución del proceso.

## Estado

**Fase 1 completada (frontend) y fase 2 completada y probada en local (Docker Compose + reserva de cita).** La web nueva está en `web/`: tres páginas con HTML semántico, CSS propio sin Bootstrap, JavaScript propio sin librerías, imágenes optimizadas y formularios validados en el navegador.

La reserva de cita funciona de principio a fin en local con Docker Compose (`docker-compose.yml`): Nginx sirve `web/` en `http://127.0.0.1:8080/` con CSP, cabeceras de seguridad, límites y proxy de `/api/reserva` hacia n8n (issues #3 y #4); el workflow de n8n (issue #5, exportado en `n8n-workflows/reserva-cita.json`) valida la solicitud, genera el código `SV-XXXXXX`, envía el acuse al paciente y el aviso interno (visibles en Mailpit, `http://127.0.0.1:8025`) y guarda una fila enmascarada en el CSV del volumen `n8n_data`. Las pruebas globales de la fase 2 y el informe de seguridad están hechos (issue #6, PR #20 abierta pendiente de revisión y merge): incluyen pruebas negativas y de éxito, extremo a extremo en navegador real, rotación de `API_KEY_RESERVA` y la corrección de tres fallos (CSP duplicada, CORS `*` y ejecuciones de n8n con PII). `/api/empleo` sigue devolviendo 404 JSON hasta la fase 3.

- Qué se ha hecho y cómo se ha probado: [`specs/01-ui-ux.md`](specs/01-ui-ux.md), [`specs/02-reserva-cita.md`](specs/02-reserva-cita.md), [`docs/informe-seguridad-fase-1.md`](docs/informe-seguridad-fase-1.md) y [`docs/informe-seguridad-fase-2.md`](docs/informe-seguridad-fase-2.md).
- Seguridad (clasificación de los 27 requisitos): [`specs/00-seguridad.md`](specs/00-seguridad.md).
- Registro de tareas realizadas: [`docs/ai-log.md`](docs/ai-log.md).
- Cómo se trabaja (ramas, issues, PR, GitHub Projects): [`docs/flujo-de-trabajo.md`](docs/flujo-de-trabajo.md) y [`AGENTS.md`](AGENTS.md).

## Esquema de carpetas

```
proyecto-mutua-safevita-sdd/
├── .github/                          # configuración de GitHub
│   ├── ISSUE_TEMPLATE/
│   │   ├── tarea.md                  # plantilla para nuevas tareas
│   │   ├── bug.md                    # plantilla para errores
│   │   └── config.yml                # permite crear issues en blanco
│   └── pull_request_template.md      # checklist que se rellena en cada PR
├── docs/                             # documentación de proceso (no se publica)
│   ├── ai-log.md                     # registro cronológico de cada tarea realizada
│   ├── flujo-de-trabajo.md           # ramas, issues, PR, GitHub Projects y Git Bash
│   ├── informe-seguridad-fase-1.md   # comprobaciones, fallos y pendientes de la fase 1
│   └── informe-seguridad-fase-2.md   # pruebas, fallos corregidos y riesgos de la fase 2
├── legacy/                           # material original, sin modificar (no se publica)
│   └── v1-bootstrap/                 # versión antigua con Bootstrap
│       ├── indexMutuaB.html          # portada original
│       ├── reservaOnlineB.html       # reserva original
│       ├── solicitudTrabajoB.html    # empleo original
│       ├── MutuaStylesB.css          # estilos originales
│       └── README.md                 # problemas conocidos de la versión original
├── n8n-workflows/                    # flujos de n8n exportados en JSON (fase 2-3)
│   └── reserva-cita.json             # workflow de reserva, sin credenciales (issue #5)
├── nginx/                            # configuración e imagen local de Nginx (fase 2)
│   ├── Dockerfile                    # imagen local: nginx:1.30.9-alpine + web/ + plantilla
│   ├── security-headers.conf         # cabeceras de seguridad comunes (CSP, etc.)
│   └── templates/
│       └── default.conf.template     # configuración completa; API_KEY_RESERVA vía envsubst
├── scripts/                          # utilidades de desarrollo
│   ├── prueba_reserva.sh             # prueba manual de la reserva desde Git Bash (issue #5)
│   └── validar.py                    # validador automático previo a cada PR (Python estándar)
├── specs/                            # fuente de la verdad (SDD)
│   ├── 000-plantilla-spec.md         # plantilla para nuevas specs
│   ├── 00-seguridad.md               # 27 requisitos clasificados y reglas permanentes
│   ├── 01-ui-ux.md                   # spec del frontend (fase 1), implementada
│   ├── 02-reserva-cita.md            # spec de la reserva de cita (fase 2), aprobada
│   ├── 03-solicitud-empleo.md        # spec de solicitud de empleo con CV (fase 3), propuesta
│   └── README.md                     # índice y reglas de las specs
├── web/                              # frontend nuevo: única carpeta que se publica
│   ├── assets/                       # 24 imágenes optimizadas (WebP/PNG, 0,55 MB)
│   ├── css/
│   │   └── styles.css                # CSS propio con variables
│   ├── js/
│   │   └── app.js                    # menú, diálogo, validación y envío
│   ├── index.html                    # portada
│   ├── reservaOnline.html            # formulario de reserva de cita
│   └── solicitudTrabajo.html         # formulario de empleo con CV
├── .dockerignore                     # solo web/ y nginx/ entran en la imagen de Nginx
├── .env.example                      # variables de Compose documentadas (sin secretos)
├── .gitattributes                    # finales de línea consistentes (LF)
├── .gitignore                        # excluye .env, datos locales y entornos virtuales
├── AGENTS.md                         # cómo trabajan los agentes de IA en este repo
├── docker-compose.yml                # Nginx + n8n + Mailpit (fase 2)
└── README.md                         # este archivo
```

| Ruta | Qué es | ¿Se publica en la web? |
|---|---|---|
| `web/` | Frontend nuevo (HTML, CSS, JS, imágenes) | **Sí**, es lo único que se sirve |
| `specs/` | Especificaciones y reglas del proyecto | No |
| `docs/` | Ai-log, guía de flujo de trabajo e informes | No |
| `legacy/` | Versión original con Bootstrap, como referencia | No |
| `nginx/`, `.dockerignore` | Configuración de Nginx (plantilla y cabeceras) e imagen local construida con `Dockerfile` | No (se copia a la imagen) |
| `scripts/` | Utilidades de desarrollo: `validar.py` (antes de cada PR) y `prueba_reserva.sh` (prueba manual en Git Bash) | No |
| `n8n-workflows/` | Flujos de n8n exportados en JSON, sin credenciales (`reserva-cita.json`) | No |
| `docker-compose.yml`, `.env.example` | Infraestructura local (Nginx + n8n + Mailpit); el `.env` real no se versiona | No |
| `.github/` | Plantillas de issues y PR | No |
| `AGENTS.md`, `README.md` | Guía para agentes y presentación | No |

## Cómo se trabaja (resumen)

- **SDD**: primero se escribe o actualiza la spec, después el código; los criterios de aceptación solo se marcan `[x]` cuando se han probado.
- **Ramas**: `main` solo se actualiza al cerrar el proyecto (o un hito acordado); `dev` es la rama de integración; cada tarea tiene su rama `tipo/numero-slug` creada desde `dev` y se integra con una PR hacia `dev`. La rama se borra después del merge.
- **GitHub Projects + Issues**: el tablero sirve para decidir qué tarea se hace y en qué orden; las tareas grandes se parten en subtareas (checklist o sub-issues).
- **Una PR por tarea**, revisada por el autor antes del *Squash and merge*. La plantilla `.github/pull_request_template.md` pide una **Evidencia rápida** (salida de `python scripts/validar.py` y pruebas manuales) y un juego de pruebas por área; solo se marca lo que se ha probado.
- **Seguimiento**: `docs/ai-log.md` registra cada tarea realizada (fecha, issue, rama, PR, qué se hizo, qué se probó y qué queda pendiente). No se usa seguimiento "Daily" por ser un proyecto personal.
- **Agentes de IA**: deben leer [`AGENTS.md`](AGENTS.md) antes de tocar nada; ahí están el flujo interno, las reglas de seguridad y la definición de "terminado".

El detalle y los comandos de Git Bash están en [`docs/flujo-de-trabajo.md`](docs/flujo-de-trabajo.md).

## De dónde partimos

La versión original (Bootstrap 5.3, sin JavaScript propio ni backend) está en [`legacy/v1-bootstrap/`](legacy/v1-bootstrap/README.md), sin modificar. Una auditoría rápida encontró, entre otros:

- Todos los campos de texto de ambos formularios comparten `name="datos_personales"`, así que no se puede leer cada dato por separado.
- En `solicitudTrabajoB.html`, el botón "Enviar" y el check de privacidad están dentro del bloque colapsable: quedan ocultos hasta desplegar la política.
- El formulario de empleo permite adjuntar un CV pero no declara `enctype="multipart/form-data"`.
- Radios sin `value`, checkboxes sin `name`, y `label` que apuntan a `id` que no existen.
- CSS con errores (`margin: 5;`, `font-weight: 100em;`), `<html lang="en">`, enlaces sin `https://` y la especialidad Cardiología duplicada.
- El formulario de reserva pide nº de tarjeta y contraseña, algo que no se hará en la versión nueva.

## Hacia dónde va

```
Navegador  ──►  Nginx (web/)  ──►  /api/...  ──►  n8n  ──►  correo + registro
```

- **Nginx**: sirve la web estática (HTML, CSS, JS, imágenes) y hace de puerta de entrada a n8n bajo `/api/`, para que el navegador no hable directamente con los webhooks. Aplica las cabeceras de seguridad, el límite de peticiones y la cabecera secreta `X-Api-Key`.
- **n8n**: orquesta las automatizaciones (validar, generar código, enviar correos, dejar registro). Hace de "backend sin base de datos".
- **Mailpit** (solo en local): buzón de correo falso que captura los emails enviados, para probar sin cuentas reales.
- **Datos**: sin base de datos tradicional. El registro de reservas es un CSV enmascarado en el volumen privado `n8n_data`; si en la fase 3 hace falta otro registro, se usará una hoja de cálculo o un CSV en un volumen privado, siempre fuera de `web/`.

## Cómo ver la web ahora

La forma recomendada es levantar el entorno con Docker (siguiente sección) y abrir <http://127.0.0.1:8080/>.

Si solo quieres ver el frontend sin Docker, puedes servir `web/` con Python (sin CSP, sin proxy y sin límites):

```powershell
cd web
python -m http.server 8080 --bind 127.0.0.1
```

No sirvas nunca la carpeta raíz del proyecto: `legacy/`, `specs/`, `docs/` y el `.env` no deben ser accesibles desde el navegador.

El formulario de **reserva** ya completa el envío en local: el navegador llama a `POST /api/reserva`, Nginx lo reenvía a n8n con la cabecera secreta, el workflow valida, responde con el código `SV-XXXXXX` (o con el error en español) y los dos correos quedan en Mailpit. El formulario de **empleo** todavía no envía: `/api/empleo` devuelve 404 JSON hasta la fase 3.

## Cómo levantar el entorno con Docker (fase 2)

Requisitos: **Docker Desktop** arrancado (con Docker Compose v2) y Python solo para generar los secretos.

> Si el proyecto está en un disco extraíble como `F:`, Docker Desktop en Windows no puede montar esa carpeta dentro de los contenedores. Por eso Nginx se construye con `nginx/Dockerfile` (que copia `web/` y la configuración dentro de la imagen) en lugar de usar *bind mounts*; ver [`specs/02-reserva-cita.md`](specs/02-reserva-cita.md), sección 4.1.

1. Crear el `.env` local a partir del ejemplo y cambiar los tres secretos (`.env` está en `.gitignore` y nunca se sube):
   ```powershell
   Copy-Item .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   Copia el valor generado en `N8N_ENCRYPTION_KEY` y repite para `N8N_USER_MANAGEMENT_JWT_SECRET` y `API_KEY_RESERVA`.
2. Construir y levantar los servicios:
   ```powershell
   docker compose up -d --build
   docker compose ps
   ```
   Los tres servicios deben aparecer como `running` y `healthy` (tardan unos segundos).
3. Abrir en el navegador:
   - Web a través de Nginx: <http://127.0.0.1:8080/>
   - Editor de n8n (solo localhost): <http://127.0.0.1:5678/> (la primera vez hay que crear la cuenta propietaria a mano)
   - Mailpit, el buzón falso de correo: <http://127.0.0.1:8025/>
4. Parar el entorno:
   ```powershell
   docker compose down
   ```
   Los volúmenes `n8n_data` y `mailpit_data` se conservan (con `docker compose down -v` se borran).
5. Ver logs de un servicio: `docker compose logs -f nginx` (o `n8n`, `mailpit`).
6. Tras cambiar algo en `web/` o `nginx/`, reconstruir la imagen de Nginx: `docker compose up -d --build nginx`. Si cambias `API_KEY_RESERVA` en `.env`, actualiza también la credencial Header Auth de n8n, reinicia n8n y recrea Nginx con `docker compose up -d nginx` para que la plantilla se vuelva a procesar; el procedimiento probado está en [`docs/informe-seguridad-fase-2.md`](docs/informe-seguridad-fase-2.md), sección 5.

Notas:

- Todos los puertos se publican solo en `127.0.0.1`; el SMTP de Mailpit (1025) no se publica y solo es accesible dentro de la red interna `safevita`.
- Versiones fijadas: `nginx:1.30.9-alpine` (base de `nginx/Dockerfile`), `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`. Actualizarlas es una tarea aparte.
- Nginx ya aplica la CSP y las cabeceras de seguridad, sirve los tipos MIME correctos, hace de proxy de `POST /api/reserva` con `X-Api-Key`, limita tamaño y peticiones y bloquea rutas internas (issue #4). La clave `API_KEY_RESERVA` no se copia en la imagen: se inyecta al arrancar con `envsubst` desde `.env`. En las respuestas 200 oculta la CSP propia de n8n y sus cabeceras CORS `*` para que el navegador reciba solo las de Nginx (issue #6).
- El workflow de reserva (`n8n-workflows/reserva-cita.json`) se importa en n8n y se le reasignan las credenciales (siguiente sección). En esta instalación local ya está creado y publicado.
- El CSV de reservas se crea solo en `/home/node/.n8n/safevita/reservas.csv` (volumen `n8n_data`, nunca dentro de `web/`): `docker compose exec -T n8n cat /home/node/.n8n/safevita/reservas.csv`. Los correos se ven en Mailpit (<http://127.0.0.1:8025/>).
- Los logs del workflow se ven con `docker compose logs n8n`: solo llevan un id corto de petición, los campos fallidos o el código de referencia, nunca datos personales.
- No usar datos personales reales: Mutua SafeVita es ficticia.

## Workflow de reserva en n8n: importación y credenciales

El recorrido de una reserva es: navegador → `POST /api/reserva` en Nginx (que añade la cabecera `X-Api-Key`) → `POST /webhook/reserva` en n8n → workflow `Mutua SafeVita - Reserva de cita` (15 nodos). El workflow valida la solicitud, genera el código `SV-XXXXXX`, envía dos correos (acuse al paciente y aviso interno a recepción), escribe la fila enmascarada en el CSV y responde JSON. Si algo falla responde un 502 genérico.

El JSON exportado **no contiene credenciales** (ni valores ni referencias): al importarlo en otra instalación hay que volver a crear las credenciales y asignarlas.

1. Con el entorno levantado, importar el workflow:
   ```powershell
   docker compose cp n8n-workflows/reserva-cita.json n8n:/tmp/reserva-cita.json
   docker compose exec -T n8n n8n import:workflow --input=/tmp/reserva-cita.json
   ```
   Desde la interfaz de n8n también se puede usar el menú `...` del editor → *Import from File...*. La importación por CLI se probó en una instalación limpia de `n8nio/n8n:3.7.6`: `Successfully imported 1 workflow`.
2. Crear en **Credentials** de n8n (http://127.0.0.1:5678/) estas dos credenciales y asignarlas en el workflow:
   - **Header Auth** `SafeVita - Reserva X-Api-Key`: *Name* `X-Api-Key`, *Value* el valor de `API_KEY_RESERVA` de tu `.env`. Se asigna al nodo `Webhook reserva`.
   - **SMTP** `SafeVita - Mailpit local`: *Host* `mailpit`, *Port* `1025`, sin usuario, contraseña ni TLS (solo local). Se asigna a `Enviar acuse` y `Enviar aviso interno`.
3. Guardar y pulsar **Publish** (botón arriba a la derecha en n8n 3.7.6). Sin publicar, `/webhook/reserva` no existe y Nginx devuelve 502 JSON. El botón *Execute workflow* sirve para probar: deja el webhook escuchando en `/webhook-test/reserva` para **una** llamada por clic.
4. El CSV se guarda en `/home/node/.n8n/safevita/reservas.csv` (se crea con cabecera si no existe). n8n 3.x bloquea por defecto los nodos de archivo dentro de `.n8n`; el Compose lo permite **solo** en esa subcarpeta (`N8N_BLOCK_FILE_ACCESS_TO_N8N_FILES=false` y `N8N_RESTRICT_FILE_ACCESS_TO=/home/node/.n8n/safevita`). El CSV está dentro del volumen privado `n8n_data`, fuera de `web/` y no lo sirve Nginx.
5. Los avisos del workflow se escriben con `console.log` y se ven en `docker compose logs n8n` gracias a `CODE_ENABLE_STDOUT=true` (n8n 3.x silencia los `console.log` en ejecuciones automáticas). Los nodos Code de n8n 3.7.6 no tienen `this.logger`, `require` está bloqueado y `console.warn` no sale al log; por eso los avisos van con `console.log('[reserva] WARN ...')` o `INFO`.
6. Las ejecuciones no se guardan ni en éxito ni con errores (`EXECUTIONS_DATA_SAVE_ON_SUCCESS=none` y `EXECUTIONS_DATA_SAVE_ON_ERROR=none`) para no dejar datos personales en la base interna de n8n. Además `EXECUTIONS_DATA_PRUNE=false`: en n8n 3.7.6, con la poda activada, las ejecuciones no guardadas se marcan como borradas pero sus datos siguen en `execution_data` hasta la siguiente poda; con la poda desactivada se borran físicamente al terminar (comprobado en éxito y en fallo, `execution_entity`/`execution_data` en `(0,0)`). Por eso la lista *Executions* del editor sale vacía aunque se hagan reservas. Las ejecuciones manuales que se lanzan desde el editor sí se guardan y ya no se podan solas: usar siempre datos ficticios y borrarlas a mano si hace falta.

Notas y limitaciones conocidas de la fase 2 (se recogen en el informe de la issue #6):

- **Sin transacción**: si falla el SMTP se responde 502 sin escribir en el CSV; si falla la escritura del CSV después de enviar los correos se responde 502, pero los dos correos ya habían salido. No hay forma de deshacer un correo enviado.
- **JSON mal formado**: en acceso directo al puerto de administración de n8n (`127.0.0.1:5678`) n8n responde 422 antes de ejecutar el workflow. A través de Nginx (el único camino del navegador) se convierte en el 400 JSON del contrato con `error_page 400 422`.
- **Cabeceras de n8n ocultas**: n8n añade su propia CSP y cabeceras CORS `*` en las respuestas 200; Nginx las oculta con `proxy_hide_header` para que el navegador reciba solo la CSP de Nginx y ninguna cabecera `Access-Control-Allow-*`.
- **Email con espacios o salto de línea final**: el servidor aplica `trim` (según la spec 02) y lo acepta; un salto de línea interno sí se rechaza.
- **Ejecuciones en curso**: mientras una ejecución está en marcha existe una fila temporal en la base interna de n8n que se borra al terminar; el detalle y el resto de riesgos están en [`docs/informe-seguridad-fase-2.md`](docs/informe-seguridad-fase-2.md), sección 6.

## Probar la reserva desde la terminal (Git Bash)

`scripts/prueba_reserva.sh` envía una solicitud ficticia (fecha dentro de 2 días) y muestra la respuesta. Lee `API_KEY_RESERVA` de `.env` sin imprimirla. Desde la raíz del proyecto, en una ventana de **Git Bash**:

```bash
bash scripts/prueba_reserva.sh              # webhook de prueba de n8n (pulsa antes "Execute workflow"; una llamada por clic)
bash scripts/prueba_reserva.sh produccion   # directo al webhook de producción de n8n (127.0.0.1:5678, con X-Api-Key)
bash scripts/prueba_reserva.sh web          # a través de Nginx, igual que el formulario (127.0.0.1:8080, sin clave)
bash scripts/prueba_reserva.sh http://127.0.0.1:8080/api/reserva   # cualquier URL completa
```

Ejemplo de salida en modo `web`:

```text
POST http://127.0.0.1:8080/api/reserva (fecha solicitada: 2026-12-30)
...
HTTP 200
{"ok":true,"codigo":"SV-XXXXXX","mensaje":"Hemos recibido tu solicitud. Recepción te contactará para confirmar día y hora."}
```

En PowerShell, `bash` abre WSL (no Git Bash); usa la ventana de Git Bash o llama al ejecutable directamente: `& 'C:\Program Files\Git\bin\bash.exe' scripts/prueba_reserva.sh web`.

## Hoja de ruta

| Fase | Contenido | Spec | Estado |
|---|---|---|---|
| 0 | Estructura, README y versión original archivada | — | Hecho |
| 1 | Frontend nuevo: 3 páginas, CSS con variables, accesibilidad y validación en JS | [`00-seguridad.md`](specs/00-seguridad.md), [`01-ui-ux.md`](specs/01-ui-ux.md) | Hecho |
| 2 | Docker Compose (Nginx + n8n + Mailpit) y automatización de la reserva de cita | [`00-seguridad.md`](specs/00-seguridad.md), [`02-reserva-cita.md`](specs/02-reserva-cita.md) | Hecho en local: Docker Compose (#3), Nginx seguro (#4), workflow de reserva (#5) y pruebas globales e informe (#6, PR #20 abierta). Pendiente la puesta en producción (issue #10) |
| 3 | Automatización de recepción de CV | [`00-seguridad.md`](specs/00-seguridad.md), [`03-solicitud-empleo.md`](specs/03-solicitud-empleo.md) | Spec 03 propuesta para revisión; implementación pendiente (issues #8 y #9) |
| 4 | Extras, de uno en uno: instrucciones de preparación para pruebas, consulta/cancelación por código, encuesta de satisfacción | — | Idea |

## Decisiones

- Se escribe primero la spec y después el código; cada cambio debe poder comprobarse con los criterios de aceptación de su spec.
- CSS propio sin Bootstrap; JavaScript sin librerías; sin CDN, sin cookies y sin analítica.
- No se recogen contraseñas, tarjetas ni datos de salud. El correo de reserva será un **acuse de solicitud** (con código de referencia), no una cita confirmada, porque no hay agenda real.
- La validación en el navegador es solo comodidad: la validación real se hará en n8n.
- Los flujos de n8n se guardan como JSON en `n8n-workflows/`, sin credenciales. Los secretos van en `.env` (ignorado por git).
- El CSV de reservas vive en el volumen privado `n8n_data` con email, teléfono y mensaje enmascarados (sin nombre ni apellidos), y n8n no guarda ejecuciones ni en éxito ni con errores para no almacenar datos personales; con `EXECUTIONS_DATA_PRUNE=false` las ejecuciones no guardadas se borran físicamente al terminar. Se mantiene dentro de `n8n_data` por decisión del autor (es más ordenado); la spec 00 (requisito 3 y sección 2) se actualizó para reflejarlo.
- `web/` es la única carpeta que se publica.

## Créditos

Iconos de Flaticon y demás atribuciones: ver el pie de página de la web nueva o el de la versión original en `legacy/v1-bootstrap/indexMutuaB.html`.
