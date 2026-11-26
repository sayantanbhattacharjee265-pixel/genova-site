"""Header navigation, mobile menu and skip link."""
import pytest

from helpers import PAGES, open_page


@pytest.mark.parametrize("path,current", PAGES.items())
def test_aria_current(page, base_url, path, current):
    open_page(page, base_url, path)
    marked = page.locator('.site-nav__link[aria-current="page"]')
    if current is None:
        assert marked.count() == 0
    else:
        assert marked.count() == 1
        assert marked.inner_text().strip() == current


def test_mobile_menu_toggles_and_closes_on_escape(page, base_url):
    page.set_viewport_size({"width": 390, "height": 844})
    open_page(page, base_url, "index.html")
    toggle = page.locator(".site-nav__toggle")
    menu = page.locator("#site-menu")
    assert toggle.is_visible()
    assert toggle.get_attribute("aria-expanded") == "false"
    toggle.click()
    assert toggle.get_attribute("aria-expanded") == "true"
    assert toggle.get_attribute("aria-label") == "Close menu"
    assert "is-open" in menu.get_attribute("class")
    page.keyboard.press("Escape")
    assert toggle.get_attribute("aria-expanded") == "false"
    assert "is-open" not in menu.get_attribute("class")


@pytest.mark.parametrize("path", PAGES)
def test_skip_link_moves_focus_to_main(page, base_url, path):
    open_page(page, base_url, path)
    skip = page.locator(".skip-link")
    skip.focus()
    assert skip.is_visible()
    page.keyboard.press("Enter")
    page.wait_for_function("document.activeElement && document.activeElement.id === 'main'")
