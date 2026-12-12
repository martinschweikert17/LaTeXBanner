"""Banner-Erzeugung.

Gestaltungsprinzip
------------------
Die Ebenen 2-7 verwenden die FIGlet-Fonts von Glenn Chappell (Big, Standard,
Small) mit gleicher Strichführung; nur die Größe ändert sich. Für die oberste
Größe (0-1) gibt es in dieser Familie keinen größeren Font, daher Colossal.
Alle enthalten Ä Ö Ü ä ö ü ß. (Mini ist zu klein, um lesbar zu sein.)

Je zwei Ebenen teilen sich eine Größe; die Linien über und unter dem
Schriftzug unterscheiden sie (siehe ``LEVELS``). Eine Linie aus einem
Zeichen läuft über die Breite des Schriftzugs, eine längere Zeichenkette
(z. B. ``"-------"``) wird unverändert als kurze Linie ausgegeben.
"""

from __future__ import annotations

from dataclasses import dataclass

import pyfiglet


@dataclass(frozen=True)
class Level:
    name: str
    font: str
    above: str         # Linie über dem Schriftzug ("" = keine)
    below: str         # Linie unter dem Schriftzug ("" = keine)


LEVELS: dict[str, Level] = {
    lv.name: lv
    for lv in (
        #     Ebene            Font        oben        unten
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
    """Zeichen, die der Font der Ebene nicht darstellen kann."""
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
    """Erzeugt das Banner für ``text`` auf Ebene ``level``.

    Zeilenumbrüche in ``text`` erzeugen mehrzeilige Banner.
    ``comment`` wird jeder Ausgabezeile vorangestellt (Standard: ``"% "``;
    ``""`` für Ausgabe ohne Kommentarzeichen).
    ``rule_width`` legt die Länge durchgehender Linien fest (Standard: Breite
    des Schriftzugs); kurze Linien wie ``"-------"`` bleiben unverändert.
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
