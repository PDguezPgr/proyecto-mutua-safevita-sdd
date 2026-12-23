# Versión original (v1) — Bootstrap

Copia sin modificar de los archivos con los que nació el proyecto (carpeta `Mutua_Bootstrap`). Sirve como punto de partida y como recuerdo de la evolución; **no se edita**.

- `indexMutuaB.html`: portada (carrusel, empresa, especialidades, pruebas diagnósticas).
- `reservaOnlineB.html`: formulario de reserva de cita.
- `solicitudTrabajoB.html`: formulario "Trabaja con nosotros" con subida de CV.
- `MutuaStylesB.css`: estilos originales.

Las páginas apuntan a `./assets/...`. Las imágenes originales **no** están duplicadas aquí: se copiaron a `web/assets/`, donde se renombraron y optimizaron (WebP/PNG, 24 archivos, 0,55 MB) para la web nueva. Para ver esta versión tal cual, copia la carpeta `assets` original del curso junto a estos archivos o abre la carpeta original (`Mutua_Bootstrap`).

## Problemas conocidos (documentados, no corregidos aquí)

- Los campos de texto de ambos formularios repiten `name="datos_personales"`.
- `solicitudTrabajoB.html`: el check de privacidad y el botón "Enviar" están dentro de `#privacidad`, que está colapsado; además el `<form>` no tiene `enctype="multipart/form-data"`.
- `reservaOnlineB.html`: etiquetas mal anidadas (el `<form>` se cierra de forma implícita antes de tiempo), radios sin `value`, checkboxes sin `name` ni `id` correctos, `label for="dia"` y `for="usuario"` sin campo asociado.
- `reservaOnlineB.html`: la especialidad Cardiología aparece dos veces; los valores `herraez` y `perez` se repiten en especialidades distintas.
- Ambos formularios piden datos que no deberían enviarse a ningún sitio (contraseña y nº de tarjeta en la reserva).
- `MutuaStylesB.css`: `margin: 5;` sin unidad y `font-weight: 100em;` no válido.
- Las tres páginas declaran `lang="en"`.
- Enlaces de redes sociales sin `https://` (`https:www.youtube.com`) y una etiqueta `</summary>` suelta en el pie.
- El script de Bootstrap se carga en el `<head>`.
