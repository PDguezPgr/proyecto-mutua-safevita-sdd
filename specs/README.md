# Especificaciones (SDD)

Aquí vive la "fuente de la verdad" del proyecto. La idea de SDD (Specification-Driven Development) es sencilla: **antes de programar, escribimos qué debe hacer la web, cómo se comunica con n8n y cómo sabremos que funciona**. Si algo no está en la spec, no se hace (o se añade primero a la spec).

## Reglas

1. Cada spec tiene un número y un tema: `00-seguridad.md`, `01-ui-ux.md`, `02-reserva-cita.md`, etc.
2. Se escribe en español claro, sin dar por hecho conocimientos que todavía no tenemos.
3. Toda spec incluye: objetivo, requisitos, contrato de datos (si hay webhook), criterios de aceptación y fuera de alcance.
4. Los criterios de aceptación se marcan `[x]` solo cuando se han probado a mano.
5. Si cambia una decisión, se actualiza la spec en el mismo commit que el código.
6. La spec `00-seguridad.md` contiene reglas permanentes que afectan a todas las demás: nada de secretos en el repo, `textContent` en vez de `innerHTML`, validación en servidor y un informe de seguridad por fase.

## Plantilla

Usar [`000-plantilla-spec.md`](000-plantilla-spec.md).

## Especificaciones

| Spec | Tema | Estado |
|---|---|---|
| [`00-seguridad.md`](00-seguridad.md) | Clasificación de los 27 requisitos de seguridad, reglas permanentes y verificación por fases | Aprobada (transversal); fases 1–3 probadas en local y revisión final en local hecha (issue #10: `gitleaks`, Dependabot, Trivy y decisión sobre el residuo SQLite); PRs de versión de Dependabot desactivadas al cerrar el proyecto (issue #41). Sin despliegue en producción previsto |
| [`01-ui-ux.md`](01-ui-ux.md) | Frontend nuevo: 3 páginas, CSS propio, accesibilidad, validación en JS y contrato con `/api/` | Implementada (fase 1); los criterios que dependían de F2/F3 se comprobaron en local en las fases 2 y 3 |
| [`02-reserva-cita.md`](02-reserva-cita.md) | Docker Compose (Nginx + n8n + Mailpit) y formulario de reserva → webhook n8n → acuse + aviso interno + registro | Implementada y probada en local (fase 2: issues #3–#6, PR #20 mergeada, squash `1cf8754`); sin despliegue en producción previsto |
| [`03-solicitud-empleo.md`](03-solicitud-empleo.md) | Formulario de empleo con CV → webhook n8n → acuse + reenvío a RRHH + registro | Aprobada (PR #31). Issue #8 (Nginx/Compose, workflow y criterios 6.1–6.3) hecha y probada en local (PR #32 mergeada); issue #9 (repetición de pruebas de servidor, E2E real de éxito y error forzado, informe de seguridad, criterios 6.4 marcados) hecha y probada en local (PR #33 mergeada, squash `a848eac`). Revisión final de seguridad en local hecha (issue #10); producción real no prevista |
| `04-...` | Ideas para más adelante: preparación de pruebas diagnósticas, consulta/cancelación por código, encuesta de satisfacción | Idea |

## Informes y seguimiento

- [`docs/informe-seguridad-fase-1.md`](../docs/informe-seguridad-fase-1.md): qué se comprobó en el frontend, fallos encontrados y corregidos, riesgos abiertos y compromisos de las siguientes fases.
- [`docs/informe-seguridad-fase-2.md`](../docs/informe-seguridad-fase-2.md): pruebas, fallos corregidos y riesgos de la fase 2 (Docker Compose y reserva de cita).
- [`docs/informe-seguridad-fase-3.md`](../docs/informe-seguridad-fase-3.md): pruebas de la fase 3 (solicitud de empleo con CV), E2E real de éxito y error forzado, hallazgo abierto del residuo SQLite, riesgos y cómo reproducir.
- [`docs/informe-revision-final.md`](../docs/informe-revision-final.md): revisión final de seguridad en local (issue #10): `gitleaks` sobre el historial, Dependabot (PRs de versión desactivadas en la issue #41 tras cerrar sin mergear la PR #40), escaneo local de imágenes con Trivy, decisión sobre el residuo SQLite, repaso de los 27 requisitos y lo que queda no previsto (sin despliegue en producción).
- [`docs/demo.md`](../docs/demo.md) y [`docs/demo/`](../docs/demo/README.md): demo de la fase 3 (opción A): guion, datos ficticios, guía de capturas, 15 capturas reales y vídeo adjunto (3:05, voz sintética es-ES y rótulos). El vídeo va dentro del repositorio (≤4 MB), sin alojamiento externo, por decisión del autor; las capturas son ligeras (≤250 KB cada una; ≤3 MB en total).
- [`docs/ai-log.md`](../docs/ai-log.md): registro cronológico de las tareas realizadas.
- [`docs/flujo-de-trabajo.md`](../docs/flujo-de-trabajo.md) y [`AGENTS.md`](../AGENTS.md): ramas, issues, PR, GitHub Projects y reglas para agentes.
