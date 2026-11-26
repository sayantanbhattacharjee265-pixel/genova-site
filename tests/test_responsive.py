"""No sideways scrolling at any width (both browsers), plus full-page screenshots for
comparing with the signed-off designs (private PDFs). Screenshots are taken in Chromium
only and saved to docs/screenshots/ (not in git: they are regenerated on every run)."""
import pytest

from helpers import PAGES, PROJECT, load_all_images, open_page

WIDTHS = [390, 768, 900, 1440]


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("path", PAGES)
def test_no_horizontal_scroll(page, base_url, browser_name, path, width):
    page.set_viewport_size({"width": width, "height": 900})
    open_page(page, base_url, path)
    load_all_images(page)
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 0, f"{path} at {width}px scrolls sideways by {overflow}px"
    if browser_name != "chromium":
        return
    out = PROJECT / "docs" / "screenshots" / f"{path.replace('/', '-')[:-5]}-{width}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(out), full_page=True)
