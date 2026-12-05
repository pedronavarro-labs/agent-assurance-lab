# Contributing to Boundary Signal (`agent-assurance-lab`)

Thank you for your interest in contributing to Boundary Signal! We welcome bug reports, deterministic security fixtures, MCP/agent integrations, policy rules, documentation improvements, and pull requests.

## Development Setup

Requires Python 3.10+.

```bash
git clone https://github.com/pedronavarro-labs/agent-assurance-lab.git
cd agent-assurance-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[web,dev]'
```

## Running Tests & Negative Controls

Before opening a pull request, run the full unit test suite and the reproducible attack demo:

```bash
python3 -m unittest discover -s tests -v
./scripts/attack-demo.sh
```

You can also verify the CLI directly on the included fixtures:

```bash
agent-assurance --approved examples/approved.json --observed examples/observed_pass.json --format text
agent-assurance --approved examples/approved.json --observed examples/observed.json --policy examples/policy.yml --format sarif
```

## High-Value Contributions

We especially welcome:

- **Synthetic adversarial fixtures:** Minimal, reproducible JSON/JSONL examples of MCP `tools/list` drift, mid-session `listChanged` rug-pulls, schema/description tampering, or undeclared runtime side effects (never include real secrets or proprietary payloads).
- **Policy rules & presets:** Deterministic, well-tested YAML policy checks with clear documentation.
- **Session adapters:** Exporters or parsers for additional agent runtimes and trace formats alongside AgentReplay JSONL.
- **CI & SARIF improvements:** Better GitHub Code Scanning ergonomics and actionable failure messages.

## Pull Request Guidelines

1. Keep changes focused and deterministic — avoid introducing live network calls or external LLM dependencies into the test suite.
2. Add or update unit tests in `tests/` for every bug fix or new feature.
3. Update `README.md` or `docs/` when adding CLI flags, policy rules, or fixtures.
4. Ensure CI passes (`tests`, `assurance`, and `negative-controls`).

## Security Reports

If you are reporting a security vulnerability rather than a general bug, please follow [`SECURITY.md`](SECURITY.md).
