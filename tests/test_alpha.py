# SPDX-License-Identifier: AGPL-3.0-only
import base64
import http.client
import json
import socket
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch

from nsmg.core import Inventory, Scope, TcpDriver, ValidationError, validate_device
from nsmg.server import main, make_handler


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "inventory.sqlite3"
        self.inv = Inventory(self.path)
        self.data = {"name": "test-host", "address": "192.0.2.10", "kind": "server", "port": 22}

    def test_persistence(self):
        created = self.inv.add(self.data)
        self.assertEqual(Inventory(self.path).get(created["id"])["name"], "test-host")

    def test_duplicate(self):
        self.inv.add(self.data)
        with self.assertRaises(ValidationError):
            self.inv.add(self.data)

    def test_delete_and_audit(self):
        ident = self.inv.add(self.data)["id"]
        self.inv.delete(ident)
        self.assertEqual(self.inv.list(), [])
        self.assertEqual([r["event"] for r in self.inv.audit()], ["device.delete", "device.add"])

    def test_missing(self):
        with self.assertRaises(KeyError):
            self.inv.get(42)

    def test_invalid_device(self):
        for invalid in [{"address": "example.test"}, {"address": "169.254.169.254"},
                        {"address": "224.0.0.1"}, {"address": "::ffff:192.0.2.10"},
                        {"port": True}, {"port": 65536}, {"name": ""}, {"kind": []},
                        {"unknown": "field"}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                validate_device(self.data | invalid)

    def test_ipv6(self):
        self.assertTrue(Scope("fd00::/64").allows("fd00::1"))

    def test_scope_defaults(self):
        self.assertFalse(Scope().allows("192.0.2.10"))

    def test_scope_limits(self):
        self.assertFalse(Scope("192.0.2.0/24").allows("198.51.100.5"))
        with self.assertRaises(ValidationError):
            Scope("0.0.0.0/0")

    def test_denied_probe_no_socket(self):
        ident = self.inv.add(self.data)["id"]
        with patch("nsmg.core.socket.socket") as mock:
            with self.assertRaises(ValidationError):
                self.inv.check(ident, TcpDriver(Scope()))
            mock.assert_not_called()
        self.assertEqual(self.inv.get(ident)["status"], "unknown")

    def test_missing_port(self):
        ident = self.inv.add(self.data | {"port": None})["id"]
        with self.assertRaises(ValidationError):
            self.inv.check(ident, TcpDriver(Scope("192.0.2.0/24")))

    def test_live_local_tcp(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            ident = self.inv.add(self.data | {"address": "127.0.0.1", "port": listener.getsockname()[1]})["id"]
            result = self.inv.check(ident, TcpDriver(Scope("127.0.0.1/32")))
            self.assertEqual(result["status"], "reachable")
            self.assertIsNotNone(result["checked_at"])
            self.assertEqual(self.inv.audit()[0]["event"], "device.probe")

    def test_tcp_failure(self):
        with patch("nsmg.core.socket.socket") as mock:
            mock.return_value.__enter__.return_value.connect.side_effect = ConnectionRefusedError
            result = TcpDriver(Scope("192.0.2.0/24")).probe("192.0.2.10", 22)
        self.assertEqual(result.status, "unreachable")
        self.assertIsNone(result.latency_ms)


class HttpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        inv = Inventory(Path(self.temp.name) / "inventory.sqlite3")
        self.password = "test-only-" + "x" * 30
        self.authorization = "Basic " + base64.b64encode(("admin:" + self.password).encode()).decode()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(inv, TcpDriver(Scope()), self.password))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.data = {"name": "server", "address": "192.0.2.11", "kind": "server", "port": 22}

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path, data=None, auth=True, mutation=True, raw=None):
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = self.authorization
        if mutation:
            headers["X-NSMG-Request"] = "1"
        con = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            con.request(method, path, body=raw if raw is not None else json.dumps(data) if data is not None else None, headers=headers)
            response = con.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            con.close()

    def test_auth_required(self):
        for method, path in [("GET", "/"), ("GET", "/api/v1/devices"), ("POST", "/api/v1/devices"), ("DELETE", "/api/v1/devices/1")]:
            with self.subTest(method=method, path=path):
                self.assertEqual(self.request(method, path, auth=False)[0], 401)

    def test_weak_password(self):
        with self.assertRaises(ValueError):
            make_handler(None, None, "short")

    def test_ui_security_headers(self):
        status, headers, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("機器台帳".encode("utf-8"), body)
        self.assertIn(b'lang="ja"', body)
        self.assertIn("開発専用プレビュー".encode("utf-8"), body)
        self.assertIn(b'value="switch"', body)
        self.assertEqual(headers["X-Frame-Options"], "DENY")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(self.request("GET", "/app.js")[0], 200)
        self.assertEqual(self.request("GET", "/style.css")[0], 200)

    def test_mutation_header(self):
        self.assertEqual(self.request("POST", "/api/v1/devices", self.data, mutation=False)[0], 403)

    def test_invalid_json_and_path(self):
        self.assertEqual(self.request("POST", "/api/v1/devices", raw="bad json")[0], 400)
        self.assertEqual(self.request("GET", "/../../LICENSE")[0], 404)

    def test_full_flow(self):
        status, _, body = self.request("POST", "/api/v1/devices", self.data)
        self.assertEqual(status, 201)
        ident = json.loads(body)["id"]
        self.assertEqual(self.request("GET", f"/api/v1/devices/{ident}")[0], 200)
        self.assertEqual(len(json.loads(self.request("GET", "/api/v1/devices")[2])), 1)
        self.assertEqual(self.request("POST", f"/api/v1/devices/{ident}/probe")[0], 400)
        self.assertEqual(self.request("DELETE", f"/api/v1/devices/{ident}")[0], 200)
        self.assertEqual(self.request("GET", f"/api/v1/devices/{ident}")[0], 404)
        self.assertEqual(len(json.loads(self.request("GET", "/api/v1/audit")[2])), 2)

    def test_health(self):
        self.assertEqual(json.loads(self.request("GET", "/api/v1/health")[2])["edition"], "self-hosted")


class StartupGateTests(unittest.TestCase):
    def test_default_startup_is_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            env = os.environ.copy()
            env["NSMG_DB_PATH"] = str(Path(d) / "should-not-exist.sqlite3")
            result = subprocess.run([sys.executable, "-m", "nsmg.server"], env=env,
                                    capture_output=True, text=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Normal service startup is disabled", result.stderr)
            self.assertFalse(Path(env["NSMG_DB_PATH"]).exists())

    def test_production_configuration_rejected(self):
        for config in ({"NSMG_BIND":"0.0.0.0"}, {"NSMG_ALLOWED_CIDRS":"127.0.0.1/32"},
                       {"NSMG_DB_PATH":"/tmp/production.sqlite3"}, {"NSMG_ADMIN_PASSWORD":"ignored"}):
            with self.subTest(config=config), patch.dict(os.environ, config, clear=True):
                with patch("nsmg.server.ThreadingHTTPServer") as listener:
                    with self.assertRaises(SystemExit) as exc:
                        main(["--dev-preview"])
                    self.assertEqual(exc.exception.code, 2)
                    listener.assert_not_called()

    def test_preview_is_temporary_and_scopeless(self):
        with patch.dict(os.environ, {"NSMG_PORT":"0"}, clear=True):
            with patch("nsmg.server.ThreadingHTTPServer") as listener, patch("nsmg.server.make_handler") as handler:
                fake = listener.return_value.__enter__.return_value
                fake.server_port = 12345
                with patch("builtins.print"):
                    main(["--dev-preview"])
                self.assertEqual(listener.call_args.args[0], ("127.0.0.1",0))
                inv, driver, password = handler.call_args.args
                self.assertFalse(Path(inv.path).exists())
                self.assertFalse(driver.scope.allows("127.0.0.1"))
                self.assertFalse(driver.scope.allows("192.0.2.1"))
                self.assertGreaterEqual(len(password), 24)
                fake.serve_forever.assert_called_once()


if __name__ == "__main__":
    unittest.main()
