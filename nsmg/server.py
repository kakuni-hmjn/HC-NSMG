# SPDX-License-Identifier: AGPL-3.0-only
import argparse
import base64
import hmac
import json
import os
import re
import secrets
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from . import __version__
from .core import Inventory, Scope, TcpDriver, ValidationError

WEB = Path(__file__).parent / "web"
ASSETS = {"/": ("index.html", "text/html; charset=utf-8"),
          "/app.js": ("app.js", "text/javascript; charset=utf-8"),
          "/style.css": ("style.css", "text/css; charset=utf-8")}


def make_handler(inventory, driver, password):
    if len(password) < 24 or not password.isascii() or any(ord(c) < 33 or ord(c) > 126 for c in password):
        raise ValueError("NSMG_ADMIN_PASSWORD must be at least 24 printable non-space ASCII characters")
    expected = b"Basic " + base64.b64encode(("admin:" + password).encode())

    class Handler(BaseHTTPRequestHandler):
        server_version = "NSMG/" + __version__
        sys_version = ""

        def setup(self):
            super().setup()
            self.connection.settimeout(8)

        def log_message(self, fmt, *args):
            # No request headers, query strings, addresses or credentials logged.
            pass

        def reply(self, status, payload, content_type="application/json; charset=utf-8", **headers):
            if isinstance(payload, (dict, list)):
                payload = json.dumps(payload, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            for name, value in headers.items():
                self.send_header(name.replace("_", "-"), value)
            self.end_headers()
            self.wfile.write(payload)

        def authorized(self):
            given = self.headers.get("Authorization", "").encode("utf-8")
            if not hmac.compare_digest(given, expected):
                self.reply(401, {"error": "Authentication required"}, WWW_Authenticate='Basic realm="NSMG", charset="UTF-8"')
                return False
            return True

        def json_body(self):
            if self.headers.get("Transfer-Encoding"):
                raise ValidationError("Transfer-Encoding is unsupported")
            if self.headers.get_content_type() != "application/json":
                raise ValidationError("JSON required")
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 1 <= length <= 16384:
                    raise ValueError()
                return json.loads(self.rfile.read(length))
            except (ValueError, UnicodeError, RecursionError):
                raise ValidationError("Invalid JSON body") from None

        def dispatch(self, method):
            if not self.authorized():
                return
            # Cross-origin forms cannot supply this header; no CORS is enabled.
            if method != "GET" and self.headers.get("X-NSMG-Request") != "1":
                return self.reply(403, {"error": "Mutation header required"})
            path = urlsplit(self.path).path
            try:
                if method == "GET" and path in ASSETS:
                    filename, mime = ASSETS[path]
                    return self.reply(200, (WEB / filename).read_bytes(), mime)
                if method == "GET" and path == "/api/v1/health":
                    return self.reply(200, {"status": "ok", "version": __version__, "edition": "self-hosted"})
                if path == "/api/v1/devices":
                    if method == "GET":
                        return self.reply(200, inventory.list())
                    if method == "POST":
                        return self.reply(201, inventory.add(self.json_body()))
                if method == "GET" and path == "/api/v1/audit":
                    return self.reply(200, inventory.audit())
                match = re.fullmatch(r"/api/v1/devices/([1-9][0-9]{0,17})(/probe)?", path)
                if match:
                    ident, probe = int(match[1]), match[2]
                    if method == "POST" and probe:
                        return self.reply(200, inventory.check(ident, driver))
                    if method == "DELETE" and not probe:
                        inventory.delete(ident)
                        return self.reply(200, {"deleted": ident})
                    if method == "GET" and not probe:
                        return self.reply(200, inventory.get(ident))
                return self.reply(404, {"error": "Not found"})
            except ValidationError as exc:
                return self.reply(400, {"error": str(exc)})
            except KeyError:
                return self.reply(404, {"error": "Device not found"})

        def do_GET(self):
            self.dispatch("GET")

        def do_POST(self):
            self.dispatch("POST")

        def do_DELETE(self):
            self.dispatch("DELETE")

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description="HC-NSMG development preview only")
    parser.add_argument("--dev-preview", action="store_true", help="Run a local, temporary UI preview")
    args = parser.parse_args(argv)
    if not args.dev_preview:
        parser.error("NSMG is under development. Normal service startup is disabled.")
    if os.environ.get("NSMG_BIND", "127.0.0.1") != "127.0.0.1":
        parser.error("Development preview only binds to 127.0.0.1.")
    for name in ("NSMG_ALLOWED_CIDRS", "NSMG_DB_PATH", "NSMG_ADMIN_PASSWORD"):
        if os.environ.get(name):
            parser.error(name + " is disabled in development preview.")
    try:
        port = int(os.environ.get("NSMG_PORT", "8080"))
        if not 0 <= port <= 65535:
            raise ValueError()
    except ValueError:
        parser.error("Invalid NSMG_PORT.")
    # Never use an operator's persistent database or authorized device scope.
    # Scope() denies every outbound TCP probe, including localhost.
    password = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="nsmg-dev-") as directory:
        handler = make_handler(Inventory(Path(directory) / "preview.sqlite3"), TcpDriver(Scope()), password)
        with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
            print("DEVELOPMENT PREVIEW — NOT FOR OPERATION", flush=True)
            print(f"URL: http://127.0.0.1:{server.server_port}", flush=True)
            print("Temporary admin password: " + password, flush=True)
            server.serve_forever()


if __name__ == "__main__":
    main()
