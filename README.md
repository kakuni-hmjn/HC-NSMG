# HC-NSMG

**Network Server Management — One platform for network and server infrastructure.**

[日本語](README.ja.md) | [Architecture](ARCHITECTURE.md) | [Roadmap](ROADMAP.md)

HC-NSMG is an initiative led by HC to develop a vendor-agnostic, open-source network and server management platform for home labs, education, businesses and infrastructure operators.

> **Status: Pre-Alpha / Planning and Design — December 20, 2026.** This repository currently publishes design documentation, not a working software release. All capabilities described below are goals.

## Two deployment models

| | Self-Hosted | HC Cloud |
|---|---|---|
| Control plane | Your own server | Hosted by HC |
| Customization | Planned freedom to modify and extend | Managed settings and approved extensions |
| Updates | Operator-controlled | Delivered and maintained by HC |
| Data | Operator-managed | HC-managed |
| Private network access | Local or connector-based | Lightweight outbound connector where required |

Both models are intended to share a common core. Self-hosted operation should not require an HC account. HC Cloud should eliminate the need for a dedicated management server, although a compatible local connector may be needed for private devices.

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

- [Project status](docs/project-status.md)
- [Architecture](ARCHITECTURE.md)
- [Development roadmap](ROADMAP.md)
- [Candidate device support](docs/device-support.md)
- [Driver SDK proposal](docs/driver-sdk.md)
- [Security design](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## Community and licensing

Architecture feedback and compatibility discussions are welcome through GitHub Issues. Open-source development is the intended direction; the license and contribution governance are not yet finalized. No application source code or executable release is currently published.

HC Cloud pricing, release dates and verified device compatibility remain undecided.
