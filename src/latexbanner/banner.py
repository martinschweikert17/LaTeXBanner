"""Banner generation.

Design principle
----------------
Levels 2-7 use Glenn Chappell's FIGlet fonts (Big, Standard, Small) with the
same stroke style; only the size changes. The family has no larger font for
the top size (0-1), so it uses Colossal. All of them include Ä Ö Ü ä ö ü ß.
(Mini is too small to be legible.)

Each pair of levels shares one size; the rules above and below the lettering
tell them apart (see ``LEVELS``). A rule given as a single character spans
the width of the lettering; a longer string (e.g. ``"-------"``) is printed
as is, as a short rule.
"""

from __future__ import annotations

from dataclasses import dataclass

import pyfiglet


@dataclass(frozen=True)
class Level:
    name: str
    font: str
    above: str         # rule above the lettering ("" = none)
    below: str         # rule below the lettering ("" = none)


LEVELS: dict[str, Level] = {
    lv.name: lv
    for lv in (
        #     level            font        above       below
        Level("top",           "colossal", "=",        "="),
        Level("part",          "colossal", "",         "-"),
        Level("chapter",       "big",      "=",        "="),
        Level("section",       "big",      "=",        "-"),
        Level("subsection",    "standard", "-",        "-"),
        Level("subsubsection", "standard", "",         "-"),
        Level("paragraph",     "small",    "-------",  "-------"),
        Level("subparagraph",  "small",    "",         "-------"),
    )
}

_fonts: dict[str, pyfiglet.Figlet] = {}


def _figlet(font: str) -> pyfiglet.Figlet:
    if font not in _fonts:
        _fonts[font] = pyfiglet.Figlet(font=font, width=100_000)
    return _fonts[font]


def unsupported_chars(text: str, level: str) -> set[str]:
    """Characters the font of the level cannot render."""
    chars = _figlet(LEVELS[level].font).Font.chars
    return {c for c in text if c != "\n" and ord(c) not in chars}


def _render_line(text: str, font: str) -> list[str]:
    rows = [r.rstrip() for r in _figlet(font).renderText(text).split("\n")]
    while rows and not rows[0]:
        rows.pop(0)
    while rows and not rows[-1]:
        rows.pop()
    return rows


def render(text: str, level: str = "section", comment: str = "% ",
           rule_width: int | None = None) -> str:
    """Return the banner for ``text`` at level ``level``.

    Line breaks in ``text`` produce multi-line banners.
    ``comment`` is put in front of every output line (default: ``"% "``;
    ``""`` for output without comment characters).
    ``rule_width`` sets the length of full-width rules (default: width of
    the lettering); short rules such as ``"-------"`` stay unchanged.
    """
    lv = LEVELS[level]
    rows: list[str] = []
    for i, line in enumerate(text.split("\n")):
        if i:
            rows.append("")
        rows.extend(_render_line(line, lv.font))

    width = rule_width or max((len(r) for r in rows), default=0)

    def rule(spec: str) -> list[str]:
        if not spec:
            return []
        return [spec * width if len(spec) == 1 else spec]

    out = rule(lv.above) + rows + rule(lv.below)
    return "\n".join((comment + r).rstrip() for r in out)
