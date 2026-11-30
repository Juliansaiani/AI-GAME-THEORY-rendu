"""Local development and setup helpers."""

from pathlib import Path as _Path
import sys as _sys
_src = _Path(__file__).resolve().parents[1] / "src"
if str(_src) not in _sys.path:
    _sys.path.insert(0, str(_src))
