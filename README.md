# acabello-dev: CV web de Alberto Cabello

Sitio personal de CV para GitHub Pages. Bilingüe (ES/EN), modo oscuro, y PDF descargable generado automáticamente.

## Estructura

```
cv.json        ← FUENTE ÚNICA: todos los datos del CV (editar aquí)
template.html  ← plantilla (diseño, CSS, JS)
build.py       ← genera index.html y los PDF (CV de 2 páginas con maqueta propia) a partir de cv.json
index.html     ← generado (no editar a mano)
cv-es.pdf      ← generado
cv-en.pdf      ← generado
.github/workflows/build.yml  ← Action que regenera todo en cada push
```

## Antes de publicar (obligatorio)

Edita en `cv.json`:

1. `person.linkedin`: ya apunta a `linkedin.com/in/alberto-cabello`; verifica que sea tu URL pública.
   (LinkedIn → tu perfil → "Editar perfil público y URL").
2. Revisa `person.phone` y `person.email`: el sitio es público y los muestra tal cual.

## Editar el CV

Todo el contenido vive en `cv.json`. Después de editarlo:

```bash
python3 build.py          # regenera index.html
python3 build.py --pdf    # además regenera cv-es.pdf y cv-en.pdf (requiere Chrome/Chromium)
```

No edites `index.html` directamente: se sobrescribe.

## Publicar en GitHub Pages

Este repo (`acabello-dev`) sirve el sitio directamente desde la raíz:

1. En GitHub: **Settings → Pages → Source: Deploy from a branch → main / (root)**.
2. El CV queda en `https://cabello999.github.io/acabello-dev/` (las rutas son relativas).

## Automatización incluida

El workflow `.github/workflows/build.yml` se ejecuta cuando cambian `cv.json`, `template.html` o `build.py`:
regenera `index.html`, `cv-es.pdf` y `cv-en.pdf`, y hace commit de vuelta al repo. Solo editas el JSON y haces push.

## Notas

- Sin npm, sin framework: un solo HTML estático con los datos incrustados.
- El botón "Descargar PDF" sirve `cv-es.pdf` o `cv-en.pdf` según el idioma activo.
- El idioma y el tema se recuerdan en el navegador (localStorage) y se pueden forzar con `?lang=en&theme=dark`.
