# Boundary Signal product inspirations

The 1.0 console deliberately borrows interaction patterns from adjacent open-source tools without copying their code or visual identity.

| Project | Useful pattern | Boundary Signal adaptation |
|---|---|---|
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | Interactive inspection and explicit web/CLI/TUI entrypoints | Scenario launcher, evidence explorer and API docs link |
| [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) | Guardrails, sessions, handoffs and tracing | Separate declaration posture from runtime replay |
| [PydanticAI](https://github.com/pydantic/pydantic-ai) | Typed agent interfaces and validation | Pydantic request models at the 1.0 API boundary |
| [Langfuse](https://github.com/langfuse/langfuse) | Trace-oriented observability and run history | Persisted local run history and replay timeline |

The product stays local-first and fail-closed. Integrations should be adapters around the deterministic engine, not replacements for it.
