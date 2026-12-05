from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    """Launch the repository's local interactive demo."""
    root = Path.cwd()
    sys.path.insert(0, str(root))
    try:
        from demo.server import main as run_demo
    except ImportError as error:  # pragma: no cover - packaging guidance
        raise SystemExit("Run agent-assurance-demo from the repository root.") from error
    return run_demo()
