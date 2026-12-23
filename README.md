# Mutua SafeVita — web + automatizaciones (SDD)

> Proyecto personal de aprendizaje. **Mutua SafeVita es una mutua médica ficticia**: no existe, no presta servicios reales y no debe usarse con datos personales reales.

Este repositorio muestra cómo una web estática hecha años atrás (HTML + CSS + Bootstrap) se va actualizando poco a poco con desarrollo guiado por especificaciones (SDD), Docker y n8n. La idea es que las specs, el registro de tareas y el historial de commits cuenten la evolución del proceso.

## Estado

**Fase 1 completada (frontend).** La web nueva está en `web/`: tres páginas con HTML semántico, CSS propio sin Bootstrap, JavaScript propio sin librerías, imágenes optimizadas y formularios validados en el navegador. Todavía **no hay backend**: los formularios llaman a `POST /api/reserva` y `POST /api/empleo`, que responderán cuando se monte Docker Compose + Nginx + n8n en la fase 2. Hasta entonces, al enviar se muestra una alerta de error accesible.

- Qué se ha hecho y cómo se ha probado: [`specs/01-ui-ux.md`](specs/01-ui-ux.md) y [`docs/informe-seguridad-fase-1.md`](docs/informe-seguridad-fase-1.md).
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
├── nginx/                            # configuración de Nginx (fase 2)
│   └── .gitkeep
├── scripts/                          # utilidades de desarrollo (Python estándar)
│   └── validar.py                    # validador automático previo a cada PR
├── specs/                            # fuente de la verdad (SDD)
│   ├── 000-plantilla-spec.md         # plantilla para nuevas specs
│   ├── 00-seguridad.md               # 27 requisitos clasificados y reglas permanentes
│   ├── 01-ui-ux.md                   # spec del frontend (fase 1), implementada
│   ├── 02-reserva-cita.md            # spec de la reserva de cita (fase 2), propuesta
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
├── .gitattributes                    # finales de línea consistentes (LF)
├── .gitignore                        # excluye .env, datos locales y entornos virtuales
├── AGENTS.md                         # cómo trabajan los agentes de IA en este repo
└── README.md                         # este archivo
```

| Ruta | Qué es | ¿Se publica en la web? |
|---|---|---|
| `web/` | Frontend nuevo (HTML, CSS, JS, imágenes) | **Sí**, es lo único que se sirve |
| `specs/` | Especificaciones y reglas del proyecto | No |
| `docs/` | Ai-log, guía de flujo de trabajo e informes | No |
| `legacy/` | Versión original con Bootstrap, como referencia | No |
| `nginx/` | Configuración de Nginx (fase 2) | No (solo se copia al contenedor) |
| `scripts/` | Utilidades de desarrollo; `validar.py` se ejecuta antes de cada PR | No |
| `n8n-workflows/` | Flujos de n8n exportados en JSON | No |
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

- **Nginx**: sirve la web estática (HTML, CSS, JS, imágenes) y hace de puerta de entrada a n8n bajo `/api/`, para que el navegador no hable directamente con los webhooks. Añadirá las cabeceras de seguridad y el límite de peticiones.
- **n8n**: orquesta las automatizaciones (validar, generar código, enviar correos, dejar registro). Hace de "backend sin base de datos".
- **Mailpit** (solo en local): buzón de correo falso que captura los emails enviados, para probar sin cuentas reales.
- **Datos**: sin base de datos tradicional. Si hace falta registro, se usará una hoja de cálculo o un CSV fuera de `web/`.

## Cómo ver la web ahora

Solo hace falta Python (o cualquier servidor estático) y servir la carpeta `web/`:

```powershell
cd web
python -m http.server 8080 --bind 127.0.0.1
```

Abre `http://127.0.0.1:8080/`. No sirvas nunca la carpeta raíz del proyecto: `legacy/`, `specs/`, `docs/` y el futuro `.env` no deben ser accesibles desde el navegador.

En esta fase los formularios **no llegan a enviarse**: al pulsar "Enviar" verás la alerta de error porque `/api/reserva` y `/api/empleo` todavía no existen. Es lo esperado hasta la fase 2.

## Hoja de ruta

| Fase | Contenido | Spec | Estado |
|---|---|---|---|
| 0 | Estructura, README y versión original archivada | — | Hecho |
| 1 | Frontend nuevo: 3 páginas, CSS con variables, accesibilidad y validación en JS | [`00-seguridad.md`](specs/00-seguridad.md), [`01-ui-ux.md`](specs/01-ui-ux.md) | Hecho |
| 2 | Docker Compose (Nginx + n8n + Mailpit) y automatización de la reserva de cita | [`00-seguridad.md`](specs/00-seguridad.md), [`02-reserva-cita.md`](specs/02-reserva-cita.md) | Spec propuesta; pendiente de implementar (issues #3–#6) |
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
