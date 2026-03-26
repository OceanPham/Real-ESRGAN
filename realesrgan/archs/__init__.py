"""
Inference-only arch imports.

Do not auto-import every *_arch.py file: discriminator_arch and others still
depend on basicsr (training). API / CLI inference only needs RRDB + SRVGG.
"""

from . import rrdbnet_arch  # noqa: F401
from . import srvgg_arch  # noqa: F401
