# Flujo de trabajo — proyecto personal con agentes de IA

Este documento explica cómo se organiza el trabajo en este repositorio: ramas, issues,
GitHub Projects, pull requests, revisión y uso de Git Bash. Está pensado para un proyecto
personal con **un solo desarrollador** que se apoya en agentes de IA. Las instrucciones para
los agentes están en [`AGENTS.md`](../AGENTS.md).

## 1. La idea en tres piezas

| Pieza | Para qué sirve | Dónde vive |
|---|---|---|
| **GitHub Projects + Issues** | Planificar: qué queda por hacer, en qué orden, qué es cada tarea y sus subtareas | GitHub |
| **Ramas + Pull Requests** | Integrar: cada tarea se hace en su rama y se revisa en una PR antes de llegar a `dev` | GitHub |
| **`docs/ai-log.md`** | Registrar: qué se ha hecho de verdad, cuándo, cómo se probó y qué queda pendiente | Repositorio |

Y por encima de todo, las **specs** (`specs/`): qué debe hacer el proyecto y cómo se comprueba.
No se duplica información:

- Si falta una tarea → issue en el Project (con su checklist o sub-issues).
- Si falta definir comportamiento → se escribe la spec (o se actualiza) antes de programar.
- Si una tarea se termina → su entrada en `docs/ai-log.md` y criterios `[x]` en la spec.
- El estado de alto nivel (fases) → tabla de la hoja de ruta del `README.md`.

**Sobre el seguimiento "Daily"**: en un proyecto personal no aporta y añade ceremonia. Con
el tablero de Projects, las PR y el ai-log ya hay trazabilidad suficiente. Como mucho, al
cerrar cada fase conviene dedicar 10 minutos a revisar el tablero, cerrar el hito, actualizar
la hoja de ruta y escribir el informe de seguridad de la fase. Si algún día hay más personas
o el proyecto crece, se puede reconsiderar.

## 2. Ramas

| Rama | Sale de | Vuelve a | Para qué |
|---|---|---|---|
| `main` | — | — | Estado estable. **Solo se actualiza al cerrar el proyecto** (o hito acordado) con una PR desde `dev`. |
| `dev` | `main` | `main` al final | Integración de todas las tareas terminadas. |
| `tipo/numero-slug` | `dev` | `dev` vía PR | Una tarea = una issue = una rama = una PR. |

- Tipos de rama: `feat` (funcionalidad), `fix` (error), `docs` (documentación), `chore`
  (infraestructura/mantenimiento), `test` (pruebas), `refactor`.
- Ejemplos: `feat/4-docker-compose`, `docs/1-flujo-trabajo`, `fix/7-validacion-fecha`.
- Antes de abrir una rama, poner `dev` al día: `git switch dev` y `git pull --ff-only`.
- La rama se borra después del merge. En GitHub se puede activar *Automatically delete head
  branches* (Settings → General). En local, tras `git fetch --prune`, se comprueba que su
  contenido ya está en `dev` (`git diff --stat dev la-rama` sin salida) y se borra con
  `git branch -D la-rama`: con *Squash and merge* la rama no queda como ancestro de `dev` y
  `git branch -d` puede negarse.
- **Nunca** se hace commit directo a `main` o `dev` (salvo el commit inicial de importación
  que ya existe; ver sección 6) y **nunca** se hace `push --force` sobre ramas compartidas.

## 3. Issues, subtareas y GitHub Projects

### Cómo partir las tareas

- Una issue es una tarea con un resultado concreto y abarcable en una o pocas sesiones
  (orientativamente, media jornada o menos). Si es más grande, se divide.
- Cada issue lleva una spec relacionada (o la propia issue dice que hay que crearla) y copia
  los criterios de aceptación de la spec.
- **Subtareas**:
  - Si son pocas y simples, una lista `- [ ]` en el cuerpo de la issue (la plantilla ya la incluye).
  - Si son trabajo real que se puede completar por separado, crear **sub-issues** (issues
    hijas) desde la propia issue, en la sección "Sub-issues". Así cada hija se puede trabajar
    en su rama o agruparse, y el progreso se ve en la issue padre. Alternativa admitida:
    enlazarlas en la checklist con `- [ ] #12`.
- Plantillas disponibles en `.github/ISSUE_TEMPLATE/`: **Tarea** y **Error**. Se eligen al
  pulsar "New issue" en GitHub.

### Fase, prioridad y tipo: piezas nativas de GitHub (decisión del proyecto)

Para no crear campos personalizados en el Project se usan las piezas que GitHub ya trae:

| Concepto | Pieza | Valores | Cómo se aplica |
|---|---|---|---|
| **Fase** | *Milestone* (hito) del repositorio | `Fase 2 — Reserva`, `Fase 3 — Empleo`, `Producción` | En la issue: barra lateral → **Milestone** |
| **Prioridad** | *Label* (etiqueta) con color | `prioridad-alta` (rojo), `prioridad-media` (naranja), `prioridad-baja` (azul) | En la issue: barra lateral → **Labels** |
| **Tipo** | *Label* opcional | `feat`, `fix`, `docs`, `chore`, `test`, `seguridad` | En la issue o PR |

- Los **hitos** se crean una vez en *Issues → Milestones → New milestone* (nombre y descripción;
  la fecha límite es opcional). Muestran progreso (issues cerradas / total) y agrupan las
  tareas de una fase. En el Project se muestran marcando la columna `Milestone` en el menú de
  columnas, y se filtran con `milestone:"Fase 2 — Reserva"`.
- Las **etiquetas** de prioridad se crean en *Settings → Labels → New label*. Colores
  sugeridos (código hexadecimal):
  - `prioridad-alta`: `#B60205` (rojo)
  - `prioridad-media`: `#D97706` (naranja)
  - `prioridad-baja`: `#1D76DB` (azul)
  Se aplica **una sola** etiqueta de prioridad por issue. En el Project se muestran marcando
  la columna `Labels` y se filtran con `label:prioridad-alta`.
- Ventajas: menos configuración, colores visibles en issues y Project, y los hitos dan una
  barra de progreso natural por fase.
- Límites a tener en cuenta: las etiquetas no se pueden usar para agrupar u ordenar la tabla
  como un campo de selección única (se usa el filtro); los hitos son del repositorio (no
  sirven para notas sueltas del Project ni para items de otro repositorio). Si más adelante
  hace falta ordenar por prioridad, se puede añadir entonces un campo `Prioridad`.

### Configurar GitHub Projects (una vez)

1. En GitHub, abre **Projects** (pestaña superior o tu perfil) → **New project** → plantilla
   **Board** → nombre, por ejemplo `Mutua SafeVita SDD`.
2. En el proyecto, **Settings → Linked repositories** (o el botón `+` de la vista): vincula el
   repositorio `proyecto-mutua-safevita-sdd`.
3. El campo `Status` ya existe en la plantilla Board. Se pueden dejar los nombres por defecto
   (`Todo`, `In Progress`, `Done`) o cambiarlos a `Backlog`, `Listo`, `En curso`, `En revisión`,
   `Hecho`. No hacen falta campos personalizados de Fase ni Prioridad: se usan el hito y las
   etiquetas de la tabla anterior.
4. En cada vista, el menú de columnas (botón `+` a la derecha de las cabeceras en la vista de
   tabla) permite marcar qué columnas se ven. Marca `Labels` y `Milestone`; desmarca lo que no
   uses (por ejemplo `Linked pull requests`) para que quepa todo.
5. Crea vistas (botón `+` en las pestañas):
   - **Board**: agrupada por `Status`. Es el tablero para arrastrar tareas.
   - **Tabla**: listado con columnas visibles de etiquetas e hito, y filtros guardados si
     quieres (por ejemplo `label:prioridad-alta` o `milestone:"Fase 2 — Reserva"`).
   - *(Opcional)* **Roadmap** si le pones fechas objetivo a las issues.
6. Añade las tareas: `+` → *Create new issue* (se abre la plantilla del repo) o *Add item*
   para pegar una issue existente. Ordena el `Backlog` arrastrando; cuando decidas empezar una,
   muévela a `Listo`/`En curso`.
7. *(Opcional)* En **Workflows** activa reglas integradas como "cuando la issue se cierre,
   pasar a `Hecho`" o "cuando se añada una issue al proyecto, ponerla en `Backlog`".

Con eso tienes una pestaña de proyecto donde se ve el conjunto, no hace falta repetir el
backlog en un documento.

### Backlog inicial sugerido (propuesta; el orden lo decides tú)

| Tarea | Posibles subtareas | Fase |
|---|---|---|
| Flujo de trabajo, ai-log y AGENTS | README con esquema, plantillas, Project, ramas `main`/`dev` | Transversal |
| Spec 02 — reserva de cita | Requisitos, contrato de `/api/reserva`, emails, criterios de aceptación | Fase 2 |
| Docker Compose base | Servicios `nginx`, `n8n`, `mailpit`, `.env.example`, volúmenes, redes, healthchecks | Fase 2 |
| Nginx: web y seguridad | Servir `web/`, cabeceras/CSP, limitar `/api/`, `client_max_body_size`, cabecera secreta, bloquear rutas internas y archivos expuestos | Fase 2 |
| Workflow n8n de reserva | Validación en servidor, honeypot, código de referencia, acuse, aviso interno, registro, exportar JSON a `n8n-workflows/` | Fase 2 |
| Pruebas de F2 e informe | Pruebas negativas con `curl`, prueba de éxito con Mailpit, informe de seguridad de fase 2 | Fase 2 |
| Spec 03 — empleo con CV | Requisitos, contrato multipart, validación de archivo, criterios | Fase 3 |
| Workflow n8n de empleo y CV | Validación de campos y archivo (extensión, MIME, firma, 5 MB), acuse y reenvío a RRHH, registro | Fase 3 |
| Pruebas de F3 e informe | `.exe`, PDF falso, 6 MB, nombres raros, prueba de éxito | Fase 3 |
| Revisión final de seguridad en local | `gitleaks`, Dependabot/escaneo de imágenes, decisión sobre el residuo SQLite, checklist de los 27 puntos, informe final (sin despliegue en producción previsto) | Transversal (cierre) |

## 4. Flujo de una tarea paso a paso (Git Bash)

```bash
# 1) Partir de dev actualizado y crear la rama de la issue (ejemplo: issue #4)
git switch dev
git pull --ff-only
git switch -c feat/4-docker-compose

# 2) Trabajar (con el agente o a mano). Comprobar cambios:
git status
git diff

# 3) Pasar el validador automatico antes de commitear
python scripts/validar.py

# 4) Commit(s) pequeños y claros
git add archivo1 archivo2
git commit -m "feat: añadir docker-compose base con Nginx, n8n y Mailpit (#4)"

# 5) Subir la rama
git push -u origin feat/4-docker-compose
```

5. En GitHub, abrir la PR: base **`dev`** ← compare **`feat/4-docker-compose`**. La plantilla
   `.github/pull_request_template.md` se rellena sola. Escribir el número de la issue en
   `Closes #N` para enlazarla, pero ten en cuenta que al ir dirigida a `dev` (que no es la
   rama por defecto) **no se cerrará sola** al hacer merge: habrá que cerrarla a mano.
6. **Rellenar la plantilla con evidencia real**:
   - En **Evidencia rápida**, pegar la salida de `python scripts/validar.py` (y el resumen de
     las pruebas manuales si aplica).
   - Marcar solo las casillas de **Juego de pruebas** que se hayan ejecutado de verdad; lo que
     no aplique se indica como "No aplica: ..." en Notas. No se marca nada "por si acaso".
   - El validador es automático pero limitado: no sustituye a probar en el navegador, Lighthouse
     ni `curl`/Docker cuando la tarea toca esas áreas.
7. **Revisar la PR** antes de mezclarla:
   - Leer "Files changed" completo, aunque el diff sea grande.
   - Comprobar que la "Evidencia rápida" y las casillas marcadas corresponden a lo que hace la PR.
   - Comprobar la pestaña "Checks" si hay CI (más adelante).
   - Opcional: pedir a un agente una revisión centrada en la spec y en seguridad y responder a
     sus comentarios. La decisión final y el botón de merge son del autor.
   - Para un proyecto personal no se activa "required approvals" (bloquearía tus propias PR);
     la revisión es una disciplina: checklist de la PR + leer el diff.
8. **Merge**: *Squash and merge* (un commit limpio por tarea en `dev`) y **Delete branch**.
   La issue **no** se cierra sola en PRs hacia `dev` aunque hayas puesto `Closes #N` (solo
   ocurre si la PR va a la rama por defecto): ciérrala a mano como *Completed* y mueve la
   tarjeta a `Hecho` (o comprueba que el workflow del Project lo hace). Después, actualiza su
   entrada del `ai-log` (estado mergeada, commit de squash y pendientes ya hechos fuera) en la
   siguiente PR que toque `docs/ai-log.md`; no se toca `dev` directamente ni se abre una PR
   solo para actualizar el ai-log. Las PRs de documentación no generan otra PR posterior solo
   para anotar su propio merge.
9. Limpiar en local:

```bash
git switch dev
git pull
git fetch --prune
git diff --stat dev feat/4-docker-compose   # debe salir vacío
git branch -D feat/4-docker-compose         # -D: con squash la rama no es ancestro de dev
```

10. Al terminar el proyecto (o un hito acordado): PR desde **`dev`** hacia **`main`**, revisar
    que el README y los informes están al día y hacer merge. Solo entonces se actualiza `main`.

## 5. Configuración del repositorio en GitHub (una vez)

- Crear el repositorio **vacío** (sin README, sin `.gitignore`, sin licencia) para que no
  choque con el contenido local.
- Settings → General: *Features* con **Issues** y **Projects** activados; en *Pull Requests*,
  activar **Automatically delete head branches**.
- Settings → Branches / Rulesets (si tu plan lo permite):
  - Proteger `main`: impedir push directo (solo PR) y force push.
  - Proteger `dev`: impedir push directo si es posible; permitir merge.
  - No exigir aprobaciones: con un solo colaborador no podría darse la aprobación a sí mismo.
- Crear las etiquetas de la sección 3 y el Project.
- Si más adelante se añade GitHub Actions, los *secrets* van en Settings → Secrets and
  variables, nunca en el repo.

## 6. Puesta en marcha con Git Bash

Git Bash usa rutas estilo Unix: `F:` es `/f/` y `C:` es `/c/`. Las rutas con espacios van
entre comillas dobles.

### Caso A — Ya tienes el proyecto en `F:` (tu situación actual)

El repositorio local ya está inicializado con este estado:

- `main`: commit inicial `chore: importar estado inicial del proyecto (fases 0 y 1)`.
- `dev`: en el mismo commit (punto de partida de la integración).
- `docs/flujo-trabajo-y-agentes`: rama de la tarea de documentación que estás revisando.

> La unidad `F:` no registra propietario de archivos y git muestra `dubious ownership`. Ya se
> añadió la excepción en esta máquina; en otro equipo hay que ejecutar una vez:
>
> ```bash
> git config --global --add safe.directory 'F:/Curso AI/Programacion propia para practicar/proyecto-mutua-safevita-sdd'
> ```

En GitHub, crea el repositorio vacío `proyecto-mutua-safevita-sdd` y conecta el remoto:

```bash
cd "/f/Curso AI/Programacion propia para practicar/proyecto-mutua-safevita-sdd"
git remote add origin https://github.com/TU-USUARIO/proyecto-mutua-safevita-sdd.git
git push -u origin main
git push -u origin dev
git push -u origin docs/flujo-trabajo-y-agentes
```

Después, en GitHub: abre la PR de `docs/flujo-trabajo-y-agentes` hacia `dev` (es la tarea
T-003 del ai-log), revísala y haz *Squash and merge*. Luego, en local:

```bash
git switch dev
git pull
git fetch --prune
git branch -d docs/flujo-trabajo-y-agentes
```

La primera vez que hagas `push`, Git para Windows te pedirá identificarte: lo más cómodo es
usar Git Credential Manager (abre el navegador) o un token personal (PAT) como contraseña.
Si prefieres SSH: `ssh-keygen -t ed25519 -C "tu-correo"`, añade la clave pública en GitHub
(Settings → SSH and GPG keys), comprueba con `ssh -T git@github.com` y usa el remoto
`git@github.com:TU-USUARIO/proyecto-mutua-safevita-sdd.git`.

### Caso B — Clonar en otro equipo o carpeta (por ejemplo, `C:`)

Si prefieres trabajar a partir de una copia clonada del repositorio remoto:

```bash
cd /c/Users/TU-USUARIO/Documents   # o la carpeta que prefieras
git clone -b dev https://github.com/TU-USUARIO/proyecto-mutua-safevita-sdd.git
cd proyecto-mutua-safevita-sdd
git branch -a                      # verás dev (actual) y remotes/origin/main
git config user.name "PDguezPgr"
git config user.email "tu-correo-de-github@ejemplo.com"

# Para empezar una tarea nueva:
git switch dev
git pull --ff-only
git switch -c docs/1-mi-tarea
```

- `-b dev` hace que el clon empiece en `dev` (la rama de trabajo). Si omites `-b dev`, el clon
  empieza en `main` y basta con `git switch dev`.
- Si trabajas en Windows con el repo en otra unidad externa, repite el `safe.directory` de arriba.
- **Importante:** elige un solo sitio para trabajar (o el `F:` actual o el clon nuevo). Si
  trabajas en el clon y quieres conservar el historial, el `F:` puede quedarse como copia de
  seguridad; no hagas cambios en los dos a la vez sin subirlos.

### ¿Hace falta un "entorno env"?

Hay dos cosas distintas que a veces se llaman "env":

1. **Archivo `.env` (variables de entorno y secretos).** Ahora mismo no hace falta: la web es
   estática y no tiene backend. En la **fase 2** sí: Docker Compose leerá el `.env` de la raíz
   para las contraseñas/secretos de n8n, SMTP, cabecera `X-Api-Key`, etc. Se creará un
   `.env.example` versionado y un `.env` local que **nunca** se sube (ya está en `.gitignore`).
   Git Bash no cambia nada: el `.env` no es un script de Bash, es un archivo de configuración
   que lee Docker Compose. Si alguna vez se ejecuta `source .env` en Bash, cuidado con espacios
   y caracteres especiales; mejor no hacerlo salvo que se sepa lo que se hace.
2. **Entorno virtual de Python (`venv`).** No hace falta ahora: la web no tiene backend Python
   (solo se usa `python -m http.server` de la biblioteca estándar). Solo se creará si en
   alguna tarea se instalan paquetes de Python; en ese caso `.venv/` ya está ignorado por git:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # en Git Bash
   ```

Git Bash es solo la terminal; no necesita ningún "env" propio para funcionar.

## 7. Resumen para no perderse

- ¿Nueva idea? → Issue para `Backlog` en el Project (con subtareas si hace falta).
- ¿Vas a empezar una tarea? → Muévela a `En curso`, `git switch dev`, `git pull`, rama nueva.
- ¿Terminas? → Pruebas hechas, spec marcada, ai-log actualizado, push y PR a `dev`.
- ¿Revisada? → Squash and merge, borrar rama, issue cerrada, tarjeta a `Hecho`.
- ¿Fin del proyecto? → PR `dev` → `main`, checklist de seguridad e informe final.
