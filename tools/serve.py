#!/usr/bin/env python3
"""Local preview server for public/ that disables browser caching,
so every refresh shows the latest build.

It also sends the security headers from netlify.toml (the `for = "/*"` block),
so the tests catch anything the live Content-Security-Policy would block.

Usage:  python3 tools/serve.py [port]      (default 8000)
"""
import functools
import http.server
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"


def security_headers():
    """Key/value pairs of the netlify.toml [[headers]] block for "/*"."""
    toml = (ROOT / "netlify.toml").read_text(encoding="utf-8")
    block = re.search(r'for = "/\*"\s*\n\s*\[headers\.values\]\n(.*?)(?=\n\s*\n|\n\[)', toml, re.S)
    return re.findall(r'^\s*([\w-]+) = "([^"]*)"', block.group(1), re.M) if block else []


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    headers_to_send = security_headers()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        for name, value in self.headers_to_send:
            self.send_header(name, value)
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = functools.partial(NoCacheHandler, directory=str(PUBLIC))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Serving {PUBLIC} at http://localhost:{port}/ (no cache)")
        server.serve_forever()
