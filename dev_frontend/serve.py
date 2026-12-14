"""TEMPORARY dev-only static server for the temp frontend pages.

Run from the project root:  python dev_frontend/serve.py
Same as `python -m http.server 7757`, but sends Cache-Control: no-store so the
browser never shows an old copy of a page. Delete with the rest of dev_frontend/.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 7757  # FRONTEND_BASE_URL port in .env
DIRECTORY = str(Path(__file__).resolve().parent)


class NoCacheHandler(SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    handler = partial(NoCacheHandler, directory=DIRECTORY)
    with ThreadingHTTPServer(("127.0.0.1", PORT), handler) as server:
        print(f"Serving {DIRECTORY} on http://localhost:{PORT}")
        server.serve_forever()
