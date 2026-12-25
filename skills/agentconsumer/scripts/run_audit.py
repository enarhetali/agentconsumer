"""Portable runner that uses installed agentconsumer or repo src/."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from agentconsumer.cli import main
except ModuleNotFoundError:
    repo_src = Path(__file__).resolve().parents[3] / "src"
    if repo_src.exists() and str(repo_src) not in sys.path:
        sys.path.insert(0, str(repo_src))
    from agentconsumer.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
