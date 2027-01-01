# Capturas y vídeo de la demo de la fase 3

Esta carpeta guarda las **15 capturas reales** y el **vídeo adjunto** de la demo de la fase 3
(solicitud de empleo con CV). El guion, los datos ficticios, la preparación, la guía de
capturas y el guion del vídeo están en [`docs/demo.md`](../demo.md).

- **Issues**: #34 (guion y guía; PR #35 mergeada) y #36 (capturas y vídeo; rama
  `docs/36-capturas-video-demo`, PR #37)
- **Estado**: **15 capturas añadidas** y **vídeo adjunto**. Las capturas reales las grabó el
  autor en su máquina con la demo local; el vídeo es un montaje del agente con esas capturas,
  voz sintética es-ES y rótulos, revisado y aceptado por el autor. No hay demo simulada.
- **Vídeo adjunto**: [`demo-fase-3-safevita.mp4`](demo-fase-3-safevita.mp4) (2.893.624 bytes;
  2,76 MiB / 2,89 MB; 3:05; 1920×1080; H.264 High + AAC mono a 44,1 kHz; 15 fps; voz sintética
  Microsoft Helena es-ES). Está dentro del repositorio, sin alojamiento externo.

## Reglas

- Solo **datos ficticios**. No debe aparecer `.env`, ninguna clave o token, credenciales de
  n8n, notificaciones del sistema, correos personales, tu usuario de Windows en rutas ni
  pestañas o ventanas ajenas a la demo.
- **Capturas: formato y peso**: PNG recortado a la zona útil; ancho recomendado 1200–1600 px
  (nunca más de 1920 px). Cada captura **≤ 250 KB** (250.000 bytes) y el conjunto de capturas
  PNG **≤ 3 MB** (3.000.000 bytes). El vídeo se mide aparte. Si un PNG se pasa, recorta más,
  reduce al 80–90 %, cuantiza a 256 colores o guarda como WebP (calidad 80) / JPEG (calidad
  85) con el mismo nombre base y anótalo en la tabla.
- **Nombres**: los de la tabla de capturas incluidas (`01`–`15`). Si añades, sustituyes o
  cambias la extensión de una captura, actualiza esta tabla y las referencias de
  [`docs/demo.md`](../demo.md).
- **Vídeo**: se adjunta en esta carpeta como `demo-fase-3-safevita.mp4`, con un máximo de
  **4 MB** (4.000.000 bytes). **No se aloja en servidores externos**; esta es la decisión
  aprobada por el autor en la issue #36 y sustituye la regla inicial de la issue #34. No
  añadas otros vídeos ni GIF pesados.
- **Antes de commitear**: revisa una a una las imágenes y el vídeo, pasa `python -X utf8
  scripts/validar.py`, `git status --short` y `git diff --check`. `demo-local/` está ignorado
  por git y no debe aparecer.

## Capturas incluidas

Las 15 se seleccionaron de las 27 capturas PNG originales de la carpeta `Capturas/` del autor
(el vídeo también estaba allí antes de copiarlo a esta carpeta). La numeración es secuencial
`01`–`15` y coincide con la tabla 5.4 de [`docs/demo.md`](../demo.md).

| # | Archivo | Qué muestra | Origen en `Capturas/` | Peso | Estado |
|---|---|---|---|---|---|
| 1 | `01-portada.png` | Portada de la web: cabecera, aviso de mutua ficticia y centros. | `2-Portada-1.png` | 187.557 B | Añadida; PNG optimizado a 256 colores (original 696.060 B) |
| 2 | `02-servicios.png` | `docker compose ps`: `nginx`, `n8n` y `mailpit` en `running` y `healthy`. | `1-Preparacion-1.png` | 13.818 B | Añadida; copia exacta |
| 3 | `03-validar.png` | Salida de `scripts/validar.py` en la rama `docs/34-demo`: 8 OK, 0 avisos, 0 fallos. | `1-Preparacion-2.png` | 18.036 B | Añadida; copia exacta |
| 4 | `04-limpiar.png` | Salida de `scripts/demo_empleo.py limpiar`: Mailpit vaciado, `empleo.csv` eliminado y aviso de que no se toca `reservas.csv` ni la base de datos. | `1-Preparacion-3.png` | 13.891 B | Añadida; copia exacta |
| 5 | `05-trabaja-con-nosotros.png` | Página «Trabaja con nosotros»: cabecera, presentación y tres pasos. | `3-Trabaja con nosotros-1.png` | 67.383 B | Añadida; PNG optimizado a 256 colores (original 260.016 B) |
| 6 | `06-formulario-relleno.png` | Formulario con los datos ficticios de Ana y los puestos Enfermero/a y Técnico/a en Informática y Sistemas marcados. | `4-Trabaja con nosotros-exito-1.png` | 95.401 B | Añadida; copia exacta |
| 7 | `07-cv-adjunto.png` | Bloque del CV con `cv-ana-ficticio.pdf`, enlace profesional, hora 09:30, franja Mañanas, mensaje, privacidad marcada y botón «Enviar candidatura». | `4-Trabaja con nosotros-exito-2.png` | 64.903 B | Añadida; copia exacta |
| 8 | `08-exito.png` | Alerta «Candidatura recibida» con el texto de acuse; el código no aparece en la alerta. | `4-Trabaja con nosotros-exito-3.png` | 48.891 B | Añadida; copia exacta |
| 9 | `09-mailpit-bandeja.png` | Bandeja de Mailpit con los dos correos de la demo y el código `EMP-ATYQX7`. | `5-Trabaja con nosotros-exito mailpit-1.png` | 24.908 B | Añadida; copia exacta |
| 10 | `10-mailpit-aviso.png` | Aviso a RRHH abierto: datos ficticios, código, mensaje y CV adjunto renombrado `CV-<32 hex>.pdf`. | `5-Trabaja con nosotros-exito mailpit-3.png` | 78.738 B | Añadida; copia exacta |
| 11 | `11-mailpit-acuse.png` | Acuse a Ana abierto: cuerpo del acuse, código y sin adjunto. | `5-Trabaja con nosotros-exito mailpit-2.png` | 62.935 B | Añadida; copia exacta |
| 12 | `12-workflow-empleo.png` | Workflow «Mutua SafeVita - Solicitud de empleo» publicado en n8n, con sus 15 nodos. | `8-n8n-Workflows-2.png` | 106.062 B | Añadida; copia exacta |
| 13 | `13-error-formulario.png` | Formulario de Elena con datos ficticios y los dos puestos marcados, antes de adjuntar el CV. | `6-Trabaja con nosotros-error-1.png` | 92.337 B | Añadida; copia exacta |
| 14 | `14-error-cv-falso.png` | Formulario de Elena con `cv-falso.pdf`, enlace, hora 10:15, franja Tardes, mensaje, privacidad y botón. | `6-Trabaja con nosotros-error-2.png` | 65.954 B | Añadida; copia exacta |
| 15 | `15-error-415.png` | Alerta «No se ha podido enviar la candidatura» con el mensaje del contrato y el correo de contacto. | `6-Trabaja con nosotros-error-3.png` | 245.249 B | Añadida; copia exacta |

**Totales**: 15 capturas, **1.186.063 bytes** (1,13 MiB / 1,19 MB); la mayor es
`15-error-415.png` con 245.249 bytes. Se cumple el límite de ≤250 KB por captura y ≤3 MB en
total.

## Capturas originales no incluidas

Las otras 12 capturas PNG de `Capturas/` no se versionan:

| Origen no incluido | Motivo |
|---|---|
| `1-Preparacion-4.png` | Su salida menciona `cv-malicioso.exe`; la demo final usa `cv-falso.pdf` y no se quiere mezclar. |
| `2-Portada-2.png` a `2-Portada-5.png` | Otras zonas de la portada; no aportan al recorrido y el vídeo ya usa `01-portada.png`. `2-Portada-3.png` además pesa 422.200 B (>250 KB). |
| `3-Trabaja con nosotros-2.png` a `3-Trabaja con nosotros-4.png` | Otras zonas de la página de empleo; no se usaron para mantener el vídeo ligero. |
| `7-Trabaja con nosotros-error en terminal-1.png` | Es `docker compose logs` con un error de certificado autofirmado de n8n; no muestra el `415`. |
| `7-Trabaja con nosotros-error en terminal-2.png` | Es `GET /index.html` con 200; no muestra el `415`. |
| `8-n8n-Workflows-1.png` | Lista de ejecuciones/workflows; no aporta al recorrido de empleo. |
| `8-n8n-Workflows-3.png` | Workflow de reserva (fase 2), fuera del alcance de la demo de empleo. |

## Vídeo

- **Archivo**: [`demo-fase-3-safevita.mp4`](demo-fase-3-safevita.mp4)
- **Peso**: 2.893.624 bytes (2,76 MiB / 2,89 MB), por debajo de 4 MB.
- **SHA-256**: `36DFDE3EB257C029C1D95805FFF89295E8E5DAE7341E256266BD04D6FE128711`.
- **Formato**: 3:05.00; 1920×1080; 15 fps; H.264 High (`yuv420p`); audio AAC mono a 44,1 kHz.
- **Montaje**: 17 diapositivas con las 15 capturas reales y dos paneles con salida real del
  entorno local (la fila enmascarada de `empleo.csv` y los logs del `415`). La voz es sintética
  en español (Microsoft Helena, es-ES) y hay rótulos de apoyo; no hay narración humana. Es un
  montaje de diapositivas, no una grabación de pantalla con ratón, y no simula el frontend.
- **Revisión**: el autor vio el vídeo completo y lo aceptó (la voz es mejorable, pero válida).
  El agente revisó las 17 diapositivas y fotogramas extraídos del MP4 final.
- **Sustitución**: si se rehace, mantén el mismo nombre y el límite de 4 MB, actualiza pesos,
  descripciones y el SHA-256, y vuelve a pasar el validador. No se sube a servidores externos.

## Comprobación rápida de pesos (PowerShell, desde la raíz del repo)

```powershell
$c = Get-ChildItem docs\demo -File -Filter *.png
$c | Select-Object Name, Length | Format-Table -AutoSize
"Capturas: {0}; maxima: {1} bytes; total: {2} bytes" -f $c.Count, ($c | Measure-Object Length -Maximum).Maximum, ($c | Measure-Object Length -Sum).Sum
Get-Item docs\demo\demo-fase-3-safevita.mp4 | Select-Object Name, Length
```

Resultado esperado con el contenido actual: **15 capturas**, máximo **245.249 bytes**, total
**1.186.063 bytes** (≤3.000.000) y vídeo de **2.893.624 bytes** (≤4.000.000).
