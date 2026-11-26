"""Every page loads cleanly and has the basic SEO and structure a page needs."""
import pytest

from helpers import PAGES, open_page


@pytest.mark.parametrize("path", PAGES)
def test_page_loads_cleanly(page, base_url, errors, path):
    response = open_page(page, base_url, path)
    assert response.ok, f"{path}: HTTP {response.status}"
    assert page.locator("h1").count() == 1
    assert page.title().strip()
    assert page.locator('meta[name="description"]').get_attribute("content").strip()
    assert errors == []


def test_titles_and_descriptions_are_unique(page, base_url):
    titles, descriptions = {}, {}
    for path in PAGES:
        open_page(page, base_url, path)
        titles.setdefault(page.title(), []).append(path)
        descriptions.setdefault(
            page.locator('meta[name="description"]').get_attribute("content"), []).append(path)
    assert [p for p in titles.values() if len(p) > 1] == []
    assert [p for p in descriptions.values() if len(p) > 1] == []


def test_unknown_url_shows_404_page(page, base_url, is_live, errors):
    if not is_live:
        pytest.skip("the local preview server has no 404 page; test_page_loads_cleanly covers 404.html itself")
    response = page.goto(base_url + "this-page-does-not-exist-42", wait_until="networkidle")
    assert response.status == 404
    assert "This route doesn" in page.locator("h1").inner_text()
    assert page.locator('meta[name="robots"]').get_attribute("content") == "noindex"
    # The browser logs the page's own 404 status; that is the point of this page, not an error.
    assert [e for e in errors if "status of 404" not in e] == []
