from importlib.metadata import version, PackageNotFoundError

try:
    __version__ = version("pymcdm")
except PackageNotFoundError:  # running from sources without installation
    __version__ = "unknown"

from . import io
from . import methods
from . import correlations
from . import distances
from . import normalizations
from . import weights
from . import helpers
from . import visuals
