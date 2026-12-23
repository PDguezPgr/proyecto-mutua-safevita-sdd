#!/usr/bin/env python3
"""Validacion local previa a una PR del proyecto Mutua SafeVita SDD.

Uso (desde la raiz del repositorio):

    python scripts/validar.py

Solo usa la biblioteca estandar de Python. Comprueba:
  - patrones prohibidos en web/ (XSS, scripts inline, estilos inline...)
  - recursos externos en web/ (CDN, fuentes, imagenes fuera)
  - referencias locales de web/ (HTML y CSS) que existan de verdad
  - enlaces locales de la documentacion markdown
  - secretos evidentes y que .env no este versionado
  - que legacy/ no se haya modificado frente a la rama dev
  - sintaxis de web/js/app.js con node --check (si node esta instalado)

No sustituye a las pruebas manuales de la spec (navegador, Lighthouse, curl,
Docker, etc.): solo detecta regresiones basicas antes de abrir la PR.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"

resultados: list[tuple[str, str, str]] = []  # (estado, titulo, detalle)


def anotar(estado: str, titulo: str, detalle: str = "") -> None:
    resultados.append((estado, titulo, detalle))


def ok(titulo: str, detalle: str = "") -> None:
    anotar("OK", titulo, detalle)


def aviso(titulo: str, detalle: str = "") -> None:
    anotar("AVISO", titulo, detalle)


def fallo(titulo: str, detalle: str = "") -> None:
    anotar("FALLO", titulo, detalle)


def leer(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def linea(texto: str, pos: int) -> int:
    return texto.count("\n", 0, pos) + 1


def ejecutar_git(*args: str) -> subprocess.CompletedProcess[str] | None:
    if not shutil.which("git") or not (ROOT / ".git").exists():
        return None
    return subprocess.run(
        ["git", "-C", str(ROOT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


# --------------------------------------------------------------------------
# 1. Patrones prohibidos en web/ (spec 00, regla 2)
# --------------------------------------------------------------------------
PATRONES_JS = [
    ("innerHTML", re.compile(r"innerHTML")),
    ("outerHTML", re.compile(r"outerHTML")),
    ("insertAdjacentHTML", re.compile(r"insertAdjacentHTML")),
    ("document.write", re.compile(r"document\.write")),
    ("eval(", re.compile(r"\beval\s*\(")),
    ("new Function", re.compile(r"\bnew\s+Function\b")),
    ("document.cookie", re.compile(r"document\.cookie")),
    ("localStorage", re.compile(r"localStorage")),
    ("sessionStorage", re.compile(r"sessionStorage")),
]

PATRON_SCRIPT_INLINE = re.compile(r"<script\b(?![^>]*\bsrc\s*=)[^>]*>", re.I)
PATRON_STYLE_INLINE_TAG = re.compile(r"<style\b[^>]*>", re.I)
PATRON_TAG = re.compile(r"<[^>]+>")
PATRON_HANDLER_INLINE = re.compile(r"\son[a-z]+\s*=", re.I)
PATRON_STYLE_ATTR = re.compile(r"\sstyle\s*=", re.I)
PATRON_JAVASCRIPT_URL = re.compile(r"(?:href|src|action)\s*=\s*[\"']\s*javascript:", re.I)


def comprobar_patrones_web() -> None:
    archivos = sorted(
        p for p in WEB.rglob("*")
        if p.is_file() and p.suffix.lower() in {".html", ".css", ".js"}
    )
    if not archivos:
        fallo("web/: sin patrones prohibidos", "no se han encontrado archivos HTML/CSS/JS")
        return

    hallazgos: list[str] = []
    for path in archivos:
        texto = leer(path)
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() in {".html", ".js"}:
            for nombre, patron in PATRONES_JS:
                for m in patron.finditer(texto):
                    hallazgos.append(f"{rel}:{linea(texto, m.start())} usa {nombre}")
        if path.suffix.lower() == ".html":
            for m in PATRON_SCRIPT_INLINE.finditer(texto):
                hallazgos.append(f"{rel}:{linea(texto, m.start())} script inline")
            for m in PATRON_STYLE_INLINE_TAG.finditer(texto):
                hallazgos.append(f"{rel}:{linea(texto, m.start())} etiqueta <style> inline")
            for m in PATRON_JAVASCRIPT_URL.finditer(texto):
                hallazgos.append(f"{rel}:{linea(texto, m.start())} URL javascript:")
            for tag in PATRON_TAG.finditer(texto):
                frag = tag.group(0)
                if PATRON_HANDLER_INLINE.search(frag):
                    hallazgos.append(f"{rel}:{linea(texto, tag.start())} manejador on* inline")
                if PATRON_STYLE_ATTR.search(frag):
                    hallazgos.append(f"{rel}:{linea(texto, tag.start())} atributo style inline")

    if hallazgos:
        fallo("web/: sin patrones prohibidos", "; ".join(hallazgos[:10]) + (" ..." if len(hallazgos) > 10 else ""))
    else:
        ok("web/: sin patrones prohibidos", f"{len(archivos)} archivos revisados")


# --------------------------------------------------------------------------
# 2. Recursos externos en web/
# --------------------------------------------------------------------------
PATRON_ATRIBUTO = re.compile(r"\b([a-zA-Z-]+)\s*=\s*[\"']([^\"']*)[\"']")
PATRON_URL_CSS = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.I)
PATRON_IMPORT_CSS = re.compile(r"@import\s+(?:url\()?\s*['\"]?([^'\")\s;]+)", re.I)
PATRON_FETCH_EXTERNO = re.compile(r"\b(?:fetch|WebSocket)\s*\(\s*['\"`]\s*(?:https?:)?//", re.I)
PATRON_PROTOCOL_RELATIVO = re.compile(r"^\s*//")
PATRON_HTTP = re.compile(r"^\s*https?://", re.I)


def es_externo(valor: str) -> bool:
    return bool(PATRON_HTTP.match(valor) or PATRON_PROTOCOL_RELATIVO.match(valor))


def comprobar_recursos_externos() -> None:
    hallazgos: list[str] = []
    for path in sorted(WEB.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".html", ".css", ".js"}:
            continue
        rel = path.relative_to(ROOT).as_posix()
        texto = leer(path)
        suf = path.suffix.lower()
        if suf == ".html":
            for tag in PATRON_TAG.finditer(texto):
                frag = tag.group(0)
                m_tag = re.match(r"<\s*([a-zA-Z0-9]+)", frag)
                nombre_tag = m_tag.group(1).lower() if m_tag else ""
                for m in PATRON_ATRIBUTO.finditer(frag):
                    attr, valor = m.group(1).lower(), m.group(2)
                    if attr == "src" or attr == "srcset":
                        if es_externo(valor):
                            hallazgos.append(f"{rel}:{linea(texto, tag.start())} <{nombre_tag} {attr}> externo")
                    elif attr == "href" and nombre_tag == "link":
                        if es_externo(valor):
                            hallazgos.append(f"{rel}:{linea(texto, tag.start())} <link href> externo")
                if re.search(r"<link\b[^>]*\brel\s*=\s*[\"'](?:preconnect|dns-prefetch|modulepreload|preload)", frag, re.I):
                    hallazgos.append(f"{rel}:{linea(texto, tag.start())} <link> de precarga externa")
        elif suf == ".css":
            for m in PATRON_IMPORT_CSS.finditer(texto):
                if es_externo(m.group(1)):
                    hallazgos.append(f"{rel}:{linea(texto, m.start())} @import externo")
            for m in PATRON_URL_CSS.finditer(texto):
                if es_externo(m.group(2)):
                    hallazgos.append(f"{rel}:{linea(texto, m.start())} url() externa")
        elif suf == ".js":
            for m in PATRON_FETCH_EXTERNO.finditer(texto):
                hallazgos.append(f"{rel}:{linea(texto, m.start())} peticion a URL externa")

    if hallazgos:
        fallo("web/: sin recursos externos", "; ".join(hallazgos[:10]))
    else:
        ok("web/: sin recursos externos")


# --------------------------------------------------------------------------
# 3. Referencias locales de web/ (HTML y CSS)
# --------------------------------------------------------------------------
ESQUEMAS_IGNORADOS = ("#", "mailto:", "tel:", "javascript:", "data:", "blob:", "about:")


def comprobar_referencias_web() -> None:
    total = 0
    rotas: list[str] = []

    def comprobar(ruta_texto: str, base: Path, origen: str) -> None:
        nonlocal total
        valor = ruta_texto.strip()
        if not valor or valor.startswith(ESQUEMAS_IGNORADOS) or es_externo(valor):
            return
        partes = urlsplit(valor)
        if not partes.path:
            return
        total += 1
        destino = unquote(partes.path)
        if destino.startswith("/"):
            candidato = WEB / destino.lstrip("/")
        else:
            candidato = base / destino
        candidato = candidato.resolve()
        try:
            candidato.relative_to(WEB.resolve())
        except ValueError:
            rotas.append(f"{origen}: sale de web/ ({valor})")
            return
        if not candidato.is_file():
            rotas.append(f"{origen}: no existe {valor}")

    for path in sorted(WEB.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        suf = path.suffix.lower()
        texto = leer(path)
        if suf == ".html":
            for tag in PATRON_TAG.finditer(texto):
                frag = tag.group(0)
                m_tag = re.match(r"<\s*([a-zA-Z0-9]+)", frag)
                nombre_tag = m_tag.group(1).lower() if m_tag else ""
                for m in PATRON_ATRIBUTO.finditer(frag):
                    attr, valor = m.group(1).lower(), m.group(2)
                    if attr in {"href", "src", "poster"}:
                        if nombre_tag == "a" and attr == "href":
                            comprobar(valor, path.parent, f"{rel}:{linea(texto, tag.start())}")
                        else:
                            comprobar(valor, path.parent, f"{rel}:{linea(texto, tag.start())}")
                    elif attr == "srcset":
                        for parte in valor.split(","):
                            comprobar(parte.strip().split(" ")[0], path.parent, f"{rel}:{linea(texto, tag.start())}")
        elif suf == ".css":
            for m in PATRON_URL_CSS.finditer(texto):
                comprobar(m.group(2), path.parent, f"{rel}:{linea(texto, m.start())}")

    if rotas:
        fallo("web/: referencias locales", "; ".join(rotas[:10]) + (" ..." if len(rotas) > 10 else ""))
    elif total == 0:
        aviso("web/: referencias locales", "no se ha encontrado ninguna referencia local")
    else:
        ok("web/: referencias locales", f"{total} referencias y todas existen")


# --------------------------------------------------------------------------
# 4. Enlaces locales de la documentacion markdown
# --------------------------------------------------------------------------
PATRON_ENLACE_MD = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^)]*[\"'])?\)")


def comprobar_markdown() -> None:
    archivos = [ROOT / "README.md", ROOT / "AGENTS.md"]
    for carpeta in ("specs", "docs", ".github"):
        if (ROOT / carpeta).is_dir():
            archivos.extend(sorted((ROOT / carpeta).rglob("*.md")))
    legacy_readme = ROOT / "legacy" / "v1-bootstrap" / "README.md"
    if legacy_readme.is_file():
        archivos.append(legacy_readme)

    total = 0
    rotos: list[str] = []
    for md in archivos:
        if not md.is_file():
            continue
        rel = md.relative_to(ROOT).as_posix()
        texto = leer(md)
        for m in PATRON_ENLACE_MD.finditer(texto):
            enlace = m.group(1).strip()
            if es_externo(enlace) or enlace.startswith(("#", "mailto:", "tel:")):
                continue
            destino = enlace.split("#", 1)[0]
            if not destino:
                continue
            total += 1
            if not (md.parent / destino).resolve().exists():
                rotos.append(f"{rel}:{linea(texto, m.start())} -> {enlace}")

    if rotos:
        fallo("markdown: enlaces locales", "; ".join(rotos[:10]) + (" ..." if len(rotos) > 10 else ""))
    else:
        ok("markdown: enlaces locales", f"{total} enlaces revisados")


# --------------------------------------------------------------------------
# 5. Secretos evidentes y .env
# --------------------------------------------------------------------------
PATRONES_SECRETO = [
    ("clave AWS", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("token GitHub", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("token GitHub fine-grained", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("clave privada", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("clave estilo OpenAI", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("token Slack", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
]
EXTENSIONES_TEXTO = {
    ".md", ".html", ".htm", ".css", ".js", ".json", ".yml", ".yaml", ".txt",
    ".py", ".ps1", ".conf", ".example", ".sh", ".sql", ".toml", ".ini",
}
NOMBRES_TEXTO = {".gitignore", ".gitattributes", ".env.example"}
DIRECTORIOS_EXCLUIDOS = {".git", "legacy", "node_modules", ".venv", "venv", "web/assets"}


def comprobar_secretos() -> None:
    hallazgos: list[str] = []
    revisados = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if any(rel == d or rel.startswith(d + "/") for d in DIRECTORIOS_EXCLUIDOS):
            continue
        if path.suffix.lower() not in EXTENSIONES_TEXTO and path.name not in NOMBRES_TEXTO:
            continue
        revisados += 1
        try:
            if path.stat().st_size > 1_000_000:
                continue
            texto = leer(path)
        except OSError:
            continue
        for nombre, patron in PATRONES_SECRETO:
            for m in patron.finditer(texto):
                hallazgos.append(f"{rel}:{linea(texto, m.start())} posible {nombre}")

    if hallazgos:
        fallo("secretos: sin hallazgos evidentes", "; ".join(hallazgos[:10]))
    else:
        ok("secretos: sin hallazgos evidentes", f"{revisados} archivos de texto revisados")

    gitignore = ROOT / ".gitignore"
    if not gitignore.is_file():
        fallo(".env: ignorado y no versionado", "no existe .gitignore")
        return
    lineas = [l.strip() for l in leer(gitignore).splitlines()]
    if ".env" not in lineas:
        fallo(".env: ignorado y no versionado", ".gitignore no contiene la linea .env")
        return

    r = ejecutar_git("ls-files", "--", ".env", ".env.*")
    if r is None:
        aviso(".env: ignorado y no versionado", ".gitignore correcto; sin git para comprobar archivos versionados")
        return
    versionados = [
        l.strip() for l in r.stdout.splitlines()
        if l.strip() and not l.strip().endswith(".env.example")
    ]
    if versionados:
        fallo(".env: ignorado y no versionado", "versionados: " + ", ".join(versionados))
    else:
        ok(".env: ignorado y no versionado", ".gitignore correcto y ningun .env en git")


# --------------------------------------------------------------------------
# 6. legacy/ sin cambios frente a dev
# --------------------------------------------------------------------------
def comprobar_legacy() -> None:
    if ejecutar_git("rev-parse", "--is-inside-work-tree") is None:
        aviso("legacy/: sin cambios frente a dev", "git no disponible; comprobar a mano")
        return
    base = None
    for candidata in ("dev", "origin/dev"):
        r = ejecutar_git("rev-parse", "--verify", "--quiet", candidata)
        if r is not None and r.returncode == 0:
            base = candidata
            break
    if base is None:
        aviso("legacy/: sin cambios frente a dev", "no existe la rama dev en local; comprobar a mano")
        return
    r = ejecutar_git("diff", "--name-only", base, "--", "legacy")
    if r is None or r.returncode != 0:
        aviso("legacy/: sin cambios frente a dev", "no se ha podido ejecutar git diff")
        return
    cambiados = [l.strip() for l in r.stdout.splitlines() if l.strip()]
    if cambiados:
        fallo("legacy/: sin cambios frente a dev", "modificados: " + ", ".join(cambiados[:10]))
    else:
        ok("legacy/: sin cambios frente a dev", f"comparado con {base}")


# --------------------------------------------------------------------------
# 7. Sintaxis de web/js/app.js (si node esta instalado)
# --------------------------------------------------------------------------
def comprobar_js() -> None:
    app_js = WEB / "js" / "app.js"
    if not app_js.is_file():
        aviso("JS: sintaxis", "no existe web/js/app.js")
        return
    node = shutil.which("node")
    if not node:
        aviso("JS: sintaxis", "node no esta instalado; ejecutar 'node --check web/js/app.js' a mano")
        return
    r = subprocess.run([node, "--check", str(app_js)], capture_output=True, text=True)
    if r.returncode == 0:
        ok("JS: sintaxis", "node --check web/js/app.js correcto")
    else:
        detalle = (r.stderr or r.stdout).strip().splitlines()[:3]
        fallo("JS: sintaxis", " | ".join(detalle) if detalle else "node --check ha fallado")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    print("== Validacion previa a la PR (Mutua SafeVita SDD) ==")
    comprobar_patrones_web()
    comprobar_recursos_externos()
    comprobar_referencias_web()
    comprobar_markdown()
    comprobar_secretos()
    comprobar_legacy()
    comprobar_js()

    for estado, titulo, detalle in resultados:
        sufijo = f" -> {detalle}" if detalle else ""
        print(f"[{estado}] {titulo}{sufijo}")

    n_ok = sum(1 for e, _, _ in resultados if e == "OK")
    n_aviso = sum(1 for e, _, _ in resultados if e == "AVISO")
    n_fallo = sum(1 for e, _, _ in resultados if e == "FALLO")
    print(f"\nResultado: {n_ok} OK, {n_aviso} avisos, {n_fallo} fallos")
    if n_fallo:
        print("Hay fallos: corrige lo indicado antes de abrir o actualizar la PR.")
        return 1
    print("Sin fallos en la validacion automatica. Recuerda completar las pruebas manuales de la PR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
