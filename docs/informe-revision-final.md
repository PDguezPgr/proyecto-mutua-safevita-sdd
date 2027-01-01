# Informe de revisión final de seguridad (en local, sin publicación)

- **Fecha**: 31 de diciembre de 2026 (revisión, documentación y `gitleaks`) y 1 de enero de
  2027 (escaneo de imágenes con Trivy).
- **Alcance**: revisión final de seguridad del proyecto **en local** (issue #10): secretos en
  el historial de git con `gitleaks`, dependencias e imágenes Docker con Dependabot y Trivy,
  decisión sobre el residuo SQLite de n8n, repaso de los 27 requisitos de
  [`specs/00-seguridad.md`](../specs/00-seguridad.md) y actualización de la documentación.
  **No** incluye despliegue en producción: proveedor, dominio, HTTPS/HSTS real, certificado,
  IP/VPN del editor de n8n, SMTP real ni secretos de producción quedan **fuera de alcance y
  no previstos**.
- **Specs relacionadas**: [`00-seguridad.md`](../specs/00-seguridad.md),
  [`01-ui-ux.md`](../specs/01-ui-ux.md), [`02-reserva-cita.md`](../specs/02-reserva-cita.md)
  y [`03-solicitud-empleo.md`](../specs/03-solicitud-empleo.md).
- **Issue**: #10 (rama `chore/10-revision-final-seguridad`).
- **Entorno de prueba**: Windows, Docker Desktop 29.8.2 con los servicios `nginx`, `n8n` y
  `mailpit` arrancados y sanos en `127.0.0.1` (`8080`, `5678`, `8025`), Python 3.12 con PyYAML
  6.0.3, `gitleaks 8.30.1` y `trivy 0.77.0` (binarios temporales fuera del repositorio, no
  versionados). Todo con datos ficticios y sin imprimir secretos.

> Resumen honesto: `gitleaks` no encontró secretos reales en el historial (4 falsos positivos
> de `.env.example`, justificados en `.gitleaksignore`); Dependabot quedó configurado para
> Docker/Compose y, tras probar y cerrar la PR #40, se desactivaron sus PRs de versión al
> acabar el proyecto (issue #41); Trivy encontró vulnerabilidades en paquetes del **sistema base** de las
> imágenes (paquetes del sistema base y, en n8n, dependencias Node.js empaquetadas en la
> imagen oficial; casi todas con actualización disponible), ninguna en `web/`, en la
> configuración de Nginx ni en los workflows; el residuo SQLite de n8n se **acepta y documenta** como
> limitación conocida de n8n 3.7.6 para este alcance; y los puntos que dependen de producción
> real figuran como **no previstos**, no como hechos. El proyecto se cierra en local; no se
> publica.

## 1. Decisión: sin publicación en producción

Mutua SafeVita es una mutua ficticia y el proyecto es de aprendizaje. No hay proveedor,
dominio ni despliegue en producción previsto: publicarlo no aporta valor y añadiría riesgos
innecesarios (formulario con CV y datos personales). Por decisión del autor, la issue #10 se
reescribió como **«Revisión final de seguridad en local (sin publicación)»** (etiqueta
`prioridad-baja` mantenida) y sustituye el alcance anterior de «Publicación y producción»:

- **Dentro del alcance**: `gitleaks` sobre el historial, Dependabot, escaneo local de imágenes,
  decisión sobre el residuo SQLite, repaso de los 27 requisitos, informe final y actualización
  de la documentación.
- **No previsto** (solo aplicaría si algún día se decide publicar, en una issue nueva):
  proveedor u hosting, dominio, HTTPS real con 301, HSTS real, certificado, SMTP real,
  IP/VPN del editor de n8n, `N8N_SECURE_COOKIE=true` en producción, secretos de producción,
  Mailpit fuera de producción, SIEM/alertas 24/7, antivirus de CV y cumplimiento legal real.
- **`main`**: cuando esta PR se mergee en `dev`, se abrirá una PR `dev` → `main` para
  actualizar la rama principal del repositorio (no es publicar la web).

## 2. Secretos en el historial de git (`gitleaks`)

- **Herramienta**: `gitleaks 8.30.1` (release oficial de GitHub, binario temporal fuera del
  repositorio; no se versiona).
- **Comando**: `gitleaks git . --log-opts="--all" --no-banner --redact --report-format json
  --report-path <temp>\report-git.json --exit-code 0` (24 commits, todas las ramas; informe
  siempre redactado, sin imprimir valores).
- **Primera pasada: 4 hallazgos**, todos `generic-api-key` en `.env.example` y todos
  **falsos positivos** (marcadores de ejemplo `cambia-por-...`, no secretos reales; el propio
  archivo lo indica en su cabecera):

| Commit (corto) | Fecha del commit | Archivo | Línea | Variable | Motivo |
|---|---|---|---|---|---|
| `5d2cebab` | 30-dic-2026 | `.env.example` | 27 | `API_KEY_EMPLEO` | marcador `cambia-por-una-clave-aleatoria-de-32-o-mas` |
| `055729fb` | 24-dic-2026 | `.env.example` | 15 | `N8N_ENCRYPTION_KEY` | marcador `cambia-por-una-clave-larga-aleatoria-de-32-o-mas` |
| `055729fb` | 24-dic-2026 | `.env.example` | 16 | `N8N_USER_MANAGEMENT_JWT_SECRET` | marcador `cambia-por-un-secreto-largo-aleatorio-de-32-o-mas` |
| `055729fb` | 24-dic-2026 | `.env.example` | 20 | `API_KEY_RESERVA` | marcador `cambia-por-una-clave-aleatoria-de-32-o-mas` |

- **Justificación**: las 4 huellas se añadieron a [`.gitleaksignore`](../.gitleaksignore) con
  un comentario que explica que son marcadores de ejemplo. No hay nada que rotar ni que
  reescribir en el historial: no son secretos.
- **Segunda pasada: `no leaks found`** (0 hallazgos; informe JSON `[]`; exit 0). Se escanearon
  unas 896 KB en 24 commits.
- **Comprobación independiente**: con un script de Python (sin imprimir valores) se buscaron
  los 4 valores actuales de `.env` (`N8N_ENCRYPTION_KEY`, `N8N_USER_MANAGEMENT_JWT_SECRET`,
  `API_KEY_RESERVA` y `API_KEY_EMPLEO`) en todos los archivos versionados y en
  `git log --all -p --binary` (24 commits): **0 coincidencias** en el árbol y **0** en el
  historial. `.env` sigue en `.gitignore` y no está versionado.

## 3. Dependabot

- **Qué es y por qué se usa**: Dependabot es el bot de GitHub que avisa (abriendo una PR) cuando
  hay versiones nuevas o vulnerabilidades en dependencias declaradas. El repositorio es
  público, así que está disponible sin coste y sin credenciales ni secretos.
- **Configuración creada** en [`.github/dependabot.yml`](../.github/dependabot.yml):
  - `docker-compose` en `/` (avisos semanales de `docker-compose.yml`: `n8nio/n8n:3.7.6` y
    `axllent/mailpit:v1.35.1`), límite de 5 PRs abiertas.
  - `docker` en `/nginx` (avisos semanales de `nginx/Dockerfile`: `nginx:1.30.9-alpine`),
    límite de 5 PRs abiertas.
  - Sin `github-actions` porque el repositorio no tiene workflows; sin etiquetas personalizadas
    ni secretos. Validado con PyYAML 6.0.3 y contrastado con la documentación oficial de
    ecosistemas de Dependabot (`docker-compose` v2/v3 y `docker`).
- **Matiz honesto**: Dependabot lee la configuración de la rama por defecto (`main`), que está
  23 commits por detrás de `dev`. Empezará a actuar cuando la PR `dev` → `main` lleve
  `.github/dependabot.yml` a `main`; hasta entonces no abre PRs. Las PRs que abra habrá que
  revisarlas, probarlas y mergearlas a mano (normalmente en una tarea de mantenimiento).
- **Límite**: Dependabot avisa de versiones nuevas; no sustituye al escaneo de
  vulnerabilidades de las imágenes (sección 4) ni actualiza nada solo.
- **Actualización posterior (1-ene-2027, issues #40 y #41)**: al llegar la configuración a
  `main`, Dependabot abrió la PR #40 (`nginx:1.30.9-alpine` → `1.31.0-alpine`). Se probó en
  local: construía, el contenedor quedaba sano y pasaba el validador y las comprobaciones de
  cabeceras, CSP, MIME y rutas bloqueadas, pero Trivy (misma base de datos) empeoraba de 19
  hallazgos y 0 CRITICAL (Alpine 3.24.4) a 281 y 1 CRITICAL (Alpine 3.23.4; `CVE-2026-111497`
  en `brotli-libs`). Se cerró sin mergear y se borró su rama. Después se desactivaron las PRs
  de versión con `open-pull-requests-limit: 0` en ambos ecosistemas: la idea inicial era
  mantener un seguimiento continuado, pero no aporta una vez acabado el proyecto formativo y
  una lista de PRs automáticas sin atender daría una imagen de dejadez. El archivo se conserva
  con la nota explicativa para poder reactivarlo si el proyecto se retoma.

## 4. Escaneo local de imágenes (Trivy)

- **Docker Scout v1.25.0**: se probó `docker scout cves local://safevita-nginx:local` y falló
  porque exige iniciar sesión con un Docker ID o PAT («Log in with your Docker ID…»). No se
  usaron credenciales del autor; se descartó.
- **Alternativa**: `trivy 0.77.0` (release oficial de GitHub, zip de 54.285.569 B, binario
  temporal fuera del repositorio). El primer intento con la caché en `C:` falló por falta de
  espacio en disco; se movieron la caché y los temporales a `F:` y funcionó. El primer intento
  con la imagen de n8n agotó 15 minutos; se repitió con 40 minutos.
- **Comando**: `trivy image --image-src docker --scanners vuln <imagen>` (solo
  vulnerabilidades de paquetes del sistema y de lenguaje; sin escaneo de secretos ni de
  configuración, que ya cubren `gitleaks` y las pruebas de las fases 2 y 3).
- **Resultados reales**:

| Imagen | Base | Hallazgos | CRITICAL | HIGH | MEDIUM | LOW | Con solución disponible | Dónde |
|---|---|---|---|---|---|---|---|---|
| `safevita-nginx:local` | `nginx:1.30.9-alpine` (Alpine 3.24.4) | 19 | 0 | 9 | 7 | 3 | 19/19 | Paquetes del SO: `busybox`, `busybox-binsh`, `ssl_client` (1.37.0-r31) y `zlib` (1.3.2-r1) |
| `axllent/mailpit:v1.35.1` | Alpine 3.25.0 | 12 | 0 | 3 | 6 | 3 | 12/12 | Paquetes del SO: `busybox`, `busybox-binsh`, `ssl_client` (1.38.0-r9); binario Go `mailpit`: 0 |
| `n8nio/n8n:3.7.6` | Alpine 3.25.0 + Node.js (dependencias empaquetadas de n8n) | 50 | 0 | 13 | 28 | 9 | 49/50 | SO: `busybox`, `busybox-binsh`, `ssl_client` (1.38.0-r9; 3 HIGH, 6 MEDIUM, 3 LOW). Node.js: 38 avisos en dependencias empaquetadas en la imagen oficial de n8n (`domutils`, `parse5`, `ws`, `promzard`…; 10 HIGH, 22 MEDIUM, 6 LOW) |

- **CVEs únicos en las imágenes de Nginx y Mailpit** (los mismos avisos de BusyBox se repiten
  en los tres paquetes `busybox`, `busybox-binsh` y `ssl_client`):
  - **HIGH**: `CVE-2026-124747` (BusyBox `wget`, desbordamiento de búfer en la reanudación FTP;
    corregido en 1.37.0-r35 / 1.38.0-r12), `CVE-2026-140044` (BusyBox `httpd`, divulgación de
    información; corregido en 1.37.0-r32; no afecta a Mailpit) y `CVE-2026-38754` (BusyBox
    `ifsbreakup()`, denegación de servicio; corregido en 1.37.0-r33; no afecta a Mailpit).
  - **MEDIUM**: `CVE-2026-38753` y `CVE-2026-38755` (BusyBox `awk_sub()` y `evalcommand()`,
    denegación de servicio; corregidos en versiones posteriores de BusyBox) y `CVE-2026-4738`
    (`zlib` en Nginx; corregido en 1.4-r0).
  - **LOW**: `CVE-2025-60876` (BusyBox `wget`, inyección de cabeceras; corregido en 1.37.0-r35 /
    1.38.0-r11).
- **n8n (`n8nio/n8n:3.7.6`)**: 50 hallazgos (13 HIGH, 28 MEDIUM, 9 LOW; 23 CVE únicos), 49
  con solución disponible y 0 CRITICAL. 12 son del SO Alpine 3.25.0 (los mismos avisos de
  BusyBox que Mailpit) y 38 de paquetes Node.js empaquetados dentro de la imagen oficial de
  n8n: `domutils` 2.8.0/3.2.2 → 4.1.0 (`CVE-2026-145164`, `CVE-2026-145165`), `parse5` 7.3.0
  → 8.1.1 (`CVE-2026-133245`), `ws` 8.23.0 → 8.23.2/8.23.4 (`CVE-2026-162250`,
  `CVE-2026-162251`, `CVE-2026-162252`, `CVE-2026-162253`) y `promzard` 3.0.1
  (`CVE-2026-127109`, HIGH, sin versión corregida disponible), entre otros de severidad
  MEDIUM y LOW. No se añadió ningún paquete: todo viene en la imagen oficial.
- **Interpretación honesta**:
  - En Nginx y Mailpit todas las vulnerabilidades están en **paquetes del sistema base** de la
    imagen (BusyBox y zlib). En n8n, además del sistema base (Alpine/BusyBox), hay 38 avisos en
    **dependencias Node.js empaquetadas en la imagen oficial** `n8nio/n8n:3.7.6`. En ningún
    caso están en `web/`, en la configuración de Nginx ni en los workflows propios. Todas
    tienen versión corregida disponible salvo `promzard` 3.0.1 (1 HIGH en n8n).
  - El riesgo real en este proyecto es **limitado** mientras se use solo en local: los puertos
    se publican únicamente en `127.0.0.1`, Mailpit es local y n8n no está publicado. Aun así,
    es un hallazgo real y se documenta; no se oculta.
  - **No se actualizaron las imágenes en esta issue** para no cambiar el stack ya probado en
    las fases 2 y 3 (las versiones fijadas se mantienen). **Recomendación**: abrir una issue de
    mantenimiento (o revisar las PRs de Dependabot) para actualizar las imágenes (`nginx`,
    Mailpit y, sobre todo, n8n a una versión más reciente que corrija sus dependencias
    Node.js), reconstruir y volver a pasar las pruebas de la fase 2/3.
  - Trivy no revisa la imagen `nginx` sin construir; se escaneó la imagen local
    `safevita-nginx:local`, que es la que se usa en Compose y se construye sobre
    `nginx:1.30.9-alpine`.

## 5. Residuo SQLite de n8n: decisión y recomendación

**Hallazgo (resumen del informe F3, sección 4.1)**: tras un envío válido no quedan filas vivas
en `execution_entity`/`execution_data` (`(0,0)`), `storage` queda vacío, el binario y la marca
del CV no aparecen y el CSV está enmascarado; pero los campos de texto del formulario pueden
quedar en páginas libres y en el WAL de `database.sqlite` de n8n 3.7.6 hasta que se reutilicen
o se compacte. Un `VACUUM` en una copia los elimina; no se ejecutó en la base real.

**Decisión para este alcance**: **aceptarlo y documentarlo** como limitación conocida de n8n
3.7.6, sin tocar la base real ni los CSV. Motivos:

- Los datos que se usan son **ficticios** y el entorno es **solo local** (puertos en
  `127.0.0.1`, sin despliegue en producción previsto). No hay datos personales reales.
- No hay filas vivas ni copia del CV; el residuo es de campos de texto que n8n manejó en
  memoria, no un fallo del contrato de la fase 3.
- Hacer `VACUUM` de la base real de n8n o recrear el volumen no aporta una mejora proporcional
  en este alcance y podría afectar a las credenciales/estado local ya probado.

**Recomendación de mantenimiento** (si se quiere limpiar o si el proyecto cambia):

- No usar nunca datos personales ni currículums reales con esta configuración.
- Controlar el acceso al volumen `n8n_data` y a sus copias de seguridad (es el único lugar
  donde vive el SQLite interno).
- Para limpiar el residuo: con n8n **parado**, compactar la base (`VACUUM` sobre una copia de
  seguridad o sobre la base con los servicios parados) o recrear el volumen con
  `docker compose down -v` si se acepta perder los datos locales de prueba (CSV, credenciales
  y Mailpit).
- **Si algún día se decide publicar** con datos reales: habrá que revisar esta decisión y
  valorar mitigaciones (compactación programada, otra persistencia o un n8n que no escriba
  esos campos en SQLite).

## 6. Repaso de los 27 requisitos (`specs/00-seguridad.md`)

Estados finales tras la revisión (el detalle de cada punto está en la tabla de
[`specs/00-seguridad.md`](../specs/00-seguridad.md)):

| # | Requisito | Estado final |
|---|---|---|
| 1 | Autenticación sólida | Parcial F2/F3 (local probado); producción no prevista (contraseña larga, `N8N_SECURE_COOKIE=true`, IP/VPN solo si se publica) |
| 2 | Claves API fuera del navegador | Hecho F3 (local) |
| 3 | Proteger la base de datos | No aplica hoy (CSV F2 y F3 probados); residuo SQLite aceptado y documentado (#10) |
| 4 | Forzar HTTPS | No previsto (sin despliegue); en local HTTP a propósito, sin HSTS |
| 5 | Hashear contraseñas | No aplica hoy |
| 6 | Validar en el servidor | Hecho F3 (local) |
| 7 | Proteger del XSS | Hecho F3 (local) |
| 8 | Registrar y vigilar actividad sospechosa | Parcial F3 (local; sin SIEM) |
| 9 | Blindar rutas de administración | Hecho F3 (local) |
| 10 | Consultas parametrizadas | No aplica hoy |
| 11 | Revisar variables de entorno | Hecho F3 + revisión local #10 (sin producción) |
| 12 | Límite de peticiones | Hecho F3 (local) |
| 13 | Restringir CORS | Hecho F3 (local) |
| 14 | Cabeceras de seguridad | Hecho F3 (local, sin HSTS); HSTS no previsto |
| 15 | Cookies de sesión seguras | No aplica hoy en la web; n8n seguro solo si se publica (no previsto) |
| 16 | Protección CSRF | Hecho F3 (local) |
| 17 | Caducidad de enlaces de recuperación | No aplica hoy |
| 18 | Limitar tipo y tamaño de archivos | Hecho F3 (local) |
| 19 | Verificar precios y pagos en el servidor | No aplica hoy |
| 20 | Apagar el modo depuración en producción | Parcial F3 (local); producción no prevista (Mailpit solo local) |
| 21 | Actualizar dependencias vulnerables | Hecho F3 + revisión local #10 (imágenes fijadas, Trivy pasado; Dependabot configurado y sus PRs de versión desactivadas al cerrar el proyecto, #41; ver secciones 3 y 4) |
| 22 | Quitar paquetes que no se usan | Hecho F1 |
| 23 | Buscar archivos expuestos | Hecho F3 (local) |
| 24 | Buscar secretos en el historial de git | Hecho F3 + revisión local #10 (`gitleaks` sin hallazgos tras justificar 4 falsos positivos) |
| 25 | Revocar y cambiar claves comprometidas | Hecho F3 (probado en local); SMTP real y panel solo si se publica (no previsto) |
| 26 | Revisión de seguridad a fondo | Hecho F3 + revisión local #10 (informes F1–F3 y este informe final; producción no prevista) |
| 27 | Probar protecciones e informe | Hecho F3 + revisión local #10 (informe final y decisión sobre el SQLite) |

- **Ningún punto de producción real se marca como hecho**: se queda en «no previsto» o
  «parcial» con la parte local probada.
- **Estados desactualizados corregidos**:
  - `specs/README.md`: fila 02 (antes «Propuesta para revisión; implementación pendiente»;
    ahora implementada y probada en local, PR #20 mergeada, squash `1cf8754`), filas 00, 01 y
    03, y bullet de este informe.
  - `specs/02-reserva-cita.md`: cabecera con la PR #20 ya mergeada (squash `1cf8754`; issue #6
    cerrada) y referencias a producción pasadas a condicionales o «no previsto».
  - `specs/01-ui-ux.md`: criterios que dependían de F2/F3 marcados `[x]` con su evidencia
    (envío real de éxito, CSP/cabeceras/rate limit en Nginx y tipos MIME); se comprobó en la
    revisión que `curl -I http://127.0.0.1:8080/assets/centro-barcelona.webp` devuelve
    `Content-Type: image/webp` y `curl -I http://127.0.0.1:8080/js/app.js` devuelve
    `text/javascript`, con CSP y sin HSTS. Siguen pendientes los criterios que no se probaron
    (Firefox/Safari, lector de pantalla, 390 px, `prefers-reduced-motion`/zoom).
  - `specs/03-solicitud-empleo.md`: cabecera, issues relacionadas, fuera de alcance y
    menciones de producción/SMTP real pasadas a condicionales o «no previsto».
- **Datos de la PR #20 y de la issue #6** (comprobados con la API de GitHub): PR #20 mergeada
  el 2026-12-29T11:31:53Z (squash `1cf8754`); issue #6 cerrada el 2026-12-29T11:32:32Z.

## 7. Documentación actualizada

- `specs/00-seguridad.md`: leyenda y estados (nuevos `Revisión local #10` y `No previsto`),
  filas 1, 3, 4, 9, 11, 14, 15, 20, 21, 24, 25, 26 y 27, resumen, regla 9, sección 5 (nueva
  subsección de la revisión final y tabla de pruebas), nota de rotación (sección 6) y fuera de
  alcance (sección 7).
- `specs/README.md`: filas 00, 01, 02 y 03 y bullet de este informe.
- `specs/01-ui-ux.md`, `specs/02-reserva-cita.md` y `specs/03-solicitud-empleo.md`: estados y
  referencias a producción actualizadas.
- `README.md`: estado, árbol de carpetas (`.github/dependabot.yml`, `.gitleaksignore`,
  `docs/informe-revision-final.md`), tabla de rutas, versiones/Dependabot, nota del residuo
  SQLite, hoja de ruta y decisiones (sin publicación prevista).
- `docs/flujo-de-trabajo.md`: la tarea de cierre del backlog pasa de «Publicación y
  producción» a «Revisión final de seguridad en local».
- `docs/informe-seguridad-fase-1.md`, `-2.md` y `-3.md`: nota breve al inicio que remite a
  este informe; el contenido histórico no se toca.
- `docs/ai-log.md`: nueva entrada T-021 y actualización de T-020 con el merge de la PR #37
  (squash `f56d36a`, `merged_at=2026-12-31T16:09:13Z`), la rama borrada y la issue #36 cerrada
  (`2026-12-31T16:13:16Z`).
- `docs/informe-revision-final.md`: este informe.

## 8. Riesgos abiertos y no previstos

**Riesgos abiertos y aceptados o pendientes de mantenimiento**:

- **Residuo SQLite de n8n** (sección 5): aceptado y documentado como limitación conocida de
  n8n 3.7.6; recomendación de compactar/`VACUUM` con n8n parado o recrear el volumen.
- **Vulnerabilidades en las imágenes** (sección 4): 81 hallazgos en total (0 CRITICAL; 25
  HIGH, 41 MEDIUM, 15 LOW); 80 con solución disponible y 1 HIGH sin versión corregida
  (`promzard` 3.0.1 en dependencias empaquetadas de n8n). En Nginx y Mailpit son paquetes del
  SO base; en n8n, el SO base más dependencias Node.js de la imagen oficial. Pendiente de una
  tarea de mantenimiento (actualizar imágenes, reconstruir y volver a probar). Mientras
  tanto, uso solo local.
- **Sin antivirus ni análisis de malware del CV**: validación por extensión, MIME, firma
  mágica, DOCX mínimo, tamaño y nombre; nunca en `web/`.
- **Sin SIEM ni alertas automáticas**: vigilancia manual de logs; el límite de peticiones es
  por IP y en memoria (se reinicia con Nginx).
- **Sin transacción** entre correos y CSV; sin garantía de simultaneidad en el CSV.
- **Sin cumplimiento legal real** (RGPD, ENS, ISO 27001): la política de privacidad es una
  demo honesta.
- **Dependabot**: sus PRs de versión quedaron desactivadas al cerrar el proyecto (issue #41);
  no sustituye a un escaneo continuo de vulnerabilidades, así que cualquier actualización
  futura debe ser una tarea de mantenimiento con pruebas y Trivy.
- **Criterios de frontend no probados** (spec 01): Firefox/Safari reales, lector de pantalla,
  móvil a 390 px, `prefers-reduced-motion` y zoom al 200 %.

**No previsto (sin despliegue en producción)**: proveedor u hosting, dominio, HTTPS real con
301, HSTS real, certificado, SMTP real, IP/VPN del editor de n8n, `N8N_SECURE_COOKIE=true` en
producción, secretos de producción, Mailpit fuera de producción, SIEM/alertas 24/7 y
cumplimiento legal real. Si algún día se decide publicar, se abrirá una issue nueva con ese
alcance y se revisará el residuo SQLite y las imágenes base.

## 9. Comprobaciones ejecutadas y cómo reproducir

En local, con datos ficticios y sin imprimir secretos:

```powershell
# Validador del repositorio (Python 3.12)
python -X utf8 scripts/validar.py
git diff --check

# gitleaks (binario temporal fuera del repo; no versionar)
& "<temp>\gitleaks.exe" git . --log-opts="--all" --no-banner --redact --exit-code 0

# Dependabot: comprobar que el YAML es válido
python -X utf8 -c "import yaml; d = yaml.safe_load(open('.github/dependabot.yml', encoding='utf-8')); print(d['version'], [u['package-ecosystem'] + ':' + u['directory'] for u in d['updates']])"

# Trivy (caché en un disco con espacio libre suficiente)
$env:TRIVY_CACHE_DIR = "F:\_trivy_cache_safevita\cache"
& "<temp>\trivy.exe" image --image-src docker --scanners vuln safevita-nginx:local
& "<temp>\trivy.exe" image --image-src docker --scanners vuln n8nio/n8n:3.7.6
& "<temp>\trivy.exe" image --image-src docker --scanners vuln axllent/mailpit:v1.35.1

# Tipos MIME y cabeceras en local (servicios arrancados)
curl.exe -sI http://127.0.0.1:8080/assets/centro-barcelona.webp
curl.exe -sI http://127.0.0.1:8080/js/app.js
```

- `gitleaks`: 4 falsos positivos justificados en `.gitleaksignore`; segunda pasada `no leaks
  found` (0 hallazgos, 24 commits). Valores de `.env` frente al árbol y al historial: 0
  coincidencias.
- Dependabot: YAML validado con PyYAML 6.0.3 (`version: 2`; `docker-compose` en `/` y `docker`
  en `/nginx`; `open-pull-requests-limit: 0` en ambos tras la issue #41).
- Trivy: `safevita-nginx:local` 19 (9 HIGH, 7 MEDIUM, 3 LOW; 19 con solución),
  `axllent/mailpit:v1.35.1` 12 (3 HIGH, 6 MEDIUM, 3 LOW; 12 con solución) y
  `n8nio/n8n:3.7.6` 50 (13 HIGH, 28 MEDIUM, 9 LOW; 49 con solución); 0 CRITICAL en las tres.
- `python -X utf8 scripts/validar.py`: 8 OK, 0 avisos, 0 fallos (123 enlaces locales
  revisados, 36 archivos de texto sin secretos evidentes, `legacy/` sin cambios frente a
  `dev`, `node --check web/js/app.js` correcto).
- `git diff --check` sin errores; `git status --short` solo muestra los archivos previstos de
  la issue #10; `.env` no aparece; `web/`, `legacy/`, `nginx/`, `docker-compose.yml` y
  `n8n-workflows/` sin cambios.

## 10. Conclusión

La revisión final de seguridad **en local** queda hecha: no hay secretos en el historial
(`gitleaks`), Dependabot se configuró para avisar semanalmente aunque sus PRs de versión
quedaron desactivadas al cerrar el proyecto formativo (issue #41) tras comprobar que la
primera propuesta empeoraba el escaneo, las imágenes se escanearon con Trivy y sus hallazgos
(paquetes del sistema base y dependencias Node.js de la imagen oficial de n8n; casi todos con
solución disponible) se documentan para mantenimiento, y el residuo SQLite de n8n se acepta y
documenta como limitación conocida para este alcance. Los 27 requisitos están repasados y solo
figura como hecho lo probado en local; lo que depende de publicar en producción queda **no
previsto**. No se ha desplegado nada y no se va a publicar la web. La PR de la issue #10 se
mergeó en `dev` (squash `8609e0e`) y `main` se actualizó con `dev` mediante la PR #39; después
se cerró la PR #40 de Dependabot sin mergear y se desactivaron sus PRs de versión (issue #41).
