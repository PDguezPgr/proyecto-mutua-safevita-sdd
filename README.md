# Mutua SafeVita — web + automatizaciones (SDD)

> Proyecto personal de aprendizaje. **Mutua SafeVita es una mutua médica ficticia**: no existe, no presta servicios reales y no debe usarse con datos personales reales.

Este repositorio muestra cómo una web estática hecha años atrás (HTML + CSS + Bootstrap) se va actualizando poco a poco con desarrollo guiado por especificaciones (SDD), Docker y n8n. La idea es que las specs, el registro de tareas y el historial de commits cuenten la evolución del proceso.

## Estado

**Fase 1 completada (frontend), fase 2 completada y probada en local (Docker Compose + reserva de cita) y fase 3 completada y probada en local (solicitud de empleo con CV: backend en la issue #8, PR #32 mergeada, y pruebas de fase 3 e informe en la issue #9, PR #33 mergeada).** La web nueva está en `web/`: tres páginas con HTML semántico, CSS propio sin Bootstrap, JavaScript propio sin librerías, imágenes optimizadas y formularios validados en el navegador. No hay despliegue en producción previsto (HTTPS/HSTS real, IP/VPN, SMTP real y secretos de producción quedan fuera de alcance); la revisión final de seguridad en local está hecha en la issue #10 (informe en [`docs/informe-revision-final.md`](docs/informe-revision-final.md)).

La reserva de cita funciona de principio a fin en local con Docker Compose (`docker-compose.yml`): Nginx sirve `web/` en `http://127.0.0.1:8080/` con CSP, cabeceras de seguridad, límites y proxy de `/api/reserva` hacia n8n (issues #3 y #4); el workflow de n8n (issue #5, exportado en `n8n-workflows/reserva-cita.json`) valida la solicitud, genera el código `SV-XXXXXX`, envía el acuse al paciente y el aviso interno (visibles en Mailpit, `http://127.0.0.1:8025`) y guarda una fila enmascarada en el CSV del volumen `n8n_data`. Las pruebas globales de la fase 2 y el informe de seguridad están hechos (issue #6): incluyen pruebas negativas y de éxito, extremo a extremo en navegador real, rotación de `API_KEY_RESERVA` y la corrección de tres fallos (CSP duplicada, CORS `*` y ejecuciones de n8n con PII).

La **solicitud de empleo** también funciona de principio a fin en local (issue #8, PR #32 mergeada, y pruebas de la fase 3 en la issue #9): Nginx expone `POST /api/empleo` con su propia clave `API_KEY_EMPLEO`, límite de peticiones, 6 MiB y validación de método y `Content-Type`; el workflow de n8n (`n8n-workflows/solicitud-empleo.json`, 15 nodos) valida campos, listas blancas, honeypot y el CV (extensión, MIME, firma mágica, DOCX mínimo, 5 MiB y nombre), genera el código `EMP-XXXXXX`, envía primero el aviso interno a RRHH con el CV adjunto como `CV-<32 hex>.<ext>` y después el acuse al candidato sin adjunto, escribe una fila enmascarada en `empleo.csv` y responde JSON. Las pruebas de la fase 3 (spec 03, criterios 6.1–6.4) están hechas y pasan en local: **685 comprobaciones de servidor en 6 baterías (0 fallos)**, E2E real de éxito (52 PASS / 0 FAIL / 5 hallazgos), E2E real de error forzado 415 (44 PASS / 0 FAIL), revisión de secretos (8/0) y limpieza final (20/0). El informe [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md) recoge los resultados y un **hallazgo abierto**: los campos de texto del formulario pueden quedar en páginas libres/WAL del `database.sqlite` interno de n8n aunque no haya filas vivas ni copia del CV; es un riesgo abierto que se revisa en la revisión final (issue #10; aceptado y documentado como limitación conocida de n8n 3.7.6), no un fallo del contrato.

- Qué se ha hecho y cómo se ha probado: [`specs/01-ui-ux.md`](specs/01-ui-ux.md), [`specs/02-reserva-cita.md`](specs/02-reserva-cita.md), [`specs/03-solicitud-empleo.md`](specs/03-solicitud-empleo.md), [`docs/informe-seguridad-fase-1.md`](docs/informe-seguridad-fase-1.md), [`docs/informe-seguridad-fase-2.md`](docs/informe-seguridad-fase-2.md), [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md) y el informe final [`docs/informe-revision-final.md`](docs/informe-revision-final.md).
- Seguridad (clasificación de los 27 requisitos): [`specs/00-seguridad.md`](specs/00-seguridad.md).
- Registro de tareas realizadas: [`docs/ai-log.md`](docs/ai-log.md).
- Cómo se trabaja (ramas, issues, PR, GitHub Projects): [`docs/flujo-de-trabajo.md`](docs/flujo-de-trabajo.md) y [`AGENTS.md`](AGENTS.md).
- Demo de la fase 3 (opción A): [`docs/demo.md`](docs/demo.md) (guion y datos ficticios), [`docs/demo/`](docs/demo/README.md) (15 capturas reales y reglas) y [`demo-fase-3-safevita.mp4`](docs/demo/demo-fase-3-safevita.mp4) (vídeo adjunto, 3:05).

## Esquema de carpetas

```
proyecto-mutua-safevita-sdd/
├── .github/                          # configuración de GitHub
│   ├── ISSUE_TEMPLATE/
│   │   ├── tarea.md                  # plantilla para nuevas tareas
│   │   ├── bug.md                    # plantilla para errores
│   │   └── config.yml                # permite crear issues en blanco
│   ├── dependabot.yml                # configuración de Dependabot (PRs de versión desactivadas; issues #10 y #41)
│   └── pull_request_template.md      # checklist que se rellena en cada PR
├── docs/                             # documentación de proceso (no se publica)
│   ├── ai-log.md                     # registro cronológico de cada tarea realizada
│   ├── demo.md                       # demo de la fase 3: guion, datos ficticios, capturas y vídeo (issues #34 y #36)
│   ├── demo/                         # capturas reales y vídeo adjunto de la demo (issue #36)
│   │   ├── README.md                 # reglas, tabla de capturas incluidas/no incluidas y pesos
│   │   ├── 01-portada.png ... 15-error-415.png  # 15 capturas reales (≤250 KB cada una)
│   │   └── demo-fase-3-safevita.mp4  # vídeo de 3:05 (2,89 MB; voz sintética es-ES, sin narración humana)
│   ├── flujo-de-trabajo.md           # ramas, issues, PR, GitHub Projects y Git Bash
│   ├── informe-seguridad-fase-1.md   # comprobaciones, fallos y pendientes de la fase 1
│   ├── informe-seguridad-fase-2.md   # pruebas, fallos corregidos y riesgos de la fase 2
│   ├── informe-seguridad-fase-3.md   # pruebas de la fase 3, E2E real, hallazgo SQLite y riesgos
│   └── informe-revision-final.md     # revisión final en local: gitleaks, Dependabot, Trivy, SQLite y 27 puntos (issue #10)
├── legacy/                           # material original, sin modificar (no se publica)
│   └── v1-bootstrap/                 # versión antigua con Bootstrap
│       ├── indexMutuaB.html          # portada original
│       ├── reservaOnlineB.html       # reserva original
│       ├── solicitudTrabajoB.html    # empleo original
│       ├── MutuaStylesB.css          # estilos originales
│       └── README.md                 # problemas conocidos de la versión original
├── n8n-workflows/                    # flujos de n8n exportados en JSON (fase 2-3)
│   ├── reserva-cita.json             # workflow de reserva, sin credenciales (issue #5)
│   └── solicitud-empleo.json         # workflow de empleo, sin credenciales ni webhookId (issue #8)
├── nginx/                            # configuración e imagen local de Nginx (fase 2)
│   ├── Dockerfile                    # imagen local: nginx:1.30.9-alpine + web/ + plantilla
│   ├── security-headers.conf         # cabeceras de seguridad comunes (CSP, etc.)
│   └── templates/
│       └── default.conf.template     # configuración completa; API_KEY_RESERVA y API_KEY_EMPLEO vía envsubst
├── scripts/                          # utilidades de desarrollo
│   ├── demo_empleo.py                # apoyo para la demo: ficheros ficticios y limpieza local (issue #34)
│   ├── prueba_reserva.sh             # prueba manual de la reserva desde Git Bash (issue #5)
│   └── validar.py                    # validador automático previo a cada PR (Python estándar)
├── specs/                            # fuente de la verdad (SDD)
│   ├── 000-plantilla-spec.md         # plantilla para nuevas specs
│   ├── 00-seguridad.md               # 27 requisitos clasificados y reglas permanentes
│   ├── 01-ui-ux.md                   # spec del frontend (fase 1), implementada
│   ├── 02-reserva-cita.md            # spec de la reserva de cita (fase 2), aprobada
│   ├── 03-solicitud-empleo.md        # spec de solicitud de empleo con CV (fase 3), aprobada; #8 y #9 hechas en local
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
├── .gitleaksignore                   # falsos positivos justificados de gitleaks (issue #10)
├── AGENTS.md                         # cómo trabajan los agentes de IA en este repo
├── docker-compose.yml                # Nginx + n8n + Mailpit (fases 2 y 3)
└── README.md                         # este archivo
```

| Ruta | Qué es | ¿Se publica en la web? |
|---|---|---|
| `web/` | Frontend nuevo (HTML, CSS, JS, imágenes) | **Sí**, es lo único que se sirve |
| `specs/` | Especificaciones y reglas del proyecto | No |
| `docs/` | Ai-log, guía de flujo de trabajo, informes y demo (guion, capturas y vídeo) | No |
| `legacy/` | Versión original con Bootstrap, como referencia | No |
| `nginx/`, `.dockerignore` | Configuración de Nginx (plantilla y cabeceras) e imagen local construida con `Dockerfile` | No (se copia a la imagen) |
| `scripts/` | Utilidades de desarrollo: `validar.py` (antes de cada PR), `prueba_reserva.sh` (prueba manual en Git Bash) y `demo_empleo.py` (apoyo para la demo) | No |
| `n8n-workflows/` | Flujos de n8n exportados en JSON, sin credenciales (`reserva-cita.json`, `solicitud-empleo.json`) | No |
| `docker-compose.yml`, `.env.example` | Infraestructura local (Nginx + n8n + Mailpit); el `.env` real no se versiona | No |
| `.github/` | Plantillas de issues y PR y configuración de Dependabot | No |
| `.gitleaksignore` | Huellas de falsos positivos de `gitleaks` justificadas (issue #10) | No |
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
- **Datos**: sin base de datos tradicional. El registro de reservas (`reservas.csv`) y el de candidaturas (`empleo.csv`) son CSV enmascarados en el volumen privado `n8n_data`, siempre fuera de `web/`; el CV no se archiva, solo viaja como adjunto del aviso interno a RRHH.

## Cómo ver la web ahora

La forma recomendada es levantar el entorno con Docker (siguiente sección) y abrir <http://127.0.0.1:8080/>.

Si solo quieres ver el frontend sin Docker, puedes servir `web/` con Python (sin CSP, sin proxy y sin límites):

```powershell
cd web
python -m http.server 8080 --bind 127.0.0.1
```

No sirvas nunca la carpeta raíz del proyecto: `legacy/`, `specs/`, `docs/` y el `.env` no deben ser accesibles desde el navegador.

Los formularios de **reserva** y de **empleo** ya completan el envío en local: el navegador llama a `POST /api/reserva` o `POST /api/empleo`, Nginx lo reenvía a n8n con la cabecera secreta correspondiente, el workflow valida, responde con el código (`SV-XXXXXX` o `EMP-XXXXXX`) o con el error en español, y los dos correos quedan en Mailpit. El workflow de empleo tiene que estar importado, con sus credenciales y publicado (sección «Workflow de empleo en n8n»); si no, `/api/empleo` responde 502 JSON.

## Demo de la fase 3 (opcional)

La demo de la solicitud de empleo con CV (opción A) está documentada en [`docs/demo.md`](docs/demo.md) (guion de 3:05, datos ficticios fijos y guía) y [`docs/demo/`](docs/demo/README.md):

- **15 capturas reales** (≤250 KB cada una; 1,19 MB en total) y el **vídeo adjunto** [`demo-fase-3-safevita.mp4`](docs/demo/demo-fase-3-safevita.mp4) (3:05; 2,89 MB; 1920×1080; voz sintética es-ES y rótulos; sin narración humana). Las capturas las grabó el autor en local; el vídeo es un montaje con esas capturas y dos paneles de salida real (`empleo.csv` y logs del 415). Está dentro del repositorio, sin alojamiento externo y sin demo simulada en el frontend.
- Para preparar los ficheros ficticios (un PDF válido y un `.exe` inerte) y limpiar el entorno de prueba (Mailpit, `empleo.csv` y el temporal de n8n; sin tocar `reservas.csv` ni la base de datos), desde la raíz del repositorio:

  ```powershell
  python -X utf8 scripts/demo_empleo.py preparar
  python -X utf8 scripts/demo_empleo.py limpiar
  ```

- Para el error 415 de las capturas y el vídeo se usó `demo-local/cv-falso.pdf`, una copia de `cv-malicioso.exe` con extensión `.pdf` (cabecera `MZ`, 27 bytes): el navegador la acepta y el servidor la rechaza por firma (`archivo_firma`). Se crea con `Copy-Item demo-local\cv-malicioso.exe demo-local\cv-falso.pdf` después de `preparar`.
- `demo-local/` está ignorado por git. El guion de [`docs/demo.md`](docs/demo.md) explica cómo reproducir la demo o rehacer capturas y vídeo.

## Cómo levantar el entorno con Docker (fases 2 y 3)

Requisitos: **Docker Desktop** arrancado (con Docker Compose v2) y Python solo para generar los secretos.

> Si el proyecto está en un disco extraíble como `F:`, Docker Desktop en Windows no puede montar esa carpeta dentro de los contenedores. Por eso Nginx se construye con `nginx/Dockerfile` (que copia `web/` y la configuración dentro de la imagen) en lugar de usar *bind mounts*; ver [`specs/02-reserva-cita.md`](specs/02-reserva-cita.md), sección 4.1.

1. Crear el `.env` local a partir del ejemplo y cambiar los cuatro secretos (`.env` está en `.gitignore` y nunca se sube):
   ```powershell
   Copy-Item .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   Copia el valor generado en `N8N_ENCRYPTION_KEY` y repite para `N8N_USER_MANAGEMENT_JWT_SECRET`, `API_KEY_RESERVA` y `API_KEY_EMPLEO`. Las dos claves `API_KEY_*` deben ser distintas entre sí y solo usar letras, números, `-` y `_`.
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
6. Tras cambiar algo en `web/` o `nginx/`, reconstruir la imagen de Nginx: `docker compose up -d --build nginx`. Si cambias `API_KEY_RESERVA` o `API_KEY_EMPLEO` en `.env`, actualiza también la credencial Header Auth correspondiente de n8n (`SafeVita - Reserva X-Api-Key` o `SafeVita - Empleo X-Api-Key`), reinicia n8n (`docker compose restart n8n`) y recrea Nginx (`docker compose up -d --force-recreate nginx`) para que la plantilla se vuelva a procesar. Para `API_KEY_RESERVA` el procedimiento probado está en [`docs/informe-seguridad-fase-2.md`](docs/informe-seguridad-fase-2.md), sección 5; para `API_KEY_EMPLEO` se probó igual en las issues #8 y #9 (la clave antigua deja de valer directa → 403, sin clave → 403 y la nueva funciona por Nginx → 200; detalle en [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md), sección 5).

Notas:

- Todos los puertos se publican solo en `127.0.0.1`; el SMTP de Mailpit (1025) no se publica y solo es accesible dentro de la red interna `safevita`.
- Versiones fijadas: `nginx:1.30.9-alpine` (base de `nginx/Dockerfile`), `n8nio/n8n:3.7.6` y `axllent/mailpit:v1.35.1`. Dependabot (`.github/dependabot.yml`) se configuró en la issue #10 para avisar semanalmente de versiones nuevas, pero sus PRs de versión quedaron desactivadas al cerrar el proyecto formativo (issue #41); el archivo conserva la configuración y la nota explicativa por si se retoma.
- Nginx ya aplica la CSP y las cabeceras de seguridad, sirve los tipos MIME correctos, hace de proxy de `POST /api/reserva` y `POST /api/empleo` con su `X-Api-Key`, limita tamaño y peticiones (`/api/empleo` tiene zona propia, 6 MiB y solo POST multipart con boundary) y bloquea rutas internas (issues #4 y #8). Las claves `API_KEY_RESERVA` y `API_KEY_EMPLEO` no se copian en la imagen: se inyectan al arrancar con `envsubst` desde `.env` (`NGINX_ENVSUBST_FILTER` cubre las dos). En las respuestas 200 oculta la CSP propia de n8n y sus cabeceras CORS `*` para que el navegador reciba solo las de Nginx (issue #6).
- Los workflows de reserva (`n8n-workflows/reserva-cita.json`) y de empleo (`n8n-workflows/solicitud-empleo.json`) se importan en n8n y se les reasignan las credenciales (secciones siguientes). En esta instalación local ya están creados y publicados.
- Los CSV se crean solo en `/home/node/.n8n/safevita/` (`reservas.csv` y `empleo.csv`, volumen `n8n_data`, nunca dentro de `web/`): `docker compose exec -T n8n cat /home/node/.n8n/safevita/reservas.csv` (o `empleo.csv`). Los correos se ven en Mailpit (<http://127.0.0.1:8025/>).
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

## Workflow de empleo en n8n: importación y credenciales (issue #8)

El recorrido de una candidatura es: navegador → `POST /api/empleo` en Nginx (que inyecta `X-Api-Key` con `API_KEY_EMPLEO`, exige `multipart/form-data` con boundary, corta cuerpos de más de 6 MiB y limita a 5 peticiones/minuto con ráfaga de 3) → `POST /webhook/empleo` en n8n → workflow `Mutua SafeVita - Solicitud de empleo` (15 nodos). El workflow valida los campos, las listas blancas y el CV, genera el código `EMP-XXXXXX`, envía primero el aviso interno a RRHH con el CV adjunto como `CV-<32 hex>.<ext>` y después el acuse al candidato sin adjunto, escribe la fila enmascarada en `empleo.csv` y responde JSON. Si algo falla (SMTP, CSV, generación del código) responde un 502 genérico.

El JSON exportado (`n8n-workflows/solicitud-empleo.json`) **no contiene credenciales ni `webhookId`** y está inactivo (`active: false`). La importación limpia se ha probado en `n8nio/n8n:3.7.6`: `Successfully imported 1 workflow`, 15 nodos, `jsCode` intacto, sin credenciales.

1. **Importar con un `webhookId`**: n8n 3.7.6 necesita un `webhookId` en el nodo `Webhook empleo` para registrar el webhook productivo; si falta, el webhook no existe aunque se publique. No se versiona (igual que en la reserva): añade un UUID a ese nodo en una copia temporal antes de importar. En la instalación local el workflow se importó así:
   ```powershell
   python -X utf8 -c "import json, uuid; d = json.load(open('n8n-workflows/solicitud-empleo.json', encoding='utf-8')); [n.__setitem__('webhookId', str(uuid.uuid4())) for n in d['nodes'] if n['name'] == 'Webhook empleo']; json.dump(d, open('solicitud-empleo-import.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)"
   docker compose cp solicitud-empleo-import.json n8n:/tmp/solicitud-empleo-import.json
   docker compose exec -T n8n n8n import:workflow --input=/tmp/solicitud-empleo-import.json
   Remove-Item solicitud-empleo-import.json
   ```
   El archivo `solicitud-empleo-import.json` es temporal y no debe quedar en el repo. La importación por CLI deja el workflow inactivo. Desde la interfaz de n8n también se puede usar el menú `...` del editor → *Import from File...*.
2. Crear o reasignar las credenciales en **Credentials** de n8n (<http://127.0.0.1:5678/>):
   - **Header Auth** `SafeVita - Empleo X-Api-Key`: *Name* `X-Api-Key`, *Value* el valor de `API_KEY_EMPLEO` de tu `.env`. Se asigna al nodo `Webhook empleo`.
   - **SMTP** `SafeVita - Mailpit local`: *Host* `mailpit`, *Port* `1025`, sin usuario, contraseña ni TLS (solo local). Se asigna a `Enviar aviso RRHH` y `Enviar acuse`. Es la misma credencial SMTP de la reserva; si ya existe, solo hay que asignarla en los dos nodos de correo.
3. Guardar y pulsar **Publish** (botón arriba a la derecha en n8n 3.7.6) o publicar por CLI (`docker compose exec -T n8n n8n publish:workflow --id=<id>`); la CLI valida que las credenciales ya estén asignadas (si faltan, lo dice y no publica). Sin publicar, `/webhook/empleo` no existe y Nginx devuelve 502 JSON. Tras publicar o reiniciar n8n, el webhook tarda unos 20–35 s en registrarse. El workflow de reserva no se toca.
4. El CSV se guarda en `/home/node/.n8n/safevita/empleo.csv` (se crea con cabecera si no existe; las columnas están en la spec 03, sección 4.7): `docker compose exec -T n8n cat /home/node/.n8n/safevita/empleo.csv`. Permanece en el volumen privado `n8n_data` tras `docker compose down` y `up -d`; para borrarlo, elimínalo a mano o usa `docker compose down -v`.
5. Los avisos del workflow se escriben con `console.log` y prefijo `[empleo]` (`INFO solicitud validada`, `INFO candidatura preparada`, `WARN solicitud rechazada`, `WARN intento honeypot`): solo llevan un id corto de petición, el código `EMP-XXXXXX` o los nombres de campos/comprobaciones fallidas, nunca valores del formulario, el nombre original del archivo, el adjunto generado ni el contenido del CV. Se ven con `docker compose logs n8n`. El log propio de Nginx (`safevita`) solo guarda IP, fecha, método, ruta sin query string, protocolo, estado y bytes; no guarda User-Agent, cuerpos ni nombres de archivo.
6. **Retención del CV**: el workflow lo maneja en memoria y las ejecuciones no se guardan (`execution_entity` y `execution_data` quedan en `(0,0)`). Matiz comprobado en n8n 3.7.6: mientras dura la petición n8n escribe el binario de forma temporal en `/home/node/.n8n/storage/workflows/<id>/executions/temp/binary_data` y en `/tmp`, y lo borra al terminar; después `/home/node/.n8n/storage` queda vacío y `n8nEventLog.log` no contiene la marca del CV ni datos personales. La única copia persistente es el adjunto del aviso a RRHH en Mailpit (`mailpit_data`): vacía Mailpit (<http://127.0.0.1:8025/> o `DELETE /api/v1/messages`) al terminar las pruebas. **Matiz de la issue #9 (limitación abierta)**: aunque no haya filas vivas ni copia del CV, los campos de texto del formulario pueden quedar en páginas libres y en el WAL de `database.sqlite` de n8n hasta que se reutilicen o se compacte; el binario/marca del PDF no aparece y un `VACUUM` en una copia lo elimina (detalle en [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md), sección 4.1). No uses currículums ni datos reales.
7. **Rotación de `API_KEY_EMPLEO`** (probada en las issues #8 y #9): genera una clave nueva, cámbiala en `.env` y en la credencial `SafeVita - Empleo X-Api-Key`, reinicia n8n (`docker compose restart n8n`) y recrea Nginx (`docker compose up -d --force-recreate nginx`). La clave antigua deja de valer directo a n8n (403) y la nueva funciona a través de Nginx; los clientes que envíen su propia `X-Api-Key` por Nginx no la necesitan, porque Nginx sobrescribe la cabecera.

Notas y limitaciones conocidas del workflow de empleo (detalle en [`specs/03-solicitud-empleo.md`](specs/03-solicitud-empleo.md)):

- **Sin transacción**: si falla Mailpit/SMTP se responde 502 sin escribir en el CSV; si falla la escritura del CSV (por ejemplo, en solo lectura) después de enviar los correos se responde 502 y el CSV no cambia, pero los dos correos ya habían salido.
- **Multipart mal formado**: directo a n8n (`127.0.0.1:5678`) con la clave válida, un cuerpo vacío o solo con `--X--` llega al workflow y devuelve 400 `{ "ok": false, "mensaje": "Revisa los datos del formulario." }`; un multipart truncado o basura sin boundary real lo rechaza n8n antes del workflow con su propio JSON `{ "code": 400, "message": "The submitted form data could not be parsed." }`. A través de Nginx ambos casos salen como el 400 JSON del contrato.
- **Nombre original del CV**: n8n 3.7.6 sanea el `filename` antes del workflow (formidable corta por `\` y `sanitizeFilename` aplica `basename` y cambia `\` por `/`). Por eso `../cv.pdf`, `..\cv.pdf` o `carpeta/cv.pdf` llegan como `cv.pdf` y se aceptan (el aviso muestra `cv.pdf` y el adjunto es `CV-<32 hex>.pdf`); el validador mantiene defensa en profundidad y rechaza `..`, caracteres de control, U+FFFD o más de 255 caracteres con 400 `archivo_nombre`. Detalle y resultados reales en la spec 03, sección 4.4.1.
- **Honeypot**: `website` relleno responde 200 genérico sin código, sin correos, sin fila en el CSV y sin procesar el CV.
- **Residuo SQLite de n8n (hallazgo abierto de la issue #9)**: tras un envío válido, los campos de texto del formulario pueden quedar en páginas libres y en el WAL del `database.sqlite` interno de n8n aunque `execution_entity`/`execution_data` estén en `(0,0)`, `storage` quede vacío y la marca/binario del PDF no aparezca; 0 coincidencias en filas vivas y un `VACUUM` en una copia lo elimina. No es un fallo del contrato de la fase 3, pero es un riesgo abierto documentado en la revisión final (issue #10): se acepta como limitación conocida de n8n 3.7.6, con recomendación de mantenimiento (compactar/`VACUUM` con n8n parado o recrear el volumen). Detalle en [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md), sección 4.1, y en [`docs/informe-revision-final.md`](docs/informe-revision-final.md).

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
| 2 | Docker Compose (Nginx + n8n + Mailpit) y automatización de la reserva de cita | [`00-seguridad.md`](specs/00-seguridad.md), [`02-reserva-cita.md`](specs/02-reserva-cita.md) | Hecho en local: Docker Compose (#3), Nginx seguro (#4), workflow de reserva (#5) y pruebas globales e informe (#6, PR #20 mergeada). Sin despliegue en producción previsto; revisión final de seguridad en local hecha en la issue #10 (ver [`docs/informe-revision-final.md`](docs/informe-revision-final.md)) |
| 3 | Automatización de recepción de CV | [`00-seguridad.md`](specs/00-seguridad.md), [`03-solicitud-empleo.md`](specs/03-solicitud-empleo.md) | Spec 03 aprobada (PR #31). Backend de empleo hecho y probado en local (issue #8, PR #32 mergeada, criterios 6.1–6.3). Pruebas de la fase 3 e informe hechos en local (issue #9, PR #33 mergeada, criterios 6.4): 685 comprobaciones, E2E real de éxito y error forzado, limpieza. Revisión final de seguridad en local hecha en la issue #10 (informe final, con el residuo SQLite aceptado y documentado); producción real no prevista. Demo de la fase 3 (opción A) con guion, 15 capturas reales y vídeo adjunto en `docs/demo/` (issues #34 y #36) |
| 4 | Extras, de uno en uno: instrucciones de preparación para pruebas, consulta/cancelación por código, encuesta de satisfacción | — | Idea |

## Decisiones

- Se escribe primero la spec y después el código; cada cambio debe poder comprobarse con los criterios de aceptación de su spec.
- CSS propio sin Bootstrap; JavaScript sin librerías; sin CDN, sin cookies y sin analítica.
- No se recogen contraseñas, tarjetas ni datos de salud. El correo de reserva será un **acuse de solicitud** (con código de referencia), no una cita confirmada, porque no hay agenda real.
- La validación en el navegador es solo comodidad: la validación real se hará en n8n.
- Los flujos de n8n se guardan como JSON en `n8n-workflows/`, sin credenciales. Los secretos van en `.env` (ignorado por git).
- El CSV de reservas vive en el volumen privado `n8n_data` con email, teléfono y mensaje enmascarados (sin nombre ni apellidos), y n8n no guarda ejecuciones ni en éxito ni con errores para no almacenar datos personales; con `EXECUTIONS_DATA_PRUNE=false` las ejecuciones no guardadas se borran físicamente al terminar. Se mantiene dentro de `n8n_data` por decisión del autor (es más ordenado); la spec 00 (requisito 3 y sección 2) se actualizó para reflejarlo.
- La solicitud de empleo sigue el mismo patrón: CSV enmascarado `empleo.csv` en `n8n_data` (sin nombre, apellidos, población, email/teléfono completos, mensaje, URL, nombre original del CV ni contenido), honeypot `website`, lista blanca de 14 puestos y `privacidad=acepto` (en multipart no hay booleanos). El CV no se archiva: solo se adjunta al aviso interno a RRHH con nombre generado `CV-<32 hex>.<ext>`; n8n 3.7.6 lo escribe de forma temporal en su `storage` y en `/tmp` y lo borra al terminar (comprobado en la #8 y repetido en la #9; la spec 03 se actualizó para ser honesta con este matiz). Matiz de la #9: los campos de texto del formulario pueden quedar en páginas libres/WAL del `database.sqlite` de n8n aunque no haya filas vivas ni copia del CV; es un riesgo abierto documentado en la revisión final (issue #10): aceptado como limitación conocida de n8n 3.7.6 (compactar/`VACUUM` con n8n parado o recrear el volumen), detalle en [`docs/informe-seguridad-fase-3.md`](docs/informe-seguridad-fase-3.md), sección 4.1, y en [`docs/informe-revision-final.md`](docs/informe-revision-final.md). `hora` es opcional porque el campo del formulario no es obligatorio. Los nombres con ruta (`../`, `..\`, `carpeta/`) los reduce n8n a su nombre base antes del workflow; el validador mantiene defensa en profundidad y el nombre original nunca se usa como ruta ni adjunto.
- La demo de la fase 3 es la opción A (guion, capturas reales y vídeo montado). Por decisión del autor, el vídeo se adjunta al repositorio en `docs/demo/demo-fase-3-safevita.mp4` (2,89 MB; ≤4 MB), sin alojamiento externo; las capturas son ligeras (≤250 KB cada una; ≤3 MB en total) y el vídeo lleva voz sintética es-ES y rótulos. No es una grabación de pantalla ni una demo simulada.
- `web/` es la única carpeta que se sirve en la web; sería la única que se publicaría si algún día se decide publicar (no hay despliegue en producción previsto).
- No hay despliegue en producción previsto: Mutua SafeVita es ficticia y publicarla añadiría riesgos innecesarios (formulario con CV y datos personales). La issue #10 pasó a ser la revisión final de seguridad en local (`gitleaks`, Dependabot, Trivy, decisión sobre el residuo SQLite, repaso de los 27 requisitos e informe final en [`docs/informe-revision-final.md`](docs/informe-revision-final.md)). Si algún día se decide publicar, se abrirá otra issue con proveedor, dominio, HTTPS/HSTS real, SMTP real e IP/VPN del editor.
- Dependabot quedó desactivado para PRs de versión al cerrar el proyecto formativo (issue #41). La idea inicial era mantener un seguimiento continuado de las imágenes fijadas, pero una vez terminado el proyecto no aporta y una lista de PRs automáticas sin atender daría una imagen de dejadez. La PR #40 (`nginx:1.31.0-alpine`) se cerró sin mergear tras comprobar que empeoraba el escaneo de Trivy (281 hallazgos y 1 CRITICAL frente a 19 y 0 CRITICAL de `nginx:1.30.9-alpine`).

## Créditos

Iconos de Flaticon y demás atribuciones: ver el pie de página de la web nueva o el de la versión original en `legacy/v1-bootstrap/indexMutuaB.html`.
