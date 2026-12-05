# Security Policy

## Supported Versions

Boundary Signal (`agent-assurance-lab`) is currently in active pre-1.0 development. Security fixes are applied to the `main` branch and included in the latest tagged release.

| Version | Supported |
| ------- | --------- |
| `main` / `0.2.x` | Yes |
| `< 0.2.0` | No |

## Reporting a Vulnerability

If you discover a security vulnerability in Boundary Signal — for example, a bypass in canonical fingerprinting, Ed25519 signature verification, YAML policy evaluation, session-evidence validation, or the local web API — please report it responsibly:

1. **Preferred:** Open a private report via GitHub Security Advisories at <https://github.com/pedronavarro-labs/agent-assurance-lab/security/advisories/new>.
2. **Do not** open a public issue with working exploit payloads before a fix is coordinated.

Please include:

- A clear description of the vulnerability and its security impact.
- A minimal synthetic fixture or step-by-step reproduction (no real secrets or production credentials).
- Expected versus observed behavior.

We aim to acknowledge reports within 5 business days and coordinate a fix and disclosure timeline promptly.

## Security Model & Non-Goals

Boundary Signal is a **local-first, deterministic assurance layer** for AI agent and MCP tool definitions:

- **No network telemetry:** The CLI, policy engine, and evidence verifier operate offline and never transmit manifests, policies, or session logs over the network.
- **Keep private keys out of repositories:** Ed25519 signing keys (`approval-private.pem`) must be stored outside version control; CI should verify bundles using a separately distributed `approval-public.pem`.
- **Static vs. runtime boundary:** Static manifest comparison detects added, removed, or modified tool declarations, but cannot prove what an external handler actually executes at runtime without session evidence.
- **Not a kernel sandbox:** Pair Boundary Signal with OS/container isolation and least-privilege credentials for defense in depth.
