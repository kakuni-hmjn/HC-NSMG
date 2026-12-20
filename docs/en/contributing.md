# Contributing

[日本語](../../CONTRIBUTING.md)

HC-NSMG is in the experimental foundation stage. Feedback on architecture, deployment, driver interfaces, security and device compatibility is welcome through GitHub Issues.

Japanese is the primary project language; English contributions are welcome. Code identifiers and API fields remain in English for compatibility.

Please distinguish observed behavior from proposed features. Include vendor, model, firmware version, protocol and sanitized reproduction details for compatibility reports. Never submit credentials, private addresses, customer data or proprietary firmware.

Source is licensed under AGPL-3.0-only. Run `python -m unittest discover -s tests -v` before proposing changes. Discuss significant interface changes in an issue first; contribution governance and review policies are still evolving.

## Development checks

Regular service startup and operational hosting are disabled. Run tests with Python 3.12:

```sh
python -m unittest discover -s tests -v
```

For local UI development only:

```sh
python -m nsmg.server --dev-preview
```

The preview binds only to 127.0.0.1, prints a freshly generated temporary admin password to the terminal, and uses temporary storage removed on normal exit. All outbound device probes are denied. Do not use the preview for operations or remote exposure. Docker Compose is test-only: `docker compose --profile development run --rm test`.
