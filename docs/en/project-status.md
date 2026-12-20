# HC-NSMG — Project status

[日本語](../project-status.md)

2026-12-21 — 0.1.0-dev, experimental self-hosted foundation

Confirmed: vendor-neutral network and server management; AGPL-3.0-only; independent self-hosted deployment and future HC Cloud; Japanese-first project.

Implemented: Python standard-library HTTP API, single-admin authentication, Japanese-language responsive UI, SQLite inventory, scoped manual TCP probe, recent activity history, Docker deployment configuration, minimal read-only driver contract and local automated tests.

Operational lock: regular startup disabled, Docker test-only, explicit local development preview with temporary storage/password and all device probes denied. Unlocking requires separate release approval.

Validation: All 22 local Python tests passed after adding the operational lock, covering persistence, input validation, scope rejection, local TCP connection, authentication and API behavior. JavaScript syntax check passed. Docker build, graphical browser validation and real network-device compatibility are not yet verified.

Not implemented: discovery scans, SSH/SNMP/API drivers, ongoing scheduled monitoring, device configuration, cloud connector, multi-user or tenant management, HC Cloud. No user adoption or production readiness is claimed.
