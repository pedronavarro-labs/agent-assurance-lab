# Boundary Signal

> Verifiable boundaries for AI agents.

Boundary Signal is the product identity for the Agent Assurance Lab engine. The Python package and repository keep their existing names for backwards compatibility while the 1.0 application moves to the Boundary Signal brand.

[![CI](https://github.com/pedronavarro-labs/agent-assurance-lab/actions/workflows/agent-assurance.yml/badge.svg?color=e11d2e)](https://github.com/pedronavarro-labs/agent-assurance-lab/actions/workflows/agent-assurance.yml) [![Python](https://img.shields.io/badge/python-3.10%2B-e11d2e)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-101010)](LICENSE)

Deterministic, local-first security assurance checks for AI agent and MCP (`tools/list`, `listChanged`) tool definitions.

![Agent Assurance Lab overview](images/agent-assurance-lab-overview.png)

Agent Assurance Lab fingerprints the tool surface, evaluates local security policy, and records session evidence before an AI agent is allowed to continue.

The first MVP compares an approved tool manifest with an observed `tools/list` snapshot. It detects added, removed, and modified tools by hashing each tool's name, description, and `inputSchema` using canonical JSON.

## Quick start

```bash
pip install -e '.[web,dev]'
python3 -m unittest discover -s tests -v
agent-assurance \
  --approved examples/approved.json \
  --observed examples/observed.json \
  --format text
```

The example intentionally fails because the observed snapshot contains a changed `read_file` definition and an unexpected `delete_file` tool. Use `--format json`, `--format sarif`, or `--format html --output report.html` for machine-readable and human-readable reports.

### Interactive demo

Run a local, zero-network demo with three preloaded scenarios:

```bash
pip install -e .
agent-assurance-demo
```

Open <http://127.0.0.1:8787> and try the clean surface, static drift, and undeclared runtime write cases. The demo is intentionally local so manifests and session evidence never leave your machine.

### 1.0 web application (alpha)

The 1.0 foundation adds a typed FastAPI service, OpenAPI documentation, validated analysis requests, and a local SQLite run history:

```bash
pip install -e '.[web]'
agent-assurance-web
```

API documentation is available at <http://127.0.0.1:8787/api/docs>. The first operational endpoints are `/api/v1/health`, `/api/v1/runs` and `/api/v1/runs/{id}`. This keeps the security engine reusable for a future React or desktop client while preserving the local-first deployment model.

The product decisions behind the 1.0 console are documented in [`docs/product-inspirations.md`](docs/product-inspirations.md).

The complete five-minute product walkthrough is in [`docs/demo-runbook.md`](docs/demo-runbook.md), and the launch copy for GitHub and LinkedIn is in [`docs/launch-kit.md`](docs/launch-kit.md).

## Policy checks

Policies turn comparison findings into explicit security decisions. The example policy blocks newly added tools, blocks `delete_file`, and verifies that `read_file` remains read-only:

```bash
PYTHONPATH=src python -m agent_assurance.cli \
  --approved examples/approved.json \
  --observed examples/observed.json \
  --policy examples/policy.yml \
  --format html --output report.html
```

Use `error` findings to fail CI. Policies are local configuration; the tool does not send manifests or session data over the network.

## Session evidence

Pass a recorded session to detect calls to unknown tools and runtime effects that were not declared by the tool:

```bash
PYTHONPATH=src python -m agent_assurance.cli \
  --approved examples/approved.json \
  --observed examples/observed_pass.json \
  --session examples/session.json \
  --format json
```

The report preserves a session timeline and separates static surface changes from runtime findings. This distinction is important: a declaration-only check cannot prove what a handler actually did.

AgentReplay-style JSONL exports are also supported:

```bash
PYTHONPATH=src python -m agent_assurance.cli \
  --approved examples/approved.json \
  --observed examples/observed_pass.json \
  --session examples/agentreplay-session.jsonl \
  --session-format agentreplay-jsonl \
  --format json
```

## Reproducible attack demo

The repository includes two negative controls: static tool-surface drift and a runtime write performed by a tool declared as read-only. Both should be detected and return a non-zero exit status:

```bash
./scripts/attack-demo.sh
```

The complete scenario matrix is documented in [`docs/benchmark.md`](docs/benchmark.md). It is designed to run locally and in CI without network access or live agent execution.

![Attack story](docs/attack-story.svg)

The visual version of the scenario is available in [`docs/attack-story.svg`](docs/attack-story.svg).

## Signed approval evidence

Approval evidence uses Ed25519 signatures. Keep the private key outside the repository and publish only the evidence bundle or the public key.

```bash
agent-assurance-evidence generate-key --output approval-private.pem
agent-assurance-evidence export-public-key \
  --private-key approval-private.pem \
  --output approval-public.pem
agent-assurance-evidence sign \
  --manifest examples/approved.json \
  --private-key approval-private.pem \
  --output approval-evidence.json
agent-assurance-evidence verify --evidence approval-evidence.json
```

The bundle contains the canonical manifest hash, per-tool fingerprints, the signature algorithm, the signature, and the public key needed for local verification. In CI, pass the separately distributed `approval-public.pem`; the GitHub Action rejects an evidence bundle without it.

## GitHub Action

The repository includes a composite action that verifies signed evidence before comparing tool definitions and writes a SARIF report:

```yaml
- uses: pedronavarro-labs/agent-assurance-lab@main
  with:
    approved: security/approved.json
    observed: security/observed.json
    evidence: security/approval-evidence.json
    public-key: security/approval-public.pem
    policy: security/policy.yml
    session: security/session.json
    session-format: json # or agentreplay-jsonl
    report: agent-assurance.sarif
```

The example workflow in `.github/workflows/agent-assurance.yml` runs tests and assurance checks on pushes, pull requests, or manually, then uploads the SARIF report to GitHub Code Scanning.

## Current scope

- Canonical SHA-256 fingerprints for tool definitions.
- Detection of added, removed, and modified tools.
- JSON, SARIF, HTML, and text reports.
- Non-zero exit status when the approved and observed surfaces differ.
- `listChanged` session signals are preserved in the result.
- YAML policy rules can block tools, added surfaces, unsafe declared effects, or `listChanged` events.
- Session evidence produces a timeline and detects undeclared runtime effects.
- Local HTML reports can be served with `agent-assurance-dashboard --report report.html`.
- No network access and no runtime agent execution.

## 60-second tour

1. Start the interactive demo and select **Added tool + changed schema**.
2. Inspect the fingerprint and policy findings.
3. Run `./scripts/attack-demo.sh` to reproduce the two negative controls.
4. Add the composite action to CI and upload the SARIF report to Code Scanning.

## Roadmap

1. Integrate AgentReplay exporters directly.
2. Add compatibility modes for controlled manifest migrations.
3. Expand the reproducible security benchmark with adversarial fixtures.

## Synthetic fixtures

- `examples/list_changed_mid_session.json` demonstrates a changed tool definition after a `listChanged` event.
- `examples/read_only_declared_write_effect.json` documents the boundary between declarations and runtime behavior.
- See [`docs/threat-model.md`](docs/threat-model.md) for the interpretation of both cases.

## Related open-source tooling

Boundary Signal is part of an open-source suite for verifiable AI agent security under [`pedronavarro-labs`](https://github.com/pedronavarro-labs):

- [`agentproof`](https://github.com/pedronavarro-labs/agentproof) — Agent Assurance Manifests (AAM) and static MCP config reviews in pull requests.
- [`scopelens`](https://github.com/pedronavarro-labs/scopelens) — Least-privilege GitHub App permission reviews and static MCP checks.
- [`agentreplay`](https://github.com/pedronavarro-labs/agentreplay) — Deterministic fault-injection simulator and action-trace evaluator for tool-using agents.

## Contributing, Security & License

- **Contributing:** See [`CONTRIBUTING.md`](CONTRIBUTING.md) for development setup, test commands, and synthetic fixture guidelines.
- **Security:** See [`SECURITY.md`](SECURITY.md) for vulnerability reporting and security-model boundaries.
- **Changelog:** See [`CHANGELOG.md`](CHANGELOG.md) for release notes.
- **License:** Released under the [MIT License](LICENSE).
