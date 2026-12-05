"""Deterministic assurance checks for AI agent tool definitions."""

from .compare import compare_documents, fingerprint_tool

__version__ = "0.2.0"
__all__ = ["__version__", "compare_documents", "fingerprint_tool"]
