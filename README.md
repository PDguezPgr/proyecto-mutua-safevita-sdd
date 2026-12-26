# Mutua SafeVita — web + automatizaciones (SDD)

> Proyecto personal de aprendizaje. **Mutua SafeVita es una mutua médica ficticia**: no existe, no presta servicios reales y no debe usarse con datos personales reales.

Este repositorio muestra cómo una web estática hecha años atrás (HTML + CSS + Bootstrap) se va actualizando poco a poco con desarrollo guiado por especificaciones (SDD), Docker y n8n. La idea es que las specs, el registro de tareas y el historial de commits cuenten la evolución del proceso.

## Estado

**Fase 1 completada (frontend) y fase 2 en curso (Docker Compose + reserva de cita).** La web nueva está en `web/`: tres páginas con HTML semántico, CSS propio sin Bootstrap, JavaScript propio sin librerías, imágenes optimizadas y formularios validados en el navegador.

La base de la fase 2 ya funciona en local con Docker Compose (`docker-compose.yml`): Nginx sirve `web/` en `http://127.0.0.1:8080/` con CSP, cabeceras de seguridad, límites y proxy de `/api/reserva` hacia n8n (issues #3 y #4); n8n está en `127.0.0.1:5678` y Mailpit en `127.0.0.1:8025`. Todavía **no existe el workflow de n8n** (issue #5): un envío válido a `/api/reserva` recibe un 502 JSON y el formulario muestra la alerta de error accesible.

- Qué se ha hecho y cómo se ha probado: [`specs/01-ui-ux.md`](specs/01-ui-ux.md), [`specs/02-reserva-cita.md`](specs/02-reserva-cita.md) y [`docs/informe-seguridad-fase-1.md`](docs/informe-seguridad-fase-1.md).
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
│   └── informe-seguridad-fase-1.md   # comprobaciones, fallos y pendientes de la fase 1
├── legacy/                           # material original, sin modificar (no se publica)
│   └── v1-bootstrap/                 # versión antigua con Bootstrap
│       ├── indexMutuaB.html          # portada original
│       ├── reservaOnlineB.html       # reserva original
│       ├── solicitudTrabajoB.html    # empleo original
│       ├── MutuaStylesB.css          # estilos originales
│       └── README.md                 # problemas conocidos de la versión original
├── n8n-workflows/                    # flujos de n8n exportados en JSON (fase 2-3)
│   └── .gitkeep
├── nginx/                            # configuración e imagen local de Nginx (fase 2)
│   ├── Dockerfile                    # imagen local: nginx:1.30.9-alpine + web/ + plantilla
│   ├── security-headers.conf         # cabeceras de seguridad comunes (CSP, etc.)
│   └── templates/
│       └── default.conf.template     # configuración completa; API_KEY_RESERVA vía envsubst
├── scripts/                          # utilidades de desarrollo (Python estándar)
│   └── validar.py                    # validador automático previo a cada PR
├── specs/                            # fuente de la verdad (SDD)
│   ├── 000-plantilla-spec.md         # plantilla para nuevas specs
│   ├── 00-seguridad.md               # 27 requisitos clasificados y reglas permanentes
│   ├── 01-ui-ux.md                   # spec del frontend (fase 1), implementada
│   ├── 02-reserva-cita.md            # spec de la reserva de cita (fase 2), aprobada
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
| `scripts/` | Utilidades de desarrollo; `validar.py` se ejecuta antes de cada PR | No |
| `n8n-workflows/` | Flujos de n8n exportados en JSON | No |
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
- **Datos**: sin base de datos tradicional. Si hace falta registro, se usará una hoja de cálculo o un CSV fuera de `web/`.

## Cómo ver la web ahora

La forma recomendada es levantar el entorno con Docker (siguiente sección) y abrir <http://127.0.0.1:8080/>.

Si solo quieres ver el frontend sin Docker, puedes servir `web/` con Python (sin CSP, sin proxy y sin límites):

```powershell
cd web
python -m http.server 8080 --bind 127.0.0.1
```

No sirvas nunca la carpeta raíz del proyecto: `legacy/`, `specs/`, `docs/` y el `.env` no deben ser accesibles desde el navegador.

Los formularios **todavía no completan el envío**: Nginx ya acepta y valida `POST /api/reserva` y lo reenvía a n8n, pero el workflow de n8n aún no existe (issue #5), así que la respuesta es un 502 JSON y se muestra la alerta de error accesible. `/api/empleo` devuelve 404 JSON hasta la fase 3.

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
6. Tras cambiar algo en `web/` o `nginx/`, reconstruir la imagen de Nginx: `docker compose up -d --build nginx`. Si cambias `API_KEY_RESERVA` en `.env`, recrea Nginx con `docker compose up -d nginx` para que la plantilla se vuelva a procesar.

Notas:

- Todos los puertos se publican solo en `127.0.0.1`; el SMTP de Mailpit (1025) no se publica y solo es accesible dentro de la red interna `safevita`.
- Versiones fijadas: `nginx:1.30.9-alpine` (base de `nginx/Dockerfile`), `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`. Actualizarlas es una tarea aparte.
- Nginx ya aplica la CSP y las cabeceras de seguridad, sirve los tipos MIME correctos, hace de proxy de `POST /api/reserva` con `X-Api-Key`, limita tamaño y peticiones y bloquea rutas internas (issue #4). La clave `API_KEY_RESERVA` no se copia en la imagen: se inyecta al arrancar con `envsubst` desde `.env`.
- El workflow de n8n, los correos y el CSV llegan en la issue #5; las pruebas globales y el informe de la fase 2, en la #6.
- No usar datos personales reales: Mutua SafeVita es ficticia.

## Hoja de ruta

| Fase | Contenido | Spec | Estado |
|---|---|---|---|
| 0 | Estructura, README y versión original archivada | — | Hecho |
| 1 | Frontend nuevo: 3 páginas, CSS con variables, accesibilidad y validación en JS | [`00-seguridad.md`](specs/00-seguridad.md), [`01-ui-ux.md`](specs/01-ui-ux.md) | Hecho |
| 2 | Docker Compose (Nginx + n8n + Mailpit) y automatización de la reserva de cita | [`00-seguridad.md`](specs/00-seguridad.md), [`02-reserva-cita.md`](specs/02-reserva-cita.md) | En curso: Docker Compose base (#3) y Nginx seguro (#4) hechos; pendientes workflow n8n (#5) y pruebas/informe (#6) |
| 3 | Automatización de recepción de CV | `specs/03-solicitud-empleo.md` | Pendiente |
| 4 | Extras, de uno en uno: instrucciones de preparación para pruebas, consulta/cancelación por código, encuesta de satisfacción | — | Idea |

## Decisiones

- Se escribe primero la spec y después el código; cada cambio debe poder comprobarse con los criterios de aceptación de su spec.
- CSS propio sin Bootstrap; JavaScript sin librerías; sin CDN, sin cookies y sin analítica.
- No se recogen contraseñas, tarjetas ni datos de salud. El correo de reserva será un **acuse de solicitud** (con código de referencia), no una cita confirmada, porque no hay agenda real.
- La validación en el navegador es solo comodidad: la validación real se hará en n8n.
- Los flujos de n8n se guardan como JSON en `n8n-workflows/`, sin credenciales. Los secretos van en `.env` (ignorado por git).
- `web/` es la única carpeta que se publica.

## Créditos

Iconos de Flaticon y demás atribuciones: ver el pie de página de la web nueva o el de la versión original en `legacy/v1-bootstrap/indexMutuaB.html`.
