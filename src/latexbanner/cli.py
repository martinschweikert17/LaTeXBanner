"""Command line: latexbanner [-l LEVEL] [--comment STR] TEXT ..."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .banner import LEVELS, render, unsupported_chars

# LaTeX names and short forms as aliases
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
            f"unknown level '{value}' (allowed: {', '.join(LEVELS)} or 0-7)")
    return v


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="latexbanner",
        description="Matching ASCII banners for structuring LaTeX source files.",
        epilog="Levels: " + ", ".join(f"{i}={n}" for i, n in enumerate(LEVELS)),
    )
    p.add_argument("text", nargs="*",
                   help="banner text (if omitted: from stdin; '\\n' = line break)")
    p.add_argument("-l", "--level", type=_level, default="section",
                   help="sectioning level (default: section)")
    p.add_argument("-c", "--comment", default="% ", metavar="STR",
                   help="put STR in front of every line (default: '%% '; "
                        "--comment '' prints without comment characters)")
    p.add_argument("-w", "--rule-width", type=int, metavar="N",
                   help="fixed rule length (default: width of the lettering)")
    p.add_argument("--demo", action="store_true",
                   help="show all levels with the text (or an example)")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)

    if a.text:
        text = " ".join(a.text)
    elif a.demo:
        text = "Overview"
    elif not sys.stdin.isatty():
        text = sys.stdin.read().strip("\n")
    else:
        p.error("no text given")
    text = text.replace("\\n", "\n")

    levels = list(LEVELS) if a.demo else [a.level]
    try:
        for i, lv in enumerate(levels):
            bad = unsupported_chars(text, lv)
            if bad:
                print(f"latexbanner: font for '{lv}' cannot render: "
                      + " ".join(sorted(bad)), file=sys.stderr)
            if a.demo:
                if i:
                    print(a.comment.rstrip())
                print(f"{a.comment}[{i}] {lv}".rstrip())
            print(render(text, lv, a.comment, a.rule_width))
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader (e.g. head) closed the pipe: exit quietly.
        # Redirect stdout to /dev/null so the flush at exit does not
        # fail again.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
