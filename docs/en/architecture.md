# Proposed architecture

[日本語](../../ARCHITECTURE.md)

Status: design proposal, not implemented or validated.

```mermaid
flowchart TD
 U[Browser / API client] --> C[Common NSMG Core]
 C --> D[Inventory / configuration / telemetry stores]
 C --> P[Driver and plugin interfaces]
 P --> L[Local connector or local execution]
 L --> N[Network devices]
 L --> S[Servers and hypervisors]
```

## Deployment
Self-hosted: the operator runs the control plane, data stores and optional connectors. Local-only operation and independent updates are design goals.

HC Cloud: HC operates the control plane, tenant isolation, updates and backups. A lightweight connector on an existing compatible device establishes an authenticated outbound connection for private networks. No inbound management-port exposure should be required. Cloud customization is limited to approved extensions and settings.

## Discovery and drivers
Authorized subnet discovery, DHCP-derived inventory where available, LLDP and protocol-specific identification are proposed. Discovery must be explicitly scoped. Drivers declare capabilities and normalize inventory, metrics and configuration operations. Candidate transports: SSH, SNMPv3, REST APIs, NETCONF, RESTCONF, eAPI and gNMI.

## Change lifecycle
Read current state → prepare diff → validate → authorize → execute → verify → rollback where supported. Unsupported operations must fail safely. Device-specific rollback capabilities must be explicit.

## Data and extensibility
Portable export/import, versioned interfaces, capability negotiation, audit logs and independent deployment are goals. The experimental foundation uses Python and SQLite; the full-scale database, transport implementation and SDK contracts remain undecided. Cloud tenancy and credential isolation must be validated before service launch.
