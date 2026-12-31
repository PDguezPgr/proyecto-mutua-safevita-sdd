#!/usr/bin/env python3
"""Apoyo para la demo de la fase 3 (solicitud de empleo con CV).

Uso desde la raiz del repositorio:

    python -X utf8 scripts/demo_empleo.py preparar
    python -X utf8 scripts/demo_empleo.py limpiar

- `preparar` crea en `demo-local/` (ignorado por git) dos ficheros ficticios:
  - `cv-ana-ficticio.pdf`: un PDF valido de una pagina con texto y una marca ficticia.
  - `cv-malicioso.exe`: un fichero inerte de 27 bytes (cabecera MZ + texto
    ficticio) para el error forzado 415. No es un ejecutable real.
- `limpiar` deja el entorno local como antes de la demo: vacia Mailpit, borra
  `empleo.csv` de prueba y el directorio temporal `/tmp/n8nDataTableUploads` de n8n.
  No toca `reservas.csv`, no modifica la base de datos de n8n (no hace VACUUM) y no
  borra `demo-local/`.

Solo usa la biblioteca estandar de Python y datos ficticios. No lee ni imprime `.env`,
claves ni credenciales.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESTINO = ROOT / "demo-local"
MAILPIT_URL = "http://127.0.0.1:8025/api/v1/messages"
CSV_EMPLEO = "/home/node/.n8n/safevita/empleo.csv"
TMP_N8N = "/tmp/n8nDataTableUploads"
MARCA_PDF = "MARCA-FICTICIA-DEMO-SAFEVITA-2026"


def crear_pdf_ficticio() -> bytes:
    """Genera un PDF 1.4 minimo valido (una pagina, fuente Helvetica) con texto ficticio."""
    contenido = "\n".join(
        [
            "BT",
            "/F1 18 Tf",
            "72 760 Td",
            "(CV FICTICIO - Ana Fernandez Martinez) Tj",
            "/F1 12 Tf",
            "0 -28 Td",
            "(Mutua SafeVita es una empresa ficticia. Documento de demo.) Tj",
            "0 -22 Td",
            "(Enfermeria y Tecnico en Informatica y Sistemas - DEMO 2026) Tj",
            "0 -22 Td",
            f"({MARCA_PDF} - no usar datos reales) Tj",
            "ET",
            "",
        ]
    ).encode("ascii")
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(contenido)).encode("ascii") + b" >>\nstream\n" + contenido + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for numero, objeto in enumerate(objetos, start=1):
        offsets.append(len(pdf))
        pdf += f"{numero} 0 obj\n".encode("ascii") + objeto + b"\nendobj\n"
    inicio_xref = len(pdf)
    pdf += f"xref\n0 {len(objetos) + 1}\n".encode("ascii")
    pdf += b"0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode("ascii")
    pdf += (
        f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
        f"startxref\n{inicio_xref}\n%%EOF\n"
    ).encode("ascii")
    return bytes(pdf)


def crear_exe_ficticio() -> bytes:
    """Fichero inerte de 27 bytes: cabecera MZ y texto ficticio (no es un ejecutable real)."""
    return b"MZ" + b" FICTICIO-E2E-ERROR-CV\r\n\x00"


def cmd_preparar(_args: argparse.Namespace) -> int:
    DESTINO.mkdir(parents=True, exist_ok=True)
    pdf = DESTINO / "cv-ana-ficticio.pdf"
    exe = DESTINO / "cv-malicioso.exe"
    pdf.write_bytes(crear_pdf_ficticio())
    exe.write_bytes(crear_exe_ficticio())
    print("Ficheros ficticios creados en demo-local/ (ignorado por git):")
    print(f"  - {pdf.relative_to(ROOT).as_posix()} ({pdf.stat().st_size} bytes, PDF valido)")
    print(f"  - {exe.relative_to(ROOT).as_posix()} ({exe.stat().st_size} bytes, inerte, no ejecutable)")
    print("Para la demo: adjunta el PDF en el formulario y usa el .exe solo en el error forzado.")
    print("Recuerda que los datos personales del guion son ficticios.")
    return 0


def vaciar_mailpit() -> bool:
    peticion = urllib.request.Request(MAILPIT_URL, method="DELETE")
    try:
        with urllib.request.urlopen(peticion, timeout=10) as respuesta:
            if respuesta.status in (200, 204):
                print("OK  Mailpit vaciado (0 mensajes).")
                return True
            print(f"AVISO  Mailpit respondio HTTP {respuesta.status} al vaciar.")
            return False
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"ERROR  No se pudo vaciar Mailpit en {MAILPIT_URL} ({error}).")
        print("       Comprueba que Docker Desktop esta arrancado y los servicios estan sanos.")
        return False


def ejecutar_docker(argumentos: list[str], descripcion: str) -> bool:
    try:
        r = subprocess.run(
            ["docker", "compose", "exec", "-T", *argumentos],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except FileNotFoundError:
        print(f"ERROR  No se encontro el comando 'docker' ({descripcion}).")
        return False
    except subprocess.TimeoutExpired:
        print(f"ERROR  Tiempo agotado ejecutando docker compose exec ({descripcion}).")
        return False
    if r.returncode != 0:
        detalle = (r.stderr or r.stdout or "").strip().splitlines()
        print(f"ERROR  {descripcion}: {' | '.join(detalle[:3])}")
        return False
    print(f"OK  {descripcion}.")
    return True


def cmd_limpiar(_args: argparse.Namespace) -> int:
    print("Limpiando los datos de prueba de la demo (solo entorno local):")
    ok = True
    ok = vaciar_mailpit() and ok
    ok = ejecutar_docker(
        ["n8n", "rm", "-f", CSV_EMPLEO],
        "empleo.csv de prueba eliminado (se recreara con cabecera en la primera solicitud valida)",
    ) and ok
    ok = ejecutar_docker(
        ["-u", "root", "n8n", "rm", "-rf", TMP_N8N],
        f"directorio temporal {TMP_N8N} de n8n eliminado (si existia)",
    ) and ok
    print("No se ha tocado reservas.csv, ni la base de datos de n8n (sin VACUUM), ni demo-local/.")
    if not ok:
        print("Limpieza incompleta: revisa los errores de arriba.")
        return 1
    print("Limpieza completada.")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    parser = argparse.ArgumentParser(
        description="Prepara ficheros ficticios y limpia el entorno local para la demo de empleo."
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("preparar", help="crea demo-local/cv-ana-ficticio.pdf y demo-local/cv-malicioso.exe")
    sub.add_parser("limpiar", help="vacia Mailpit, borra empleo.csv de prueba y el /tmp temporal de n8n")
    args = parser.parse_args()
    if args.comando == "preparar":
        return cmd_preparar(args)
    return cmd_limpiar(args)


if __name__ == "__main__":
    raise SystemExit(main())
