# HC-NSMG

**Network Server Management — One platform for network and server infrastructure.**

[日本語](README.md) | [Architecture](docs/en/architecture.md) | [Roadmap](docs/en/roadmap.md)

HC-NSMG is an initiative led by HC to develop a vendor-agnostic, open-source network and server management platform for home labs, education, businesses and infrastructure operators.

> **Status: 0.1.0-dev — experimental Self-Hosted foundation (December 20, 2026).** Early source code is available under AGPL-3.0-only. Not a production-ready release.

## Two deployment models

| | Self-Hosted | HC Cloud |
|---|---|---|
| Control plane | Your own server | Hosted by HC |
| Customization | Planned freedom to modify and extend | Managed settings and approved extensions |
| Updates | Operator-controlled | Delivered and maintained by HC |
| Data | Operator-managed | HC-managed |
| Private network access | Local or connector-based | Lightweight outbound connector where required |

Both models are intended to share a common core. Self-hosted operation should not require an HC account. HC Cloud should eliminate the need for a dedicated management server, although a compatible local connector may be needed for private devices.

## Try the experimental foundation

Requires Python 3.12 (standard library only) or Docker Compose.

```sh
git clone https://github.com/kakuni-hmjn/HC-NSMG.git
cd HC-NSMG
cp .env.example .env
# Set a unique password of at least 24 characters in .env.
# Generate one with: python -c "import secrets; print(secrets.token_urlsafe(32))"
# Optional: set NSMG_ALLOWED_CIDRS to your explicitly authorized networks.
docker compose up -d --build
```

Open http://127.0.0.1:8080 and sign in as `admin` using your configured password. Remote operators should use an SSH tunnel or a properly secured TLS reverse proxy. Do not expose this development server directly to the internet.

Without Docker:

```sh
export NSMG_ADMIN_PASSWORD="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
printf '%s\n' "$NSMG_ADMIN_PASSWORD"
python -m nsmg.server
```

Implemented: authenticated Japanese-language web UI and JSON API, persistent SQLite inventory, on-demand single-port TCP reachability checks for registered IP addresses within explicitly configured CIDRs (disabled by default), activity history, and a minimal read-only driver contract. TCP reachability is not full device health. No vendor-specific drivers, network scans or cloud service yet.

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

HC Cloud pricing, release dates and verified device compatibility remain undecided.
