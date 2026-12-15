import sys
from pathlib import Path

# Make `src/` importable without installing this sub-module as a package.
sys.path.insert(0, str(Path(__file__).parent / "src"))
