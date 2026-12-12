"""Installation von LaTeXBanner.

1. Baut das eigenständige Binary ``latexbanner`` nach ~/bin.
2. Gleicht die Kopfzeile ``;; Version:`` in ``latexbanner.el`` an
   ``latexbanner.__version__`` an.
3. Kopiert ``latexbanner.el`` nach ~/emacs, falls sie sich geändert hat.

Aufruf: python tools/install.py   (benötigt: pip install -e '.[build]')
"""

from __future__ import annotations

import ast
import filecmp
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


def package_version() -> str:
    """Liest ``__version__`` aus src/latexbanner/__init__.py (ohne Import)."""
    tree = ast.parse((ROOT / "src" / "latexbanner" / "__init__.py").read_text())
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "__version__"
                        for t in node.targets)):
            return ast.literal_eval(node.value)
    raise RuntimeError("__version__ nicht gefunden")


def sync_elisp_version(version: str) -> None:
    """Setzt die Kopfzeile ``;; Version:`` in latexbanner.el auf ``version``."""
    path = ROOT / "latexbanner.el"
    text = path.read_text(encoding="utf-8")
    new, n = re.subn(r"^;; Version: .*$", f";; Version: {version}", text,
                     count=1, flags=re.MULTILINE)
    if n == 0:
        raise RuntimeError(f"{path.name}: Zeile ';; Version:' fehlt")
    if new != text:
        path.write_text(new, encoding="utf-8")
        print(f"Elisp:  Version in {path.name} auf {version} gesetzt")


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
    sync_elisp_version(package_version())
    install_elisp()
    return status


if __name__ == "__main__":
    sys.exit(main())
