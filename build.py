#!/usr/bin/env python3
"""Build the Genova site: src/ → public/*.html

Each page in src/pages/ holds only its own <main> content plus a small front-matter
block. The shared components (head, header, footer, CTA band, enquiry pop-up) live
once in src/partials/ and are stitched in here, so they are identical on every page.

Template syntax
  {{root}}                     relative path to the site root ("" or "../")
  {{name}}                     a front-matter value or partial argument
  {{> partial key="value"}}    include src/partials/partial.html with arguments
  {{#key}} ... {{/key}}        keep the block only if `key` is set
  {{catalog_grid}} etc.        the product catalogue, made from src/data/products.json
                               (see catalog() below)

Usage:  python3 build.py        (standard library only; no install needed)
"""
import hashlib
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "public"
ORIGIN = "https://www.genovaltd.com"  # canonical origin (owner-confirmed domain)


def clean_url(rel):
    """Public URL of a page, as the host serves it: no index.html, no .html (about.html → /about)."""
    path = re.sub(r"(^|/)index\.html$", r"\1", rel)
    return f"{ORIGIN}/{path[:-5] if path.endswith('.html') else path}"
NAV = ["home", "about", "products"]

INCLUDE = re.compile(r"\{\{>\s*([\w-]+)((?:\s+[\w-]+=\"[^\"]*\")*)\s*\}\}")
ARG = re.compile(r"([\w-]+)=\"([^\"]*)\"")
BLOCK = re.compile(r"\{\{#([\w-]+)\}\}(.*?)\{\{/\1\}\}", re.S)
VAR = re.compile(r"\{\{\s*([\w-]+)\s*\}\}")


def front_matter(text):
    meta, body = {}, text
    if text.startswith("---\n"):
        head, body = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            if line.strip():
                key, value = line.split(":", 1)
                meta[key.strip()] = value.strip()
    return meta, body


def render(text, ctx, depth=0):
    if depth > 8:
        raise RecursionError("partials nested too deeply")

    def include(m):
        part = (SRC / "partials" / f"{m.group(1)}.html").read_text()
        return render(part, {**ctx, **dict(ARG.findall(m.group(2)))}, depth + 1)

    text = INCLUDE.sub(include, text)
    text = BLOCK.sub(lambda m: m.group(2) if ctx.get(m.group(1)) else "", text)
    return VAR.sub(lambda m: str(ctx[m.group(1)]) if m.group(1) in ctx else m.group(0), text)


def catalog():
    """Catalogue pieces for the Products and Home pages, from src/data/products.json.

    Products are listed featured first (by rank), then by category in data order;
    main.js shows them a page at a time and filters by category.
    """
    data = json.loads((SRC / "data" / "products.json").read_text())
    cats = {c["id"]: c for c in data["categories"]}
    order = list(cats)
    items = sorted(data["products"], key=lambda p: (
        p["featured"] or 999, order.index(p["category"])))
    esc = html.escape
    count = {c: sum(p["category"] == c for p in items) for c in cats}

    cards = []
    for p in items:
        meta = " &middot; ".join(esc(x) for x in (p["material"], p["size"]) if x)
        cards.append(
            f'          <li class="product" data-category="{p["category"]}">\n'
            f'            <img class="product__img" src="assets/images/{p["image"]}" alt="{esc(p["name"])}" '
            f'width="640" height="800" loading="lazy" decoding="async">\n'
            f'            <div class="product__body"><p class="product__code">{p["code"]}</p>'
            f'<h3 class="product__name">{esc(p["name"])}</h3><p class="product__meta">{meta}</p></div>\n'
            f'          </li>')
    chips = [f'<li><button class="chip" type="button" id="c-all" data-filter="all" aria-pressed="true">'
             f'All <span class="chip__count">{len(items)}</span></button></li>']
    chips += [f'<li><button class="chip" type="button" id="c-{c}" data-filter="{c}" aria-pressed="false">'
              f'{esc(cats[c].get("short", cats[c]["name"]))} <span class="chip__count">{count[c]}</span></button></li>' for c in cats]
    return {
        "catalog_grid": "\n".join(cards).lstrip(),
        "catalog_chips": "\n              ".join(chips),
        "catalog_total": str(len(items)),
        "catalog_categories": str(len(cats)),
        **{f"count_{c.replace('-', '_')}": str(n) for c, n in count.items()},
    }


def build():
    layout = (SRC / "layout.html").read_text()
    # Cache-busting: a hash of all CSS/JS, appended as ?v=… so browsers fetch
    # fresh files after every change instead of reusing stale cached ones.
    digest = hashlib.sha1()
    for f in sorted((OUT / "assets").rglob("*")):
        if f.suffix in (".css", ".js"):
            digest.update(f.read_bytes())
    version = digest.hexdigest()[:8]
    pages, errors = [], []
    shared = catalog()
    for src in sorted((SRC / "pages").rglob("*.html")):
        rel = src.relative_to(SRC / "pages").as_posix()
        meta, body = front_matter(src.read_text())
        root = meta.get("root", "../" * rel.count("/"))
        css = ["fonts", "tokens", "base", "components", "layout"] + \
              [c.strip() for c in meta.get("css", "").split(",") if c.strip()]
        ctx = {
            **shared,
            **meta,
            "root": root,
            "v": version,
            "styles": "\n".join(f'  <link rel="stylesheet" href="{root}assets/css/{c}.css?v={version}">' for c in css),
            "canonical": clean_url(rel),
            "origin": ORIGIN,
        }
        for key in NAV:  # aria-current on the active nav item
            ctx[f"current_{key}"] = ' aria-current="page"' if meta.get("nav") == key else ""
        ctx["content"] = render(body, ctx).strip("\n")
        html = render(layout, ctx)
        left = sorted(set(re.findall(r"\{\{[^}]*\}\}", html)))
        if left:
            errors.append(f"{rel}: unresolved {left}")
        out = OUT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html)
        pages.append((rel, meta))
        print(f"  {rel:28} {len(html) // 1024:>3} KB")

    urls = [rel for rel, meta in pages if not meta.get("noindex")]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{clean_url(u)}</loc></url>\n" for u in urls)
        + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n")

    if errors:
        sys.exit("Build failed:\n  " + "\n  ".join(errors))
    print(f"Built {len(pages)} pages → public/")


if __name__ == "__main__":
    build()
