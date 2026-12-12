"""latexbanner – abgestimmte ASCII-Banner für LaTeX-Gliederungsebenen."""

from .banner import LEVELS, render

__all__ = ["LEVELS", "render"]
# Einzige Quelle der Versionsnummer: pyproject.toml liest sie von hier,
# tools/install.py gleicht die Kopfzeile von latexbanner.el daran an.
__version__ = "0.2.0"
