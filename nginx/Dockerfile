# Imagen local de Nginx para la fase 2 (issues #3 y #4).
#
# Se construye a partir de una versión fija de nginx (nunca latest) y copia dentro
# el frontend de web/ y la configuración de nginx/. No se usan bind mounts de web/
# ni de nginx/ porque el proyecto está en la unidad extraíble F: y Docker Desktop
# en Windows no comparte unidades extraíbles (los montajes llegan vacíos).
#
# La configuración se copia como PLANTILLA: al arrancar, el entrypoint oficial de
# Nginx aplica envsubst para inyectar API_KEY_RESERVA desde la variable de entorno
# del contenedor. La clave real nunca se copia en la imagen.
#
# Tras cambiar web/ o nginx/, reconstruir con:
#   docker compose up -d --build nginx

FROM nginx:1.30.9-alpine

COPY web/ /usr/share/nginx/html/
COPY nginx/templates/ /etc/nginx/templates/
COPY nginx/security-headers.conf /etc/nginx/snippets/security-headers.conf
