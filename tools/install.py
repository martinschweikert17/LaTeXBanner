"""Installation von LaTeXBanner.

1. Baut das eigenständige Binary ``latexbanner`` nach ~/bin.
2. Kopiert ``latexbanner.el`` nach ~/emacs, falls sie sich geändert hat.

Aufruf: python tools/install.py   (benötigt: pip install -e '.[build]')
"""

from __future__ import annotations

import filecmp
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "pyinstaller"
BIN_DIR = Path.home() / "bin"
EMACS_DIR = Path.home() / "emacs"


def build_binary() -> int:
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    PyInstaller.__main__.run([
        "--onefile",
        "--noconfirm",
        "--clean",
        "--name", "latexbanner",
        "--paths", str(ROOT / "src"),
        "--collect-data", "pyfiglet",     # FIGlet-Fonts mitnehmen
        "--distpath", str(BIN_DIR),
        "--workpath", str(BUILD / "work"),
        "--specpath", str(BUILD),
        str(ROOT / "tools" / "entry.py"),
    ])
    binary = BIN_DIR / "latexbanner"
    print(f"\nBinary: {binary}")
    return subprocess.call([str(binary), "--version"])


def install_elisp() -> None:
    src = ROOT / "latexbanner.el"
    dest = EMACS_DIR / src.name
    if dest.exists() and filecmp.cmp(src, dest, shallow=False):
        print(f"Elisp:  {dest} ist aktuell")
        return
    EMACS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    print(f"Elisp:  {src.name} nach {dest} kopiert")


def main() -> int:
    status = build_binary()
    install_elisp()
    return status


if __name__ == "__main__":
    sys.exit(main())
