"""Shared setup for the behaviour tests.

Local (default): starts tools/serve.py on a free port and tests public/.
Live:            BASE_URL=https://www.genovaltd.com/ pytest tests
Browsers:        --browser chromium --browser webkit   (WebKit runs as an iPhone)
"""
import os
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request

import pytest

from helpers import PROJECT


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    env = os.environ.get("BASE_URL")
    if env:
        yield env if env.endswith("/") else env + "/"
        return
    port = _free_port()
    server = subprocess.Popen([sys.executable, str(PROJECT / "tools" / "serve.py"), str(port)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}/"
    for _ in range(50):
        try:
            urllib.request.urlopen(url, timeout=1)
            break
        except OSError:
            time.sleep(0.1)
    yield url
    server.terminate()
    server.wait()


@pytest.fixture(scope="session")
def is_live(base_url):
    """True when testing a real host, which serves 404.html for unknown URLs."""
    return urllib.parse.urlparse(base_url).hostname not in ("127.0.0.1", "localhost")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, browser_name, playwright):
    """Desktop Chromium at 1440px; WebKit as a real phone (iPhone 13, touch, mobile UA)."""
    if browser_name == "webkit":
        return {**browser_context_args, **playwright.devices["iPhone 13"]}
    return {**browser_context_args, "viewport": {"width": 1440, "height": 900}}


@pytest.fixture
def errors(page):
    """Collects console errors, uncaught exceptions and failed requests for a page."""
    found = []
    page.on("console", lambda m: m.type == "error" and found.append(f"console: {m.text}"))
    page.on("pageerror", lambda e: found.append(f"exception: {e}"))
    page.on("requestfailed", lambda r: found.append(f"failed: {r.url} ({r.failure})"))
    page.on("response", lambda r: r.status >= 400 and r.request.resource_type != "document"
            and found.append(f"HTTP {r.status}: {r.url}"))
    return found
