# SPDX-License-Identifier: AGPL-3.0-only
import ipaddress
import socket
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

KINDS = {"switch", "router", "firewall", "ap", "server", "hypervisor", "other"}


class ValidationError(ValueError):
    pass


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def text_field(value, label, max_length, required=True):
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be a string")
    value = value.strip()
    if (required and not value) or len(value) > max_length or any(ord(c) < 32 for c in value):
        raise ValidationError(f"Invalid {label}")
    return value


def address(value):
    try:
        if not isinstance(value, str) or "%" in value:
            raise ValueError()
        ip = ipaddress.ip_address(value)
    except ValueError:
        raise ValidationError("Use a literal IPv4 or IPv6 address") from None
    if ip.is_unspecified or ip.is_multicast or ip.is_link_local or ip.is_reserved or getattr(ip, "ipv4_mapped", None):
        raise ValidationError("Unsupported special-purpose address")
    return ip


class Scope:
    def __init__(self, cidrs=""):
        try:
            self.networks = tuple(ipaddress.ip_network(c.strip(), strict=True) for c in cidrs.split(",") if c.strip())
        except ValueError:
            raise ValidationError("NSMG_ALLOWED_CIDRS must contain valid CIDR networks") from None
        if any(n.prefixlen == 0 for n in self.networks):
            raise ValidationError("An unrestricted network is not allowed")

    def allows(self, value):
        ip = address(value)
        return any(ip.version == n.version and ip in n for n in self.networks)


def validate_device(data):
    if not isinstance(data, dict) or set(data) - {"name", "address", "kind", "vendor", "port"}:
        raise ValidationError("Invalid device fields")
    kind = data.get("kind", "other")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValidationError("Unknown device type")
    port = data.get("port")
    if port is not None and (type(port) is not int or not 1 <= port <= 65535):
        raise ValidationError("Port must be an integer from 1 to 65535 or null")
    return (text_field(data.get("name"), "name", 100), str(address(data.get("address"))),
            kind, text_field(data.get("vendor", ""), "vendor", 80, False), port)


@dataclass(frozen=True)
class Probe:
    status: str
    latency_ms: float | None
    checked_at: str


class ReadOnlyDriver(Protocol):
    def probe(self, host: str, port: int) -> Probe: ...


class TcpDriver:
    """Only test TCP connection establishment; no authentication or payload."""
    def __init__(self, scope: Scope):
        self.scope = scope

    def probe(self, host, port):
        if type(port) is not int or not 1 <= port <= 65535 or not self.scope.allows(host):
            raise ValidationError("Probe is not within the configured scope")
        ip = address(host)
        start = time.monotonic()
        try:
            with socket.socket(socket.AF_INET if ip.version == 4 else socket.AF_INET6, socket.SOCK_STREAM) as conn:
                conn.settimeout(2)
                conn.connect((str(ip), port))
            return Probe("reachable", round((time.monotonic() - start) * 1000, 2), now())
        except OSError:
            return Probe("unreachable", None, now())


class Inventory:
    def __init__(self, path):
        self.path = path
        with self.db() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS devices (
              id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, address TEXT NOT NULL UNIQUE,
              kind TEXT NOT NULL, vendor TEXT NOT NULL, port INTEGER,
              status TEXT NOT NULL DEFAULT 'unknown', latency_ms REAL, checked_at TEXT,
              created_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS audit (
              id INTEGER PRIMARY KEY, event TEXT NOT NULL, device_id INTEGER, at TEXT NOT NULL)""")

    @contextmanager
    def db(self):
        con = sqlite3.connect(self.path, timeout=5)
        con.row_factory = sqlite3.Row
        try:
            with con:
                yield con
        finally:
            con.close()

    @staticmethod
    def event(con, event, device_id):
        con.execute("INSERT INTO audit(event, device_id, at) VALUES (?, ?, ?)", (event, device_id, now()))

    def add(self, data):
        fields = validate_device(data)
        try:
            with self.db() as con:
                cur = con.execute("INSERT INTO devices(name,address,kind,vendor,port,created_at) VALUES (?,?,?,?,?,?)", (*fields, now()))
                ident = cur.lastrowid
                self.event(con, "device.add", ident)
                return dict(con.execute("SELECT * FROM devices WHERE id=?", (ident,)).fetchone())
        except sqlite3.IntegrityError:
            raise ValidationError("Address already registered") from None

    def list(self):
        with self.db() as con:
            return [dict(row) for row in con.execute("SELECT * FROM devices ORDER BY id DESC")]

    def get(self, ident):
        with self.db() as con:
            row = con.execute("SELECT * FROM devices WHERE id=?", (ident,)).fetchone()
            if row is None:
                raise KeyError(ident)
            return dict(row)

    def delete(self, ident):
        with self.db() as con:
            if con.execute("DELETE FROM devices WHERE id=?", (ident,)).rowcount != 1:
                raise KeyError(ident)
            self.event(con, "device.delete", ident)

    def check(self, ident, driver: ReadOnlyDriver):
        device = self.get(ident)
        if device["port"] is None:
            raise ValidationError("No monitoring port configured")
        result = driver.probe(device["address"], device["port"])
        with self.db() as con:
            if con.execute("""UPDATE devices SET status=?, latency_ms=?, checked_at=?
                WHERE id=? AND address=? AND port=? AND created_at=?""",
                (result.status, result.latency_ms, result.checked_at, ident,
                 device["address"], device["port"], device["created_at"])).rowcount != 1:
                raise KeyError(ident)
            self.event(con, "device.probe", ident)
            return dict(con.execute("SELECT * FROM devices WHERE id=?", (ident,)).fetchone())

    def audit(self):
        with self.db() as con:
            return [dict(row) for row in con.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100")]
