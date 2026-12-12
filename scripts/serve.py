#!/usr/bin/env python3
"""Static server with GitHub Pages-style clean URLs.

/privacy and /privacy.html serve privacy.html.
/privacy/ serves privacy/index.html.
/contact and /contact.html serve contact.html.
Directory indexes serve index.html with or without a trailing slash.
"""

from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import unquote, urlparse
import mimetypes

ROOT = Path(__file__).resolve().parents[1]
mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/plain", ".txt")
mimetypes.add_type("application/xml", ".xml")
mimetypes.add_type("image/x-icon", ".ico")


def resolve(url_path: str) -> Path | None:
    path = unquote(urlparse(url_path).path)
    if path == "/":
        return ROOT / "index.html"
    rel = path.lstrip("/")
    direct = ROOT / rel
    if direct.is_file():
        return direct
    # Prefer an HTML file for the no-slash form when one exists,
    # and the directory index when the request asked for a slash.
    html = ROOT / (rel + ".html")
    index = direct / "index.html"
    if path.endswith("/"):
        if index.is_file():
            return index
        if html.is_file():
            return html
        return None
    if html.is_file():
        return html
    if index.is_file():
        return index
    return None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._serve()

    def do_HEAD(self):
        self._serve(head=True)

    def _serve(self, head: bool = False):
        target = resolve(self.path)
        if target is None:
            missing = ROOT / "404.html"
            data = missing.read_bytes() if missing.is_file() else b"Not found"
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if not head:
                self.wfile.write(data)
            return
        data = target.read_bytes()
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in {"application/javascript", "application/xml", "image/svg+xml"}:
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def log_message(self, fmt, *args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=4173)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"serving {ROOT} on http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
