# Security

[日本語](../../SECURITY.md)

There is no supported production release yet. The experimental foundation uses single-admin HTTP Basic authentication with an operator-supplied password. The default bind/published port is loopback; use a secured tunnel or TLS reverse proxy for remote access. Do not expose it directly to the internet. TCP probes are disabled until an explicit CIDR scope is configured; only registered literal addresses and a selected port are probed. Mutation endpoints require a custom header and do not enable CORS. This is not a security audit. Multi-user RBAC, HTTPS termination, rate limiting, and cloud tenancy controls are not implemented. The following are longer-term requirements, not verified guarantees.

- Explicitly authorized discovery and least-privilege device credentials.
- Encrypted authenticated connector transport; no requirement to expose private management interfaces publicly.
- Tenant isolation, role-based access and credential rotation.
- Read-only defaults; approval, diff, audit and verification for configuration changes.
- Signed updates, restricted plugins, backup and recovery testing.
- Redaction of secrets from logs and exported diagnostics.

For sensitive security reports, do not post exploit details or secrets in public issues. A dedicated private reporting channel will be established before software releases. Until then, use a public issue only to request a private contact without disclosing sensitive details.
