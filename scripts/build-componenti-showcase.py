#!/usr/bin/env python3
"""
Genera il pacchetto statico "solo componenti" da distribuire a terzi
(vetrina dei componenti + esempi, senza docs complete, senza repo).

Prerequisiti:
  1. branch 3.x (o il branch di riferimento) con assets buildati:
       npm run build
  2. documentazione buildata:
       JEKYLL_ENV=production bundle exec jekyll build --config _config.yml

Uso:
  python3 scripts/build-componenti-showcase.py
  # oppure: python3 scripts/build-componenti-showcase.py /percorso/output

Output: cartella cnr-componenti/ + cnr-componenti.zip pronti da zippare/spedire.
Le pagine vanno servite via HTTP (path assoluti + sprite SVG esterno).
"""
import glob
import html as h
import os
import re
import shutil
import sys

SRC = "_site"
OUT = sys.argv[1] if len(sys.argv) > 1 else "cnr-componenti"
# componenti da escludere dalla vetrina
EXCLUDE = ("card-old",)

NAV = """<nav class="navbar navbar-dark" style="background:#002f5f"><div class="container">
<a class="navbar-brand" href="/">Design System CNR — Componenti</a>
<a class="text-white" href="/">« Tutti i componenti</a></div></nav>"""

TEMPLATE = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Componenti Design System CNR</title>
<link rel="stylesheet" href="/dist/css/bootstrap-italia.min.css">
<link rel="stylesheet" href="/docs-assets/docs.min.css">
</head>
<body>
NAV
<div class="container my-4">{content}</div>
<script src="/dist/js/bootstrap-italia.bundle.min.js"></script>
<script src="/docs-assets/docs.min.js"></script>
</body>
</html>
""".replace("NAV", NAV)


def extract(relpath):
    html = open(f"{SRC}/{relpath}index.html").read()
    main = re.search(r"<main[^>]*>(.*?)</main>", html, re.S).group(1)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", main, re.S)
    title = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else relpath
    # niente breadcrumb verso la docs completa
    main = re.sub(
        r'<nav[^>]*class="[^"]*breadcrumb[^"]*"[^>]*>.*?</nav>',
        "", main, flags=re.S)
    # neutralizza i link alle sezioni escluse (mantieni il testo)
    main = re.sub(
        r'<a([^>]*href="/docs/(?!componenti)[^"]*"[^>]*)>(.*?)</a>',
        r'<span class="text-muted">\2</span>', main, flags=re.S)
    main = re.sub(
        r'<a([^>]*href="/docs/esempi/[^"]*"[^>]*)>(.*?)</a>',
        r"<span>\2</span>", main, flags=re.S)
    # link interni alla sezione componenti -> percorsi vetrina
    main = main.replace('href="/docs/componenti/', 'href="/componenti/')
    return title, main


def main():
    componenti = sorted(
        os.path.basename(os.path.dirname(p))
        for p in glob.glob(f"{SRC}/docs/componenti/*/index.html")
        if os.path.basename(os.path.dirname(p)) not in EXCLUDE)
    pages = [(c, f"docs/componenti/{c}/") for c in componenti]
    pages.append(("icone", "docs/utilities/icone/"))

    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)

    titles = {}
    for slug, rel in pages:
        title, body = extract(rel)
        titles[slug] = title
        os.makedirs(f"{OUT}/componenti/{slug}", exist_ok=True)
        open(f"{OUT}/componenti/{slug}/index.html", "w").write(
            TEMPLATE.format(title=h.escape(title), content=body))

    # esempi: pagine dimostrative complete
    shutil.copytree(f"{SRC}/docs/esempi", f"{OUT}/esempi")
    for f in glob.glob(f"{OUT}/esempi/**/*.html", recursive=True):
        s = open(f).read()
        t = s.replace('href="/docs/esempi/', 'href="/esempi/')
        if t != s:
            open(f, "w").write(t)

    # asset
    shutil.copytree("dist", f"{OUT}/dist")
    os.makedirs(f"{OUT}/docs-assets", exist_ok=True)
    shutil.copy("docs/assets/dist/css/docs.min.css",
                f"{OUT}/docs-assets/docs.min.css")
    shutil.copy("docs/assets/dist/js/docs.min.js",
                f"{OUT}/docs-assets/docs.min.js")
    os.makedirs(f"{OUT}/docs/assets/dist/css", exist_ok=True)
    os.makedirs(f"{OUT}/docs/assets/dist/js", exist_ok=True)
    shutil.copy("docs/assets/dist/css/docs.min.css",
                f"{OUT}/docs/assets/dist/css/docs.min.css")
    shutil.copy("docs/assets/dist/js/docs.min.js",
                f"{OUT}/docs/assets/dist/js/docs.min.js")
    shutil.copytree(f"{SRC}/docs/assets/img", f"{OUT}/docs/assets/img")

    # indice esempi
    esempi = sorted(
        os.path.basename(os.path.dirname(p))
        for p in glob.glob(f"{OUT}/esempi/*/index.html")
        if os.path.dirname(p) != f"{OUT}/esempi")
    sub = [os.path.relpath(p, OUT).replace("/index.html", "")
           for p in glob.glob(f"{OUT}/esempi/*/*/index.html")]
    links = [
        f'<li class="list-group-item"><a href="/esempi/{e}/">'
        f'{e.replace("-", " ").title()}</a></li>' for e in esempi]
    links += [
        f'<li class="list-group-item"><a href="/{e}/">'
        f'{" ".join(e.split("/")[1:]).replace("-", " ").title()}</a></li>'
        for e in sub]
    open(f"{OUT}/esempi/index.html", "w").write(f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Esempi · Design System CNR</title>
<link rel="stylesheet" href="/dist/css/bootstrap-italia.min.css"></head><body>
{NAV}
<div class="container my-4"><h1>Esempi</h1>
<p class="lead">Pagine di esempio complete, costruite con i componenti del
design system.</p>
<ul class="list-group">{''.join(links)}</ul></div></body></html>""")

    # home
    cards = "\n".join(
        f'<div class="col-md-4 mb-3">'
        f'<a class="card card-teaser rounded p-3 d-block" '
        f'href="/componenti/{s}/">'
        f'<div class="card-body"><h3 class="h5">{h.escape(t)}</h3></div>'
        f"</a></div>" for s, t in titles.items())
    open(f"{OUT}/index.html", "w").write(f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Componenti · Design System CNR</title>
<link rel="stylesheet" href="/dist/css/bootstrap-italia.min.css">
<style>.card-teaser:hover{{background:#f2f7fe}}</style></head><body>
<nav class="navbar navbar-dark" style="background:#002f5f">
<div class="container"><span class="navbar-brand">
Design System CNR — Componenti</span></div></nav>
<div class="container my-4">
<h1>Componenti</h1>
<p class="lead">Catalogo dei componenti del design system CNR. Ogni pagina
mostra le varianti con il codice HTML pronto da copiare.</p>
<p>Per usare i componenti includete nel progetto:
<code>dist/css/bootstrap-italia.min.css</code>,
<code>dist/js/bootstrap-italia.bundle.min.js</code>, i font in
<code>dist/fonts/</code> e lo sprite icone
<code>dist/svg/sprites.svg</code> (uso:
<code>&lt;svg class="icon"&gt;&lt;use href="/dist/svg/sprites.svg#it-nome"&gt;
&lt;/use&gt;&lt;/svg&gt;</code>).</p>
<div class="row mt-4">{cards}</div>
<h2 class="mt-5">Esempi completi</h2>
<p>Pagine dimostrative che combinano i componenti:
<a href="/esempi/">vedi gli esempi &raquo;</a></p>
</div></body></html>""")

    print(f"OK: {OUT} — {len(pages)} componenti, {len(links)} esempi")
    print("Servire via HTTP (es. python3 -m http.server 8080 dentro la "
          "cartella): i path assoluti e lo sprite SVG non funzionano da "
          "file://")


if __name__ == "__main__":
    main()
