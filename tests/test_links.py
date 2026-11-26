"""Every link, image and anchor on every page points at something that exists."""
import urllib.parse

import pytest

from helpers import PAGES, load_all_images, open_page

# Hashes handled by main.js instead of an element id.
JS_HASHES = {"enquire"}

COLLECT_JS = """() => {
  const out = [];
  for (const el of document.querySelectorAll('[href], [src], [srcset]')) {
    for (const attr of ['href', 'src']) {
      if (el.hasAttribute(attr)) out.push(el[attr] || el.getAttribute(attr));
    }
    if (el.hasAttribute('srcset')) {
      for (const part of el.getAttribute('srcset').split(',')) {
        out.push(new URL(part.trim().split(/\\s+/)[0], document.baseURI).href);
      }
    }
  }
  return out;
}"""


def _internal(url, base_url):
    return url.startswith(base_url)


@pytest.mark.parametrize("path", PAGES)
def test_internal_links_exist(page, base_url, path):
    open_page(page, base_url, path)
    urls = sorted(set(page.evaluate(COLLECT_JS)))
    targets = sorted({u.split("#")[0] for u in urls if _internal(u, base_url)})
    assert targets, "no internal links found"
    broken = []
    for url in targets:
        status = page.request.get(url).status
        if status != 200:
            broken.append(f"{url} → {status}")
    assert broken == []


@pytest.mark.parametrize("path", PAGES)
def test_anchors_have_targets(page, base_url, path):
    open_page(page, base_url, path)
    links = [u for u in page.evaluate(COLLECT_JS) if _internal(u, base_url) and "#" in u]
    ids_by_page = {}
    missing = []
    for url in sorted(set(links)):
        target, anchor = url.split("#", 1)
        if not anchor or anchor in JS_HASHES:
            continue
        if target not in ids_by_page:
            other = page.context.new_page()
            other.goto(target, wait_until="domcontentloaded")
            ids_by_page[target] = set(other.evaluate("[...document.querySelectorAll('[id]')].map(e => e.id)"))
            other.close()
        if urllib.parse.unquote(anchor) not in ids_by_page[target]:
            missing.append(url)
    assert missing == []


@pytest.mark.parametrize("path", PAGES)
def test_images_load(page, base_url, path):
    open_page(page, base_url, path)
    load_all_images(page)
    broken = page.evaluate("[...document.images].filter(i => !i.naturalWidth).map(i => i.src)")
    assert broken == []
