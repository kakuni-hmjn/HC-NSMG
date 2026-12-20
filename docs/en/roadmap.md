# Roadmap

[日本語](../../ROADMAP.md)

Phase 1 foundation is in progress; no stable release dates are promised.

- [x] Publish design and adopt AGPL-3.0-only (Phase 0).
- [ ] Complete Phase 0 governance, threat model and acceptance criteria.
- [x] Phase 1 foundation: authenticated inventory UI/API, SQLite, scoped on-demand TCP probes, audit history, Docker configuration, local automated tests and Japanese UI.
- [ ] Phase 1: self-hosted alpha, inventory, authorized discovery, read-only SSH/SNMP/API drivers, basic web UI, reproducible deployment and tests.
- [ ] Phase 2: topology, VLAN/IPAM, telemetry, configuration backup and controlled changes, server and virtualization management.
- [ ] Phase 3: HC Cloud beta, outbound connector, multi-site and tenant isolation, authentication, update and recovery tests.
- [ ] Phase 4: versioned driver SDK, plugin ecosystem, compatibility matrix and community contributions.
- [ ] Phase 5: optional AI-assisted diagnosis and human-approved automation.

- [x] Pre-release operational lock: normal startup blocked, test-only Docker, local temporary preview only.
- [ ] Release authorization and completion of device, recovery and security validation before unlocking.

Release gates: documented installation, reproducible tests, explicit supported-device matrix, security review and recovery validation. Cloud pricing and release dates are undecided.
