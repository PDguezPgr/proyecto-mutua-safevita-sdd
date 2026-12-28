#!/usr/bin/env bash
# Prueba manual de solicitud de reserva (Mutua SafeVita).
#
# Uso desde Git Bash, en la raíz del proyecto:
#   bash scripts/prueba_reserva.sh              # webhook de PRUEBA de n8n (pulsa antes "Execute workflow")
#   bash scripts/prueba_reserva.sh produccion   # webhook de producción directo a n8n (127.0.0.1:5678)
#   bash scripts/prueba_reserva.sh web          # a través de Nginx, igual que el formulario (127.0.0.1:8080)
#   bash scripts/prueba_reserva.sh <url>        # cualquier URL completa (http://...)
#
# La clave X-Api-Key se lee de .env y nunca se imprime.
# Los datos enviados son ficticios: no usar datos personales reales.

set -eu

MODO="${1:-test}"
BASE_LOCAL="http://127.0.0.1:5678"

case "$MODO" in
  test)       URL="$BASE_LOCAL/webhook-test/reserva" ;;
  produccion) URL="$BASE_LOCAL/webhook/reserva" ;;
  web)        URL="http://127.0.0.1:8080/api/reserva" ;;
  http*)      URL="$MODO" ;;
  *)
    echo "Uso: bash scripts/prueba_reserva.sh [test|produccion|web|<url>]" >&2
    exit 1
    ;;
esac

# Lee la API key de .env sin mostrarla (tolera finales de línea CRLF).
CLAVE=""
if [ -f .env ]; then
  CLAVE="$(grep -E '^API_KEY_RESERVA=' .env | tail -n 1 | cut -d= -f2- | tr -d '\r' || true)"
fi
if [ -z "$CLAVE" ] && [ "$MODO" != "web" ]; then
  echo "ERROR: no se encontró API_KEY_RESERVA en .env" >&2
  exit 1
fi

# Fecha válida: dentro de 2 días (el workflow acepta entre hoy y +1 año).
FECHA="$(date -d '+2 days' +%F 2>/dev/null || date -v+2d +%F)"

cuerpo="$(mktemp)"
respuesta="$(mktemp)"
trap 'rm -f "$cuerpo" "$respuesta"' EXIT

cat > "$cuerpo" <<JSON
{
  "nombre": "Prueba Manual",
  "apellidos": "Usuario Ficticio",
  "telefono": "600 123 456",
  "email": "prueba.manual@ejemplo.com",
  "beneficiario": "solicitante",
  "especialidad": "cardiologia",
  "especialidad_nombre": "Cardiología",
  "medico": "cardiologia-fernandez",
  "medico_nombre": "Dra. Fernández",
  "fecha": "$FECHA",
  "franjas": ["manana", "tarde"],
  "mensaje": "Prueba manual desde Git Bash. ¿Qué tal?",
  "privacidad": true,
  "website": ""
}
JSON

echo "POST $URL (fecha solicitada: $FECHA)"
echo "Cuerpo enviado:"
cat "$cuerpo"
echo

if [ -n "$CLAVE" ]; then
  if ! HTTP="$(curl -sS --max-time 20 -o "$respuesta" -w '%{http_code}' \
    -X POST "$URL" \
    -H 'Content-Type: application/json; charset=utf-8' \
    -H "X-Api-Key: $CLAVE" \
    --data-binary "@$cuerpo")"; then
    echo "ERROR: no se pudo conectar con $URL (¿está Docker encendido?)" >&2
    exit 1
  fi
else
  if ! HTTP="$(curl -sS --max-time 20 -o "$respuesta" -w '%{http_code}' \
    -X POST "$URL" \
    -H 'Content-Type: application/json; charset=utf-8' \
    --data-binary "@$cuerpo")"; then
    echo "ERROR: no se pudo conectar con $URL (¿está Docker encendido?)" >&2
    exit 1
  fi
fi

echo "HTTP $HTTP"
cat "$respuesta"
echo
