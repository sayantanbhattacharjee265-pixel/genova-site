#!/usr/bin/env python3
"""UI consistency audit for the Genova site.

Checks, on every page at desktop / tablet / phone widths:
  1. Components   header, footer and enquiry pop-up are identical on every page
                  (only the active nav item and relative path prefix may differ), and every
                  header item sits at exactly the same position on every page.
  2. Spacing src  every margin / padding / gap in the CSS uses a token (--sp-* or a
                  rhythm role), never a raw px value.
  3. Spacing      every rendered padding and gap sits on the 8pt grid
                  (multiples of 4 up to 16px, multiples of 8 above).
  4. Radius       every corner is 0, 4, 8, 16, pill or circle, and nested surfaces
                  follow the concentric rule: inner = outer − inset.
  5. Sizes        buttons, inputs, chips, pills and badges are 32, 40 or 48px tall.

Run (needs a local server on :8000 and `pip install playwright`):
  cd public && python3 -m http.server 8000 &
  python3 tools/ui_audit.py
"""
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/"
CSS_DIR = pathlib.Path(__file__).resolve().parent.parent / "public" / "assets" / "css"
PAGES = ["index.html", "about.html", "products.html", "404.html"]
VIEWPORTS = [(1440, 900, "desktop"), (900, 1000, "tablet"), (390, 844, "phone")]

failures = []


def fail(msg):
    failures.append(msg)


# ---------- 2. Spacing in source ----------
SPACING_PROP = re.compile(r"^\s*(margin|padding|gap|row-gap|column-gap)(-[a-z-]+)?\s*:\s*([^;]+);", re.M)
for css in sorted(CSS_DIR.rglob("*.css")):
    if css.name == "fonts.css":
        continue
    text = re.sub(r"/\*.*?\*/", "", css.read_text(), flags=re.S)
    for rule in re.finditer(r"([^{}]+)\{([^{}]*)\}", text):
        selector, body = rule.group(1).strip(), rule.group(2)
        for prop in SPACING_PROP.finditer(body.replace("; ", ";\n")):
            value = prop.group(3).strip()
            # strip allowed tokens; whatever px is left is a raw value
            rest = re.sub(r"var\(--[\w-]+\)|calc\([^)]*\)|\bauto\b|\b0\b|!important", "", value)
            if re.search(r"\d", rest) and not (selector in (".skip-link", ".hp-field")):
                fail(f"[src] {css.relative_to(CSS_DIR)} `{selector}` {prop.group(1)}{prop.group(2) or ''}: {value}")

ON_GRID = "v => v === 0 || (v <= 16 ? v % 4 === 0 : v % 8 === 0)"

AUDIT_JS = """
() => {
  const onGrid = __ON_GRID__;
  const px = s => parseFloat(s) || 0;
  const out = { spacing: [], radius: [], sizes: [] };
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (el.classList.length ? '.' + [...el.classList].slice(0, 2).join('.') : '');
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const all = [...document.querySelectorAll('body *')].filter(el => !el.closest('svg') && visible(el) &&
    !el.closest('.hp-field, .visually-hidden, .skip-link'));

  for (const el of all) {
    const cs = getComputedStyle(el);
    // 3. rendered padding + gap (margins are token-checked in source; auto margins render arbitrary px)
    for (const p of ['paddingTop','paddingRight','paddingBottom','paddingLeft','rowGap','columnGap']) {
      const v = cs[p] === 'normal' ? 0 : Math.round(px(cs[p]) * 100) / 100;
      if (!onGrid(v)) out.spacing.push(`${name(el)} ${p}=${v}`);
    }
    // 4. radius scale
    const corners = ['borderTopLeftRadius','borderTopRightRadius','borderBottomRightRadius','borderBottomLeftRadius'];
    const r = el.getBoundingClientRect();
    for (const c of corners) {
      const raw = cs[c]; const v = px(raw);
      const pill = raw.includes('%') || v >= Math.min(r.width, r.height) / 2;
      if (v && !pill && ![4, 8, 16].includes(v)) out.radius.push(`${name(el)} ${c}=${raw}`);
    }
    // 4b. concentric rule: compare with nearest rounded, visible ancestor surface
    const rad = px(cs.borderTopLeftRadius) || px(cs.borderTopRightRadius) || px(cs.borderBottomLeftRadius);
    const isPill = cs.borderTopLeftRadius.includes('%') || rad >= Math.min(r.width, r.height) / 2;
    if (rad && !isPill) {
      let a = el.parentElement;
      while (a && a !== document.body) {
        const acs = getComputedStyle(a);
        const ar = px(acs.borderTopLeftRadius) || px(acs.borderBottomLeftRadius);
        const surface = acs.backgroundColor !== 'rgba(0, 0, 0, 0)' || acs.boxShadow !== 'none' ||
          px(acs.borderTopWidth) > 0 || acs.overflow !== 'visible';
        if (ar && surface) {
          const ab = a.getBoundingClientRect();
          const ix = Math.round(Math.min(r.left - ab.left, ab.right - r.right));
          const iy = Math.round(Math.min(r.top - ab.top, ab.bottom - r.bottom));
          const inset = Math.max(ix, iy);
          if (ix < ar && iy < ar) {
            const want = Math.max(ar - inset, 0);
            if (Math.abs(rad - want) > 1) out.radius.push(`nested ${name(el)} r=${rad} inside ${name(a)} r=${ar}, inset ${inset} → want ${want}`);
          } else if (rad > ar) {
            out.radius.push(`nested ${name(el)} r=${rad} larger than parent ${name(a)} r=${ar}`);
          }
          break;
        }
        a = a.parentElement;
      }
    }
  }
  // 5. control sizes
  for (const el of document.querySelectorAll('.btn, .chip, .pill, .badge, .site-nav__toggle, input.field__control, select.field__control')) {
    if (!visible(el)) continue;
    const h = Math.round(el.getBoundingClientRect().height);
    if (![32, 40, 48].includes(h)) out.sizes.push(`${name(el)} height=${h}`);
  }
  return out;
}
""".replace("__ON_GRID__", ON_GRID)

COMPONENT_JS = """
() => ['.site-header', '.site-footer', '#enquiry-dialog'].map(sel => {
  const el = document.querySelector(sel);
  if (!el) return null;
  return el.outerHTML
    .replace(/ aria-current="page"/g, '')
    .replace(/(href|src)="(\\.\\.\\/|\\/)/g, '$1="');
})
"""

NAV_BOXES_JS = """
() => [...document.querySelectorAll('.site-nav__brand, .site-nav__link, .site-nav__actions > *')]
  .filter(el => el.getBoundingClientRect().width > 0)
  .map(el => { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width)]; })
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    reference = None
    for w, h, tag in VIEWPORTS:
        page = browser.new_page(viewport={"width": w, "height": h})
        for path in PAGES:
            page.goto(BASE + path, wait_until="networkidle")
            # 1. components identical (checked once, at desktop)
            if tag == "desktop":
                comps = page.evaluate(COMPONENT_JS)
                if reference is None:
                    reference = (path, comps)
                for label, got, want in zip(["header", "footer", "enquiry pop-up"], comps, reference[1]):
                    if got is None:
                        fail(f"[component] {path}: {label} missing")
                    elif got != want:
                        fail(f"[component] {path}: {label} differs from {reference[0]}")
            # 1b. header layout identical: logo, nav links and button at the same place on every page
            boxes = page.evaluate(NAV_BOXES_JS)
            if path == PAGES[0]:
                nav_ref = boxes
            elif boxes != nav_ref:
                fail(f"[component] {tag} {path}: header items move compared with {PAGES[0]} ({boxes} vs {nav_ref})")
            res = page.evaluate(AUDIT_JS)
            for kind in ("spacing", "radius", "sizes"):
                for item in sorted(set(res[kind])):
                    fail(f"[{kind}] {tag} {path}: {item}")
        # the pop-up, opened
        page.goto(BASE + "index.html#enquire")
        page.wait_for_timeout(400)
        res = page.evaluate(AUDIT_JS)
        for kind in ("spacing", "radius", "sizes"):
            for item in sorted(set(i for i in res[kind] if "enquiry" in i or "field" in i or "form" in i)):
                fail(f"[{kind}] {tag} pop-up: {item}")
        page.close()
    browser.close()

checks = ["components identical", "spacing tokens in CSS", "rendered spacing on 8pt grid",
          "radius scale + concentric nesting", "control heights"]
if failures:
    print(f"{len(failures)} issue(s):")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("UI audit passed: " + ", ".join(checks) + f" — {len(PAGES)} pages × {len(VIEWPORTS)} widths.")
