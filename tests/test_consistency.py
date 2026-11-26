"""The same role looks the same on every page.

tools/ui_audit.py checks each value against the design system; this file checks that a
role (hero H1, section H2, eyebrow, section intro, button, card text) uses ONE style
across all pages, and that every hero H1 starts at the same place. Colour may differ
only between light and dark bands, so it is left out of the comparison.
"""
import pytest

from helpers import PAGES, open_page

WIDTHS = [1440, 900, 390]

ROLES = {
    "hero H1": "main h1",
    "hero tag": ".hero-head__tag",
    "hero intro": ".hero-head__lede",
    "section H2": ".section-head__title",
    "eyebrow": ".eyebrow",
    "section intro": ".section-head__lede",
    "button": ".btn:not(.btn--sm)",
    "card title": ".tile__title:not(.tile__title--display), .media-card__title:not(.range-card .media-card__title)",
    "card text": ".tile__text, .media-card__text",
}

STYLE_JS = """(sel) => [...document.querySelectorAll(sel)]
  .filter(e => e.getBoundingClientRect().width && !e.closest('dialog'))
  .map(e => { const c = getComputedStyle(e);
    return [c.fontFamily.split(',')[0], c.fontSize, c.fontWeight, c.lineHeight,
            c.letterSpacing, c.textTransform, c.fontStyle].join(' '); })"""

HERO_JS = """() => { const h = document.querySelector('main h1'), s = h.closest('section');
  const t = document.querySelector('.hero-head__tag').getBoundingClientRect(), r = h.getBoundingClientRect();
  return { top: Math.round(r.top - s.getBoundingClientRect().top), gap: Math.round(r.top - t.bottom),
           oneLine: t.height <= 32 }; }"""


@pytest.mark.parametrize("width", WIDTHS)
def test_each_role_has_one_style_across_pages(page, base_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    seen = {role: {} for role in ROLES}
    for path in PAGES:
        open_page(page, base_url, path)
        for role, sel in ROLES.items():
            for style in page.evaluate(STYLE_JS, sel):
                seen[role].setdefault(style, set()).add(path)
    mixed = {role: styles for role, styles in seen.items() if len(styles) > 1}
    assert mixed == {}


@pytest.mark.parametrize("width", WIDTHS)
def test_hero_h1_starts_at_the_same_place(page, base_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    found = {}
    for path in PAGES:
        open_page(page, base_url, path)
        found[path] = page.evaluate(HERO_JS)
    # Hero labels are one line at every width (keep them short), tag → H1 is 24px,
    # so every H1 starts at exactly the same point.
    assert all(f["oneLine"] for f in found.values()), found
    assert {f["gap"] for f in found.values()} == {24}, found
    assert len({f["top"] for f in found.values()}) == 1, found
