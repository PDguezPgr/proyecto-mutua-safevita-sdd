# AGENTS.md — cómo trabajar en este repositorio con agentes de IA

Este archivo explica cómo debe comportarse cualquier agente de IA (y sirve también al autor
como recordatorio) cuando trabaje en este repositorio. **Léelo entero antes de tocar nada.**

Si algo entra en conflicto, mandan en este orden: `specs/00-seguridad.md`, la spec de la tarea,
este archivo y `docs/flujo-de-trabajo.md`. Ante una duda real, se pregunta antes de inventar.

## 1. Contexto del proyecto

- Proyecto personal de aprendizaje con un único autor humano (`PDguezPgr`). No hay equipo.
- La web es de una mutua médica **ficticia** ("Mutua SafeVita"): no se usan datos personales
  reales y se mantiene siempre el aviso de ficción.
- Se trabaja con **SDD** (Specification-Driven Development): primero la spec, después el código.
- Idioma de la documentación, la web, los mensajes de commit y las respuestas: **español**.
- Tono: honesto, claro, sin aparentar más nivel del que hay. Se distingue lo hecho, lo probado
  y lo pendiente.
- Stack actual: HTML, CSS y JavaScript propios en `web/` (sin Bootstrap, sin librerías, sin CDN).
  Fases siguientes: Docker Compose + Nginx + n8n + Mailpit. Sin base de datos.
- Seguridad: `specs/00-seguridad.md` es de obligado cumplimiento (resumen en la sección 4).

## 2. Antes de empezar: lectura obligatoria

1. Este `AGENTS.md`.
2. `specs/00-seguridad.md` (reglas permanentes).
3. `specs/README.md` y la spec de la tarea que se va a tocar. Si no existe o está incompleta,
   se propone/actualiza **antes** de escribir código.
4. `README.md` (estado y hoja de ruta).
5. `docs/ai-log.md` (últimas entradas, para saber dónde se quedó la última tarea).
6. `docs/flujo-de-trabajo.md` si hay que tocar ramas, issues, PR o GitHub Projects.

Después, comprobar el estado del repositorio:

```bash
git status --short --branch
git branch --show-current
```

- **Nunca trabajar directamente en `main`.** En `main` solo se integra `dev` al cerrar el
  proyecto (o un hito decidido por el autor).
- `dev` es la rama de integración. Tampoco se trabaja directamente en ella en tareas normales.
- La tarea debe estar en su rama `tipo/numero-slug` creada desde `dev` actualizado. Si no
  existe, se crea (con permiso del autor si implica crear issue antes):

```bash
git switch dev
git pull --ff-only
git switch -c feat/4-docker-compose
```

## 3. Flujo interno de una tarea

1. **Entender la issue.** Si no hay issue o el objetivo es ambiguo, no se improvisa alcance:
   se propone una issue o se pregunta. Una issue = una tarea = una rama = una PR.
2. **Spec primero.** Comprobar la spec relacionada. Si el comportamiento cambia, se actualiza
   la spec en la misma rama. Los criterios de aceptación se añaden sin marcar.
3. **Plan breve.** Escribir en la respuesta o en la issue qué se va a tocar y cómo se va a
   probar, antes de hacer cambios grandes.
4. **Cambios pequeños y enfocados.** No mezclar temas: lo que no sea de la issue, a otra rama.
   No reformatear archivos ajenos sin motivo. No tocar `legacy/`.
5. **Verificar de verdad.** Ejecutar las pruebas descritas en la sección 7 y anotar resultados
   reales. Si algo no se puede probar, se dice y se deja como pendiente.
6. **Actualizar la documentación de la tarea:**
   - Spec: marcar `[x]` solo lo realmente probado; añadir nota en lo pendiente.
   - `docs/ai-log.md`: añadir una entrada nueva **arriba** con el formato establecido.
   - `README.md`: actualizar hoja de ruta, estado o estructura solo si cambia.
   - Informe de seguridad de la fase que corresponda, si aplica.
7. **Commit(s)** siguiendo la sección 5. Un commit no debe dejar el repo roto.
8. **Push de la rama y PR hacia `dev`** (nunca hacia `main`), rellenando la plantilla de PR,
   enlazando la issue (`Closes #N`) y explicando pruebas y riesgos.
9. **No hacer merge de la PR sin revisión humana explícita** del autor. Si el autor lo pide,
   se puede revisar el diff y dejar comentarios, pero la decisión final es suya.
10. **Después del merge** (lo suele hacer el autor o el agente si se le pide): borrar la rama,
    actualizar la issue y moverla a "Hecho" en GitHub Projects.

## 4. Reglas de seguridad (no negociables)

Están desarrolladas en `specs/00-seguridad.md`. Resumen operativo:

- **Cero secretos en el repositorio.** No commitear `.env`, claves, tokens, contraseñas ni
  credenciales. Solo existe `.env.example` con valores de ejemplo. Nunca claves en `web/`.
- **XSS**: en JavaScript, datos de usuario o servidor solo con `textContent` y `setAttribute`.
  Prohibido `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`,
  `new Function`. Sin scripts inline, sin manejadores `on*=`, sin `style` inline, sin `eval`.
- **Sin recursos de terceros en la web**: nada de CDN, fuentes externas, Bootstrap, jQuery,
  analítica ni cookies. Iconos y fuentes del sistema en local.
- **La validación del navegador es solo comodidad.** La validación real va en el servidor
  (n8n). Nunca confiar en lo que llega del cliente. Listas blancas para especialidades,
  médicos, puestos y franjas.
- **Solo `web/` se publica.** Nada de servir la raíz del proyecto; `specs/`, `docs/`,
  `legacy/`, `nginx/`, `n8n-workflows/` y `.env` son privados.
- **Archivos subidos = datos hostiles.** Extensión + MIME + firma mágica + tamaño (máx. 5 MB).
  Nunca guardar un CV dentro de `web/`.
- **Logs y respuestas sin datos sensibles.** Enmascarar email, teléfono y mensaje en logs;
  los errores al usuario no llevan trazas ni detalles internos.
- **No usar datos personales reales** en ejemplos, pruebas, capturas, issues ni commits.
- Si se descubre un secreto expuesto: se avisa al autor, se rota (spec 00, punto 25) y se
  documenta; no se limita a borrarlo del último commit.

## 5. Convenciones

### Commits

- Formato: `tipo: resumen breve en imperativo y español (#issue)`.
- Tipos: `feat`, `fix`, `docs`, `chore`, `test`, `refactor` (y `style` solo si es formato).
- Ejemplos: `docs: añadir ai-log y flujo de trabajo (#1)`,
  `feat: añadir docker-compose con Nginx, n8n y Mailpit (#4)`.
- Commits pequeños y coherentes; no mezclar infrastructura, frontend y documentación sin
  relación en el mismo commit.

### Ramas

- `tipo/numero-slug`, por ejemplo `feat/4-docker-compose`, `docs/1-flujo-trabajo`,
  `fix/7-validacion-fecha`.
- Siempre salen de `dev` actualizado y vuelven a `dev` mediante PR.
- Se borran tras el merge (en GitHub y en local con `git branch -d`).

### Código y archivos

- HTML semántico, `lang="es"`, un solo `h1`, etiquetas asociadas, `alt` con sentido.
- CSS propio con variables en `:root`; clases en kebab-case; sin estilos inline.
- JS vanilla en `web/js/app.js`, sin dependencias; comentarios en español.
- Texto UTF-8 y saltos de línea LF (lo fija `.gitattributes`).
- Imágenes optimizadas (WebP para fotos, PNG para iconos), con `width`/`height`.
- No renombrar ni mover archivos ajenos a la tarea.

### Documentación

- Specs en `specs/NN-tema.md`; los criterios de aceptación solo se marcan `[x]` cuando se han
  probado a mano. La plantilla está en `specs/000-plantilla-spec.md`.
- `docs/ai-log.md`: una entrada por tarea, la más reciente arriba (ver sección 6).
- `README.md`: escaparate, estado, esquema de carpetas y hoja de ruta.
- `docs/informe-seguridad-fase-N.md`: se actualiza al cerrar cada fase.

## 6. Formato de las entradas de `docs/ai-log.md`

Añadir arriba del todo, después de la cabecera:

```markdown
## T-XXX · Título breve de la tarea
- **Fecha**: AAAA-MM-DD
- **Fase**: 0 / 1 / 2 / 3 / producción / mantenimiento
- **Issue**: #N (o "por crear")
- **Rama**: `tipo/numero-slug`
- **PR**: #N (o "por abrir; base `dev`")
- **Estado**: en curso / completada / bloqueada

**Objetivo**: ...

**Hecho**:
- ...

**Archivos**: ...

**Comprobado**: pruebas reales ejecutadas y su resultado. Si algo no se probó, decirlo.

**Decisiones**: ...

**Pendiente**: ...
```

- `T-XXX` es un identificador propio del ai-log (no tiene por qué coincidir con la issue).
- La entrada se añade en la misma rama/PR de la tarea. Si el número de PR se conoce después
  de abrirla, se completa en un commit posterior de la misma rama.

## 7. Pruebas y verificación

- **Servir la web** (nunca la raíz del proyecto):

  ```bash
  cd web
  python -m http.server 8080 --bind 127.0.0.1
  ```

  Abrir `http://127.0.0.1:8080/`. En la fase 1 los formularios muestran la alerta de error
  porque no hay backend; es lo esperado.

- **Validador automático (obligatorio antes de commitear/pedir revisión)**:

  ```bash
  python scripts/validar.py
  ```

  Comprueba: patrones prohibidos en `web/` (`innerHTML`, `outerHTML`, `insertAdjacentHTML`,
  `document.write`, `eval(`, `new Function`, `document.cookie`, `localStorage`,
  `sessionStorage`, scripts inline, manejadores `on*`, `style=`), recursos externos,
  referencias locales de HTML/CSS, enlaces markdown, secretos evidentes, `.env` ignorado y
  no versionado, `legacy/` sin cambios frente a `dev` y sintaxis de `web/js/app.js` con
  `node --check` (si node está instalado). Su salida real se pega en "Evidencia rápida" de
  la PR. No sustituye a las pruebas manuales.
- **Pruebas funcionales en navegador**: probar los casos de la spec (vacío, inválido, válido,
  preselección, etc.) y anotar lo que se ve. No inventar resultados.
- **Lighthouse** en las tres páginas cuando se toque frontend.
- **Pruebas de servidor (F2/F3)**: `curl` para cabeceras, CORS, 404/405, rate limit, honeypot,
  validación y archivos; están descritas en `specs/00-seguridad.md` y en los informes.
- Si una prueba falla o no se puede hacer, se deja constancia en el ai-log y en la PR.

## 8. Qué NO hacer

- No hacer `commit` ni `push` directamente a `main`. No hacer `push --force` ni reescribir
  historial ya publicado.
- No hacer merge de la PR sin revisión del autor.
- No tocar nada de `legacy/v1-bootstrap/`: es la versión original archivada.
- No añadir Bootstrap, jQuery, CDN, cookies, analítica ni dependencias no justificadas en spec.
- No ampliar el alcance de la issue por iniciativa propia.
- No commitear `.env`, datos locales, capturas temporales, `node_modules/` ni `.venv/`.
- No marcar `[x]` sin prueba; no exagerar en informes; no afirmar que algo está protegido si
  la fase que lo implementa no está hecha.

## 9. Comunicación con el autor

- Responder en español, con claridad y sin jerga innecesaria.
- Explicar el porqué de las decisiones y separar "hecho y probado", "pendiente" y "opinión".
- Dar pasos pequeños cuando el trabajo sea largo.
- Al terminar una tarea indicar: qué se hizo, archivos tocados, pruebas ejecutadas, qué queda
  pendiente y siguiente paso propuesto.
- Hacer preguntas cuando la decisión sea del autor (alcance, prioridad, diseño, seguridad).

## 10. Criterio de "terminado" (DoD)

Una tarea está terminada cuando:

- [ ] Existe una issue (o una tarea acordada) y la rama sale de `dev`.
- [ ] La spec está actualizada y sus criterios `[x]` se han probado de verdad.
- [ ] Las pruebas ejecutadas y sus resultados están anotados.
- [ ] `docs/ai-log.md` tiene la entrada de la tarea.
- [ ] El README o los informes se actualizaron si el cambio los afecta.
- [ ] La PR va hacia `dev`, rellena, con la issue enlazada y revisada por el autor.
- [ ] No hay secretos ni archivos prohibidos en el diff.
- [ ] Tras el merge: rama borrada, issue cerrada y tablero de Projects actualizado.

## 11. Mapa rápido del repositorio

```
AGENTS.md              esta guía
README.md              presentación, estado, esquema de carpetas y hoja de ruta
specs/                 fuente de la verdad (00-seguridad, 01-ui-ux, siguientes)
docs/ai-log.md         registro cronológico de tareas
docs/flujo-de-trabajo.md  ramas, issues, PR, GitHub Projects y Git Bash
docs/informe-seguridad-fase-1.md
web/                   frontend nuevo; lo único que se publica
legacy/                versión original archivada, sin modificar
nginx/                 configuración de Nginx (fase 2)
n8n-workflows/         flujos de n8n exportados (fase 2-3)
.github/               plantillas de issue y de PR
```
