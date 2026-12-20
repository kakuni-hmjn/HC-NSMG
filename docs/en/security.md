# Security

[日本語](../../SECURITY.md)

Regular service startup is disabled. Explicit development preview binds only to 127.0.0.1, uses a fresh temporary password and a temporary database, rejects external bind addresses, persistent database settings and CIDR configuration, and denies all TCP probes. Docker is test-only. Do not remotely expose or tunnel the preview for operations. Mutation endpoints require a custom header and do not enable CORS. This is not a security audit. Multi-user RBAC, HTTPS termination, rate limiting, and cloud tenancy controls are not implemented. The following are longer-term requirements, not verified guarantees.

- Explicitly authorized discovery and least-privilege device credentials.
- Encrypted authenticated connector transport; no requirement to expose private management interfaces publicly.
- Tenant isolation, role-based access and credential rotation.
- Read-only defaults; approval, diff, audit and verification for configuration changes.
- Signed updates, restricted plugins, backup and recovery testing.
- Redaction of secrets from logs and exported diagnostics.

For sensitive security reports, do not post exploit details or secrets in public issues. A dedicated private reporting channel will be established before software releases. Until then, use a public issue only to request a private contact without disclosing sensitive details.
