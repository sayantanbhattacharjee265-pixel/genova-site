"""axe-core accessibility scan (WCAG 2.1 A + AA) on every page and with the pop-up open.
Fails on any serious or critical violation, including colour contrast (brand rule 7:
all text meets WCAG AA). AAA contrast is reported in docs/DECISIONS.md, not enforced."""
import pytest
from axe_playwright_python.sync_playwright import Axe

from helpers import PAGES, open_page

axe = Axe()
OPTIONS = {"runOnly": {"type": "tag", "values": ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]},
           "resultTypes": ["violations"]}
TARGETS = list(PAGES) + ["index.html#enquire"]  # the last one is the pop-up, open


@pytest.mark.parametrize("path", TARGETS)
def test_no_serious_violations(page, base_url, path):
    open_page(page, base_url, path)
    if path.endswith("#enquire"):
        assert page.evaluate("document.getElementById('enquiry-dialog').open")
    result = axe.run(page, options=OPTIONS)
    found = [f"{v['impact']}: {v['id']} — {v['help']} ({len(v['nodes'])}×: "
             + ", ".join(n["target"][0] for n in v["nodes"][:3]) + ")"
             for v in result.response["violations"] if v["impact"] in ("serious", "critical")]
    assert found == []
