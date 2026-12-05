# Changelog

All notable changes to Boundary Signal (`agent-assurance-lab`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- MIT `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, and `CHANGELOG.md`.
- Boundary Signal 1.0 alpha local web platform (`agent-assurance-web`) with FastAPI, OpenAPI docs, typed analysis endpoints, and SQLite run history.
- Interactive local demo console (`agent-assurance-demo`) with preloaded clean, static-drift, and runtime-violation scenarios.
- `session-format` input on the composite GitHub Action for `agentreplay-jsonl` traces.
- Expanded unit tests covering CLI exit codes, SARIF 2.1.0 output, policy rules, Ed25519 tamper detection, session signals, and negative controls.

### Fixed
- Composite GitHub Action (`action.yml`) now installs from `${{ github.action_path }}` so external repositories can consume `pedronavarro-labs/agent-assurance-lab@main` directly.
- Reject boolean values as manifest versions during document validation.
- Enforce `approved` manifest `declaredEffects` as the source of truth during runtime session analysis and propagate session `listChanged` signals.
- CI workflow now installs `[web,dev]` extras and runs on a Python 3.10–3.12 matrix.
- `scripts/attack-demo.sh` now supports `PYTHON` override and defaults cleanly to `python3`.

## [0.2.0] - 2026-10-28

### Added
- YAML policy engine (`--policy`) supporting `block_added_tools`, `block_removed_tools`, `blocked_tools`, `read_only_tools`, `deny_effects`, and `fail_on_list_changed`.
- Runtime session evidence analysis (`--session`) with ordered event timelines and detection of unknown tool calls and undeclared runtime effects.
- AgentReplay JSONL session adapter (`--session-format agentreplay-jsonl`).
- Local HTML report dashboard server (`agent-assurance-dashboard`).
- Reproducible attack demo (`scripts/attack-demo.sh`), benchmark matrix (`docs/benchmark.md`), and isolated CI negative controls.
- Manifest version drift detection (`manifestVersionChanged`).

## [0.1.0] - 2026-10-21

### Added
- Initial deterministic tool-surface comparator with canonical SHA-256 fingerprinting of `name`, `description`, and `inputSchema`.
- Ed25519 signed approval evidence CLI (`agent-assurance-evidence`) and verification.
- Text, JSON, SARIF 2.1.0, and HTML report formats.
- Composite GitHub Action (`action.yml`) and GitHub Code Scanning SARIF workflow.
