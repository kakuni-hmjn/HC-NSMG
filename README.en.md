# HC-NSMG

**Network Server Management — One platform for network and server infrastructure.**

[日本語](README.md) | [Architecture](docs/en/architecture.md) | [Roadmap](docs/en/roadmap.md)

HC-NSMG is an initiative led by HC to develop a vendor-agnostic, open-source network and server management platform for home labs, education, businesses and infrastructure operators.

> **Status: 0.1.0-dev — experimental Self-Hosted foundation (December 20, 2026).** Early source code is available under AGPL-3.0-only. **Regular service startup and Docker hosting are disabled. No operational release is available.**

## Two planned deployment models (not yet offered)

| | Self-Hosted | HC Cloud |
|---|---|---|
| Control plane | Your own server | Hosted by HC |
| Customization | Planned freedom to modify and extend | Managed settings and approved extensions |
| Updates | Operator-controlled | Delivered and maintained by HC |
| Data | Operator-managed | HC-managed |
| Private network access | Local or connector-based | Lightweight outbound connector where required |

Both models are intended to share a common core. Self-hosted operation should not require an HC account. HC Cloud should eliminate the need for a dedicated management server, although a compatible local connector may be needed for private devices.

## Development only

Regular startup is blocked; Docker is limited to automated tests. Operational installation instructions will be provided only after release approval. Developers may consult [Contributing](docs/en/contributing.md) for a strictly local, temporary UI preview. Persistent storage and outbound device probes are disabled in the preview.

Foundation code (development/testing only): authenticated Japanese-language web UI and JSON API, persistent SQLite inventory, TCP reachability driver (all probes disabled in the preview), activity history, and a minimal read-only driver contract. TCP reachability is not full device health. No vendor-specific drivers, network scans or cloud service yet.

Run tests: `python -m unittest discover -s tests -v`.

## Planned capabilities

- Authorized device discovery and inventory
- Multi-vendor network, wireless and firewall management
- Physical and logical topology, VLAN and IP address management
- Telemetry, monitoring and configuration backups
- Reviewed configuration changes and rollback where supported
- Physical server, hypervisor and container management
- Extensible drivers, plugins and APIs
- Optional AI-assisted diagnostics and automation

## Documentation

- [Project status](docs/en/project-status.md)
- [Architecture](docs/en/architecture.md)
- [Development roadmap](docs/en/roadmap.md)
- [Candidate device support](docs/en/device-support.md)
- [Driver SDK proposal](docs/en/driver-sdk.md)
- [Security design](docs/en/security.md)
- [Contributing](docs/en/contributing.md)

## Community and licensing

Japanese is the primary project language. English documentation is maintained for international contributors; English issues and pull requests are welcome.

Architecture feedback and compatibility discussions are welcome through GitHub Issues. The project source is licensed under [GNU AGPL-3.0-only](LICENSE). Contribution governance is evolving. No stable release is currently available.

HC Cloud pricing, release dates and verified device compatibility remain undecided. Operational startup remains locked until an explicitly approved release. This does not restrict third-party modification under AGPL.
