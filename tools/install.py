"""Installs LaTeXBanner.

1. Builds the standalone binary ``latexbanner`` into ~/bin, with only the
   FIGlet fonts it uses, and regenerates THIRD_PARTY_LICENSES.md.
2. Syncs the header line ``;; Version:`` in ``latexbanner.el`` with
   ``latexbanner.__version__``.
3. Copies ``latexbanner.el`` to ~/emacs if it has changed.

Usage: python tools/install.py   (requires: pip install -e '.[build]')
"""

from __future__ import annotations

import ast
import filecmp
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "pyinstaller"
BIN_DIR = Path.home() / "bin"
EMACS_DIR = Path.home() / "emacs"


# Modules latexbanner does not need but that would pull third-party
# libraries (OpenSSL, bzip2, xz, expat, mpdecimal) into the binary.
EXCLUDED_MODULES = [
    "_hashlib", "_ssl", "ssl", "bz2", "_bz2", "lzma", "_lzma",
    "decimal", "_decimal", "pyexpat", "xml",
]


def used_fonts() -> list[str]:
    """The FIGlet fonts latexbanner uses (from LEVELS)."""
    sys.path.insert(0, str(ROOT / "src"))
    from latexbanner.banner import LEVELS
    return sorted({lv.font for lv in LEVELS.values()})


def font_file(font: str) -> Path:
    import pyfiglet
    path = Path(pyfiglet.__file__).parent / "fonts" / f"{font}.flf"
    if not path.is_file():
        raise RuntimeError(f"font file missing: {path}")
    return path


def build_binary(dist: Path = BIN_DIR) -> int:
    dist.mkdir(parents=True, exist_ok=True)
    args = [
        "--onefile",
        "--noconfirm",
        "--clean",
        "--name", "latexbanner",
        "--paths", str(ROOT / "src"),
        "--distpath", str(dist),
        "--workpath", str(BUILD / "work"),
        "--specpath", str(BUILD),
    ]
    for font in used_fonts():             # only the fonts in use
        args += ["--add-data", f"{font_file(font)}{os.pathsep}pyfiglet/fonts"]
    for mod in EXCLUDED_MODULES:
        args += ["--exclude-module", mod]
    PyInstaller.__main__.run(args + [str(ROOT / "tools" / "entry.py")])
    binary = dist / "latexbanner"
    print(f"\nBinary:   {binary}")
    return subprocess.call([str(binary), "--version"])


def package_version() -> str:
    """Read ``__version__`` from src/latexbanner/__init__.py (without importing)."""
    tree = ast.parse((ROOT / "src" / "latexbanner" / "__init__.py").read_text())
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "__version__"
                        for t in node.targets)):
            return ast.literal_eval(node.value)
    raise RuntimeError("__version__ not found")


def sync_elisp_version(version: str) -> None:
    """Set the header line ``;; Version:`` in latexbanner.el to ``version``."""
    path = ROOT / "latexbanner.el"
    text = path.read_text(encoding="utf-8")
    new, n = re.subn(r"^;; Version: .*$", f";; Version: {version}", text,
                     count=1, flags=re.MULTILINE)
    if n == 0:
        raise RuntimeError(f"{path.name}: line ';; Version:' missing")
    if new != text:
        path.write_text(new, encoding="utf-8")
        print(f"Elisp:    set version in {path.name} to {version}")


def install_elisp() -> None:
    src = ROOT / "latexbanner.el"
    dest = EMACS_DIR / src.name
    if dest.exists() and filecmp.cmp(src, dest, shallow=False):
        print(f"Elisp:    {dest} is up to date")
        return
    EMACS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    print(f"Elisp:    copied {src.name} to {dest}")


def main() -> int:
    status = build_binary()
    from third_party_licenses import generate
    print(f"Licenses: {generate(used_fonts())}")
    sync_elisp_version(package_version())
    install_elisp()
    return status


if __name__ == "__main__":
    sys.exit(main())
