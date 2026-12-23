# Mutua SafeVita — web + automatizaciones (SDD)

> Proyecto personal de aprendizaje. **Mutua SafeVita es una mutua médica ficticia**: no existe, no presta servicios reales y no debe usarse con datos personales reales.

Este repositorio muestra cómo una web estática hecha años atrás (HTML + CSS + Bootstrap) se va actualizando poco a poco con desarrollo guiado por especificaciones (SDD), Docker y n8n. La idea es que el historial de commits y las specs cuenten la evolución del proceso.

## Estado

**Fase 1 completada (frontend).** La web nueva está en `web/`: tres páginas con HTML semántico, CSS propio sin Bootstrap, JavaScript propio sin librerías, imágenes optimizadas y formularios validados en el navegador. Todavía **no hay backend**: los formularios llaman a `POST /api/reserva` y `POST /api/empleo`, que responderán cuando se monte Docker Compose + Nginx + n8n en la fase 2. Hasta entonces, al enviar se muestra una alerta de error accesible.

- Qué se ha hecho y cómo se ha probado: [`specs/01-ui-ux.md`](specs/01-ui-ux.md) y [`docs/informe-seguridad-fase-1.md`](docs/informe-seguridad-fase-1.md).
- Seguridad (clasificación de los 27 requisitos): [`specs/00-seguridad.md`](specs/00-seguridad.md).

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

## Estructura

```
proyecto-mutua-safevita-sdd/
├── specs/                       # Documentación SDD (la fuente de la verdad)
│   ├── 00-seguridad.md          # Clasificación de los 27 requisitos y reglas
│   ├── 01-ui-ux.md              # Spec del frontend (fase 1), implementada
│   ├── 02-reserva-cita.md       # (fase 2, pendiente)
│   ├── 03-solicitud-empleo.md   # (fase 3, pendiente)
│   ├── 000-plantilla-spec.md
│   └── README.md
├── docs/
│   └── informe-seguridad-fase-1.md
├── web/                         # Web nueva (lo único que se publica)
│   ├── index.html
│   ├── reservaOnline.html
│   ├── solicitudTrabajo.html
│   ├── css/styles.css           # CSS propio con variables
│   ├── js/app.js                # Menú, diálogo, validación y envío
│   └── assets/                  # 24 imágenes optimizadas (0,55 MB)
├── nginx/                       # Configuración de Nginx (fase 2)
├── n8n-workflows/               # Flujos de n8n exportados en JSON (fase 2-3)
├── legacy/v1-bootstrap/         # Versión original, sin modificar
├── .gitignore
└── README.md
```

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
| 2 | Docker Compose (Nginx + n8n + Mailpit) y automatización de la reserva de cita | `specs/02-reserva-cita.md` | Pendiente |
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
