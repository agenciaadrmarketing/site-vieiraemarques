#!/usr/bin/env python3
"""Gera as páginas de homologação a partir do HTML AO VIVO, trocando só a hero.

Uso: python3 -I build_previews.py <dir_live> <dir_saida>
- Mantém intactos: head (title, description, canonical, og, JSON-LD), header, footer e todas as seções.
- Única mudança no head: robots -> noindex,nofollow + CSS da hero + preload do retrato.
- A hero original fica guardada em <template data-hero-original> (alternância ?hero=original).
"""
import json, re, sys, html, os

LIVE, OUT = sys.argv[1], sys.argv[2]
A = "/previa-heroes/assets/cinematic-heroes/vm"
VER = "20261210a"

PAGES = json.load(open(os.path.join(os.path.dirname(__file__), "heroes.config.json")))

def pic(sub, name, widths, alt, cls, sizes, eager=False, hi=False):
    """<picture> com AVIF + WebP e larguras reais dos arquivos."""
    av = ", ".join(f"{A}/{sub}/{name}-{w}.avif {w}w" for w in widths)
    wb = ", ".join(f"{A}/{sub}/{name}-{w}.webp {w}w" for w in widths)
    w = widths[-1]
    attrs = 'loading="eager" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    if hi: attrs += ' fetchpriority="high"'
    return (f'<picture><source type="image/avif" srcset="{av}" sizes="{sizes}">'
            f'<img class="{cls}" src="{A}/{sub}/{name}-{w}.webp" srcset="{wb}" sizes="{sizes}" alt="{html.escape(alt)}" {attrs}></picture>')

def stage(c):
    parts = ['<div class="cine__stage" aria-hidden="true">',
             '<div class="cine__layer cine__bg"></div>',
             '<div class="cine__layer cine__light"></div>']
    if c.get("arch"):
        a = c["arch"]
        parts.append(f'<div class="cine__layer cine__arch">{pic("architecture", a["name"], a["widths"], "", "cine__arch-img", "100vw", eager=True)}</div>')
    if c.get("frame"):
        parts.append(f'<div class="cine__layer cine__frame"><span></span></div>')
    s = c["sculpture"]
    parts.append(f'<div class="cine__layer cine__sculpt">{pic("sculptures", s["name"], s["widths"], "", "cine__sculpt-img", s.get("sizes","(max-width: 1199px) 60vw, 34vw"), eager=True)}</div>')
    parts.append(f'<div class="cine__layer cine__type"><p class="cine__word">{html.escape(c["word"])}</p></div>')
    p = c["portrait"]
    parts.append(f'<div class="cine__layer cine__portrait">{pic("portraits", p["name"], p["widths"], "", "cine__portrait-img", p.get("sizes","(max-width: 1199px) 80vw, 40vw"), eager=True, hi=True)}</div>')
    parts += ['<div class="cine__layer cine__fg"></div>',
              '<div class="cine__layer cine__grain"></div>',
              '<div class="cine__layer cine__vignette"></div>',
              '</div>']
    return "".join(parts)

def ident(c, extra_cls=""):
    i = c["lawyer"]
    return (f'<p class="cine__id{extra_cls}"><strong>{html.escape(i["name"])}</strong>'
            f'<span>{html.escape(i["role"])}</span><span>{html.escape(i["areas"])}</span>'
            f'<a href="{i["profile"]}">Ver perfil</a></p>')

def build(c):
    src = open(os.path.join(LIVE, c["live"])).read()
    m = re.search(r'<section class="lp-hero[^"]*"[^>]*>.*?</section>', src, re.S)
    assert m, "hero não encontrada"
    orig = m.group(0)
    new = orig
    # classe e atributos: mantém lp-hero (CTA fixo do site e estilos de breadcrumb), troca a variante
    new = re.sub(r'^<section class="lp-hero[^"]*"',
                 f'<section class="lp-hero lp-hero--cine on-dark" data-cine-hero data-comp="{c["comp"]}" data-page="{c["key"]}" '
                 f'data-cine-config=\'{json.dumps({"parallax": c.get("parallax", {}), "simple": c.get("simple", False)})}\' style="{c.get("style","")}"', new, count=1)
    # remove mídia/véu originais e insere o palco em camadas
    new = re.sub(r'\s*<div class="lp-hero__media".*?</div>\s*<div class="lp-hero__veil"[^>]*></div>', "\n  " + stage(c), new, count=1, flags=re.S)
    # identificação profissional: desktop (absoluta) e mobile (abaixo do conteúdo)
    new = new.replace('<div class="lp-hero__grid', ident(c) + '\n    <div class="lp-hero__grid', 1)
    new = re.sub(r'(<ul class="lp-hero__note">.*?</ul>)', lambda mm: mm.group(1) + ident(c, " cine__id--m"), new, count=1, flags=re.S)
    assert new.count('id="page-titulo"') == 1
    out = src.replace(orig, new + "\n<template data-hero-original>\n" + orig + "\n</template>", 1)

    # head: robots, preload do retrato, CSS; tira o preload da foto antiga (continua no template)
    out = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', out, count=1)
    if 'name="robots"' not in out:
        out = out.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
    out = re.sub(r'<link rel="preload" as="image"[^>]*>\s*', "", out)
    p = c["portrait"]
    pre = (f'<link rel="preload" as="image" type="image/avif" fetchpriority="high" '
           f'imagesrcset="{", ".join(f"{A}/portraits/{p["name"]}-{w}.avif {w}w" for w in p["widths"])}" '
           f'imagesizes="{p.get("sizes","(max-width: 1199px) 80vw, 40vw")}">\n'
           f'<link rel="preload" as="image" type="image/avif" imagesrcset="{A}/architecture/{c["arch"]["name"]}-{c["arch"]["widths"][0]}.avif {c["arch"]["widths"][0]}w, {A}/architecture/{c["arch"]["name"]}-{c["arch"]["widths"][1]}.avif {c["arch"]["widths"][1]}w" imagesizes="100vw">\n'
           f'<link rel="preload" href="{A}/fonts/cormorant-garamond-500-normal-sub.woff2" as="font" type="font/woff2" crossorigin>\n'
           f'<link rel="stylesheet" href="{A}/cine-hero.css?v={VER}">\n'
           '<script>(function(){try{if(!matchMedia("(prefers-reduced-motion: reduce)").matches&&!/[?&]hero=original/.test(location.search))'
           'document.documentElement.classList.add("cine-pre")}catch(e){}})()</script>\n')
    out = out.replace("</head>", pre + "</head>", 1)
    js = f'<script src="{A}/js/cine-hero.js?v={VER}" async></script>\n'
    out = out.replace("</body>", js + "</body>", 1)
    dst = os.path.join(OUT, c["out"])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w").write(out)
    print("ok", c["key"], dst, len(out))

for c in PAGES:
    build(c)
