# Capturas y recursos de la demo de la fase 3

Esta carpeta guarda las **capturas ligeras** de la demo de la fase 3 (solicitud de empleo con
CV). El guion, los datos ficticios, la preparación, la guía paso a paso de capturas y la guía
del vídeo están en [`docs/demo.md`](../demo.md).

- **Issue**: #34 (rama `docs/34-demo`)
- **Estado**: carpeta preparada, **0 capturas añadidas** y **vídeo pendiente de grabar**. Las
  capturas y el vídeo los hace el autor en su máquina con la demo real; el agente no graba ni
  simula imágenes.
- **Vídeo**: _(pendiente de grabar por el autor; pegar aquí el enlace externo cuando exista)_

## Reglas

- Solo **datos ficticios**. No debe aparecer `.env`, ninguna clave o token, credenciales de
  n8n, notificaciones del sistema, correos personales, tu usuario de Windows en rutas ni
  pestañas o ventanas ajenas a la demo.
- **Formato y peso**: PNG recortado a la zona útil; ancho recomendado 1200–1600 px (nunca más
  de 1920 px). Cada captura **≤ 250 KB** y el total de la carpeta **≤ 3 MB**. Si un PNG se pasa,
  recorta más, reduce al 80–90 % o guarda como WebP (calidad 80) o JPEG (calidad 85) con el
  mismo nombre base y anótalo en la tabla.
- **Nombres**: los de la tabla siguiente (o `09a-...` / `09b-...` si separas cabeceras y
  respuesta). Si cambias la extensión, conserva el nombre base.
- **Vídeo**: no se versiona en el repositorio. Se sube fuera (por ejemplo YouTube como *no
  listado* o Drive/OneDrive con enlace) y se pega el enlace en este README y en
  [`docs/demo.md`](../demo.md).
- **Antes de commitear**: revisa una a una las imágenes y pasa `python -X utf8
  scripts/validar.py`, `git status --short` y `git diff --check`. `demo-local/` está ignorado
  por git y no debe aparecer.

## Capturas previstas

Todas son opcionales pero recomendadas; con 8–10 bien hechas basta. El detalle de qué mostrar,
cómo encuadrar y qué evitar está en la sección 5.4 de [`docs/demo.md`](../demo.md).

| # | Archivo previsto | Qué debe verse | Estado |
|---|---|---|---|
| 1 | `01-portada.png` | Portada de Mutua SafeVita (cabecera y aviso de mutua ficticia). | Pendiente |
| 2 | `02-servicios.png` | `docker compose ps` con `nginx`, `n8n` y `mailpit` en `running` y `healthy`. | Pendiente |
| 3 | `03-formulario-relleno.png` | Formulario de empleo con los datos ficticios de Ana, `cv-ana-ficticio.pdf` y la privacidad marcada. | Pendiente |
| 4 | `04-exito.png` | Alerta «Candidatura recibida» y formulario limpio. El código `EMP-XXXXXX` no sale en la alerta. | Pendiente |
| 5 | `05-mailpit-aviso.png` | Aviso a RRHH en Mailpit con el asunto del código y el adjunto `CV-<32 hex>.pdf`. | Pendiente |
| 6 | `06-mailpit-acuse.png` | Acuse al candidato en Mailpit, sin adjunto. | Pendiente |
| 7 | `07-csv.png` | Fila enmascarada de `empleo.csv` (código, fecha, puestos, franjas, hora, email y teléfono enmascarados, mensaje y URL omitidos, `pdf`, `872`). | Pendiente |
| 8 | `08-logs-n8n.png` | Líneas `[empleo] INFO` del envío, sin datos personales. | Pendiente |
| 9 | `09-red-cabeceras.png` | DevTools → Network → `empleo`: 1 CSP, 0 CORS, sin `X-Api-Key` y respuesta con `EMP-XXXXXX`. | Pendiente |
| 10 | `10-consola-error.png` | Consola con el snippet del error forzado y el campo del CV mostrando `cv-malicioso.exe` (opcional). | Pendiente |
| 11 | `11-error-415.png` | Alerta de error del contrato y formulario de Elena conservando los datos y `cv-malicioso.exe`. | Pendiente |
| 12 | `12-logs-415.png` | `[empleo] WARN solicitud rechazada ... http:415 ... archivo_extension` y access log de Nginx `415`. | Pendiente |
| 13 | `13-validar.png` | Salida de `scripts/validar.py` con `Resultado: 8 OK, 0 avisos, 0 fallos`. | Pendiente |
| 14 | `14-cierre.png` | Opcional: portada de cierre o `README.md` con la sección «Estado». | Pendiente |

Al añadir una captura, cambia su estado a `Añadida` (y anota cualquier cambio de nombre,
extensión o peso relevante). Si una captura se descarta, márcala como `Descartada` y explica
brevemente por qué.

## Vídeo

- **Enlace externo**: _(pendiente de grabar por el autor; pegar aquí el enlace cuando exista)_
- **Duración objetivo**: 2–4 minutos (el guion principal dura unos 3:15; hay una versión corta
  de 2:00).
- **Formato**: MP4 (H.264) o WebM, 1920×1080 o 1280×720, 30 fps.
- **Importante**: antes de publicar el enlace, reproduce el vídeo entero y comprueba que no
  aparecen secretos, datos personales, notificaciones ni ventanas ajenas.

## Comprobación rápida de pesos (PowerShell, desde la raíz del repo)

```powershell
Get-ChildItem docs\demo -File | Where-Object { $_.Name -ne "README.md" } |
  Select-Object Name, Length | Format-Table -AutoSize
```

Cada archivo debe pesar **≤ 250 KB** (256 000 bytes) y la suma de todos **≤ 3 MB**.
