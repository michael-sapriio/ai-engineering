"""Make every module's src/ folder importable in tests."""

import sys
from pathlib import Path

ROOT = Path(__file__).parent

for src in sorted(ROOT.glob("modules/**/src")):
    if ".venv" not in src.parts:
        sys.path.insert(0, str(src))
