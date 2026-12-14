"""Shared pytest configuration: make repo modules importable from the tests.

Adds the repository root and the ``monitoring/`` package directory to
``sys.path`` so tests can import the monitoring scripts directly.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

for candidate in (REPO_ROOT, REPO_ROOT / "monitoring"):
    if str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))
