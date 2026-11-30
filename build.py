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


PRINT_CSS = """
@page{size:A4;margin:10mm 12mm}
*{box-sizing:border-box}
body{margin:0;font:8.6pt/1.38 'Source Serif 4',Georgia,serif;color:#2f2b25}
h1,h2,h3,.name,.role-line{font-family:'Archivo',system-ui,sans-serif}
.head{display:flex;justify-content:space-between;align-items:flex-end;gap:12pt;border-bottom:1.5pt solid #2a251f;padding-bottom:5pt}
h1{font-size:19pt;line-height:1.05;margin:0;letter-spacing:-.02em;font-weight:800;color:#1f1b16}
.role{font-family:'Archivo',sans-serif;font-weight:600;font-size:10pt;color:#b33000;margin-top:2pt}
.contact{font-size:8pt;text-align:right;line-height:1.5}
.contact b{font-family:'Archivo',sans-serif;font-weight:600}
h2{font-size:9.5pt;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#1f1b16;border-bottom:.6pt solid #bdb4a5;margin:9pt 0 4pt;padding-bottom:1.5pt;break-after:avoid}
p{margin:0}
.summary{margin-top:6pt}
.sk{display:grid;grid-template-columns:62pt 1fr;gap:1pt 8pt}
.sk b,.emp b.n{font-family:'Archivo',sans-serif;font-weight:700;color:#1f1b16}
.sk i{font-style:normal;color:#6b6254;font-size:7.6pt}
.emp{margin-top:6pt;break-inside:avoid-page}
.emp-h{display:flex;justify-content:space-between;gap:10pt;align-items:baseline;break-after:avoid}
.emp-h .n{font-size:9.6pt}
.emp-h .r{font-family:'Archivo',sans-serif;font-weight:600;color:#b33000;font-size:8pt}
.emp-h .d{font-size:8pt;color:#6b6254;white-space:nowrap}
.emp .sum{font-style:italic;color:#4a443a;margin:1pt 0 2pt}
ul{margin:1.5pt 0 0;padding-left:10pt}
li{margin:0 0 1.8pt;break-inside:avoid}
li b{font-family:'Archivo',sans-serif;font-weight:700;color:#1f1b16}
li .t{color:#6b6254;font-size:7.6pt}
li .w{color:#6b6254;font-size:7.6pt}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 16pt}
.edu b{font-family:'Archivo',sans-serif;font-weight:700}
.small{font-size:8pt;color:#4a443a}
"""


def first_sentence(text: str, cap: int = 200) -> str:
    text = text.strip()
    m = re.search(r"(?<=[a-záéíóúñ0-9\)])\.(\s|$)", text)
    out = text[: m.start() + 1] if m else text
    if len(out) > cap:
        out = out[:cap].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return out


def sentences_upto(text: str, cap: int = 330) -> str:
    parts = re.split(r"(?<=[a-záéíóúñ0-9\)])\.\s+", text.strip())
    out = ""
    for part in parts:
        cand = (out + " " + part.rstrip(".") + ".").strip()
        if out and len(cand) > cap:
            break
        out = cand
    return out


def render_print(cv: dict, lang: str) -> str:
    from html import escape as e

    def L(o):
        return (o.get(lang) or o.get("es")) if isinstance(o, dict) else o

    now = "hoy" if lang == "es" else "present"
    p = cv["person"]
    ui = cv["ui"][lang]

    def when(ranges, end):
        return ", ".join(
            f"{a}–{now}" if b == end else (str(a) if a == b else f"{a}–{b}") for a, b in ranges
        )

    sk = cv["skills"]
    skills = "".join(
        f"<b>{e(L(g['name']))}</b><div>"
        + " · ".join(f"{e(L(it['label']))} <i>{when(it['ranges'], sk['end'])}</i>" for it in g["items"])
        + "</div>"
        for g in sk["groups"]
    )

    def ckey(pr):
        c = pr["company"]
        return c["es"] if isinstance(c, dict) else c

    overview_title = "Desarrollo full stack de aplicaciones internas"
    emps = ""
    for em in cv["employers"]:
        projs = [x for x in cv["projects"] if ckey(x) == em["key"]]
        overview = next((x for x in projs if x["title"]["es"] == overview_title), None)
        projs = [x for x in projs if x is not overview]
        items = ""
        for x in projs:
            techs = ", ".join(x["technologies"][:6])
            items += (
                f"<li><b>{e(L(x['title']))}</b> "
                f"<span class='w'>({e(L(x['period']))})</span>. "
                f"{e(first_sentence(L(x['description'])))} "
                + (f"{e(sentences_upto(L(x['details']), 330))} " if x.get("featured") else "")
                + f"<span class='t'>{e(techs)}</span></li>"
            )
        name = L(em["key"]) if isinstance(em["key"], dict) else em["key"]
        if em["key"] == "Otros proyectos":
            name = "Otros proyectos" if lang == "es" else "Other projects"
        emps += (
            "<div class='emp'><div class='emp-h'>"
            f"<span><b class='n'>{e(name)}</b> <span class='r'>· {e(L(em['role']))}</span></span>"
            f"<span class='d'>{e(L(em['period']))}</span></div>"
            + (f"<p class='sum'>{e(L(overview['description']))}</p>" if overview else "")
            + f"<ul>{items}</ul></div>"
        )

    edu = "".join(
        f"<p class='edu'><b>{e(L(x['degree']))}</b> · {e(x['school'])} · {e(x['period'])}</p>"
        for x in cv["education"]
    )
    courses = " · ".join(e(L(c)) for c in cv["courses"])
    lab = cv["homelab"]
    specs = {s["key"]: L(s["value"]) for s in lab["specs"]}
    labline = " · ".join(e(x) for x in (specs["Hypervisor"].split(" · ")[0], specs["Kubernetes"], "Oracle Cloud", "Tailscale"))
    contact = (
        f"{e(p['email'])}<br>{e(p['phone'])} · WhatsApp<br>"
        f"{e(p['linkedin'].replace('https://www.', ''))}<br>{e(p['github'].replace('https://', ''))}<br>{e(L(p['location']))}"
    )
    labels = {
        "es": ("Perfil", "Habilidades técnicas", "Experiencia profesional", "Educación", "Cursos", "Laboratorio personal"),
        "en": ("Profile", "Technical skills", "Professional experience", "Education", "Courses", "Personal lab"),
    }[lang]
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<title>CV — {e(p['name'])}</title>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet">
<style>{PRINT_CSS}</style></head><body>
<div class="head"><div><h1>{e(p['name'])}</h1><div class="role">{e(L(cv['role']))}</div></div><div class="contact">{contact}</div></div>
<h2>{labels[0]}</h2><p class="summary">{e(L(cv['summary']))}</p>
<h2>{labels[1]}</h2><div class="sk">{skills}</div>
<h2>{labels[2]}</h2>{emps}
<h2>{labels[3]}</h2>{edu}<p class="small"><b>{labels[4]}:</b> {courses}</p>
<h2>{labels[5]}</h2><p class="small">{labline}</p>
</body></html>"""


def pdf(index: Path) -> None:
    import tempfile

    chrome = find_chrome()
    cv = json.loads((ROOT / "cv.json").read_text(encoding="utf-8"))
    for lang in ("es", "en"):
        out = ROOT / f"cv-{lang}.pdf"
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / f"cv-{lang}.html"
            page.write_text(render_print(cv, lang), encoding="utf-8")
            subprocess.run([
                chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--no-pdf-header-footer", "--virtual-time-budget=8000",
                f"--print-to-pdf={out}", f"file://{page}",
            ], check=True, capture_output=True)
        print(f"OK  {out.name}  ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    index = build()
    if "--pdf" in sys.argv:
        pdf(index)
