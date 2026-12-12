"""Kommandozeile: latexbanner [-l EBENE] [--comment STR] TEXT ..."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .banner import LEVELS, render, unsupported_chars

# LaTeX-Namen und Kurzformen als Aliase
ALIASES = {
    "toplevel": "top",
    "\\part": "part",
    "\\chapter": "chapter",
    "\\section": "section",
    "\\subsection": "subsection",
    "\\subsubsection": "subsubsection",
    "\\paragraph": "paragraph",
    "\\subparagraph": "subparagraph",
    **{str(i): name for i, name in enumerate(LEVELS)},
}


def _level(value: str) -> str:
    v = value.strip().lower()
    v = ALIASES.get(v, v)
    if v not in LEVELS:
        raise argparse.ArgumentTypeError(
            f"unbekannte Ebene '{value}' (erlaubt: {', '.join(LEVELS)} oder 0-7)")
    return v


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="latexbanner",
        description="Abgestimmte ASCII-Banner zur Gliederung von LaTeX-Quelltexten.",
        epilog="Ebenen: " + ", ".join(f"{i}={n}" for i, n in enumerate(LEVELS)),
    )
    p.add_argument("text", nargs="*",
                   help="Bannertext (ohne Angabe: von stdin; '\\n' = Zeilenumbruch)")
    p.add_argument("-l", "--level", type=_level, default="section",
                   help="Gliederungsebene (Standard: section)")
    p.add_argument("-c", "--comment", default="% ", metavar="STR",
                   help="STR vor jede Zeile setzen (Standard: '%% '; "
                        "--comment '' für Ausgabe ohne Kommentarzeichen)")
    p.add_argument("-w", "--rule-width", type=int, metavar="N",
                   help="feste Linienlänge (Standard: Breite des Schriftzugs)")
    p.add_argument("--demo", action="store_true",
                   help="alle Ebenen mit dem Text (oder einem Beispiel) zeigen")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)

    if a.text:
        text = " ".join(a.text)
    elif a.demo:
        text = "Größenübersicht"
    elif not sys.stdin.isatty():
        text = sys.stdin.read().strip("\n")
    else:
        p.error("kein Text angegeben")
    text = text.replace("\\n", "\n")

    levels = list(LEVELS) if a.demo else [a.level]
    try:
        for i, lv in enumerate(levels):
            bad = unsupported_chars(text, lv)
            if bad:
                print(f"latexbanner: Font für '{lv}' kann nicht darstellen: "
                      + " ".join(sorted(bad)), file=sys.stderr)
            if a.demo:
                if i:
                    print(a.comment.rstrip())
                print(f"{a.comment}[{i}] {lv}".rstrip())
            print(render(text, lv, a.comment, a.rule_width))
        sys.stdout.flush()
    except BrokenPipeError:
        # Leser (z. B. head) hat die Pipe geschlossen: still beenden.
        # stdout auf /dev/null umlenken, damit der Flush beim Beenden
        # nicht erneut scheitert.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
