#!/usr/bin/env python3
"""Genera index.html a partir de cv.json + template.html.

Uso:
    python3 build.py            # genera index.html
    python3 build.py --pdf      # además genera cv-es.pdf y cv-en.pdf (requiere Chrome/Chromium)

El sitio es 100% estático: cv.json se incrusta en el HTML, no hay fetch ni build de npm.
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent


def build() -> Path:
    cv = json.loads((ROOT / "cv.json").read_text(encoding="utf-8"))
    template = (ROOT / "template.html").read_text(encoding="utf-8")

    cv_json = json.dumps(cv, ensure_ascii=False, separators=(",", ":"))
    # Proteger contra cierre accidental de <script> dentro de los datos
    cv_json = cv_json.replace("</", "<\\/")

    html = template.replace("{{CV_JSON}}", cv_json)
    html = html.replace("{{VERSION}}", cv.get("version", ""))
    html = html.replace("{{BUILD_DATE}}", date.today().isoformat())
    title = f"CV — {cv['person']['name']} · {cv['role']['es']}"
    html = html.replace("{{TITLE}}", title)
    html = html.replace("{{DESCRIPTION}}", cv["summary"]["es"][:160])

    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"OK  {out.name}  ({len(html)/1024:.1f} KB, cv.json incrustado)")
    return out


def find_chrome() -> str:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        try:
            subprocess.run([name, "--version"], capture_output=True, check=True)
            return name
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue
    sys.exit("No se encontró Chrome/Chromium para generar el PDF.")


def pdf(index: Path) -> None:
    chrome = find_chrome()
    for lang in ("es", "en"):
        out = ROOT / f"cv-{lang}.pdf"
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--no-pdf-header-footer", "--virtual-time-budget=8000",
            f"--print-to-pdf={out}",
            f"file://{index}?lang={lang}&theme=light",
        ], check=True, capture_output=True)
        print(f"OK  {out.name}  ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    index = build()
    if "--pdf" in sys.argv:
        pdf(index)
