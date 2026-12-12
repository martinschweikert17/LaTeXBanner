"""latexbanner – matching ASCII banners for LaTeX sectioning levels."""

from .banner import LEVELS, render

__all__ = ["LEVELS", "render"]
# Single source of the version number: pyproject.toml reads it from here,
# tools/install.py syncs the header line of latexbanner.el with it.
__version__ = "0.2.1"
