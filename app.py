from argparse import ArgumentParser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
ROUTES = {
    "/": (ROOT / "index.html", "text/html; charset=utf-8", None),
    "/static/style.css": (ROOT / "static" / "style.css", "text/css; charset=utf-8", None),
    "/static/script.js": (ROOT / "static" / "script.js", "text/javascript; charset=utf-8", None),
    "/static/photo.png": (ROOT / "static" / "photo.png", "image/png", None),
    "/cv.pdf": (
        ROOT / "cv.pdf",
        "application/pdf",
        'attachment; filename="Ramandeep-Singh-CV.pdf"',
    ),
}


class PortfolioHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send_file()

    def do_HEAD(self):
        self._send_file(send_body=False)

    def _send_file(self, send_body=True):
        route = ROUTES.get(urlsplit(self.path).path)
        if route is None:
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        file_path, content_type, content_disposition = route
        body = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        if content_disposition:
            self.send_header("Content-Disposition", content_disposition)
        self.end_headers()
        if send_body:
            self.wfile.write(body)


def main():
    parser = ArgumentParser(description="Run Ramandeep Singh's design portfolio.")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    args = parser.parse_args()

    with ThreadingHTTPServer((args.host, args.port), PortfolioHandler) as server:
        print(f"Portfolio running at http://{args.host}:{args.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping portfolio server.")


if __name__ == "__main__":
    main()
