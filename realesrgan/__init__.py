"""
Lightweight public API for inference usage.

We intentionally avoid importing training/data modules here to keep
runtime dependencies minimal for API serving.
"""

from .utils import RealESRGANer
from .version import __version__, __gitsha__, version_info

__all__ = ["RealESRGANer", "__version__", "__gitsha__", "version_info"]
