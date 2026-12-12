# latexbanner

Abgestimmte ASCII-Banner zur optischen Gliederung von LaTeX-Quelltexten.

Die Ebenen 2–7 nutzen die FIGlet-Fonts von Glenn Chappell (Big, Standard,
Small): gleiche Strichführung, nur die Größe ändert sich. Für 0–1 gibt es in
dieser Familie nichts Größeres, daher Colossal. Alle enthalten Ä Ö Ü ä ö ü ß. Je zwei Ebenen teilen sich
eine Größe und unterscheiden sich durch die Linien:

| Nr | Ebene           | Font     | oben       | unten      |
|----|-----------------|----------|------------|------------|
| 0  | top             | Colossal | `===`      | `===`      |
| 1  | `\part`         | Colossal | –          | `---`      |
| 2  | `\chapter`      | Big      | `===`      | `===`      |
| 3  | `\section`      | Big      | `===`      | `---`      |
| 4  | `\subsection`   | Standard | `---`      | `---`      |
| 5  | `\subsubsection`| Standard | –          | `---`      |
| 6  | `\paragraph`    | Small    | `-------`  | `-------`  |
| 7  | `\subparagraph` | Small    | –          | `-------`  |

`===`/`---` laufen über die ganze Breite des Schriftzugs, `-------` ist eine
kurze Linie fester Länge.

## Installation

### Fertiges Binary aus einem Release

Unter [Releases](https://github.com/martinschweikert17/LaTeXBanner/releases)
liegt zu jeder Version ein eigenständiges Binary für Linux x86-64
(`latexbanner-<version>-linux-x86_64`, gebaut mit PyInstaller). Es braucht
weder Python noch pyfiglet. Das Repo ist privat; zum Herunterladen ist daher
ein Zugang nötig, z. B. über die GitHub-CLI (`gh auth login`):

    gh release download v0.2.0 --repo martinschweikert17/LaTeXBanner \
        --pattern 'latexbanner-*-linux-x86_64' --dir /tmp
    install -m 755 /tmp/latexbanner-0.2.0-linux-x86_64 ~/bin/latexbanner
    latexbanner --version

Ohne Versionsangabe (`gh release download --repo …`) lädt `gh` das neueste
Release. Die Emacs-Anbindung `latexbanner.el` ist im Quellcode-Archiv des
Releases enthalten; sie gehört nach `~/emacs` (siehe unten).

### Aus dem Quellcode

    pipx install .          # oder: pip install .

Vollständige Installation (in PyCharm: Run Configuration „latexbanner installieren“):

    pip install -e '.[build]'
    python tools/install.py

Das baut das eigenständige Binary `~/bin/latexbanner` (läuft ohne venv) und
kopiert `latexbanner.el` nach `~/emacs`, falls sie sich geändert hat.
Emacs lädt `~/emacs/latexbanner.el` beim Einschalten des LaTeX-Modus
(Hooks in `~/emacs/latexbanner-setup.el`, eingebunden von `~/.emacs`).

In Emacs fügt `M-x latex-banner` oder **`C-l C-i C-b`** („LaTeX insert
banner“) ein Banner unmittelbar über der aktuellen Zeile ein. Steht dort ein
Gliederungsbefehl (`\section{…}` usw.), gilt dessen Ebene, sonst `top`; der
Titel ist als Text vorgegeben.
Mit `C-u` davor wird die Ebene abgefragt.

## Verwendung

    latexbanner -l chapter 'Einführung'
    latexbanner -l 3 'Mäßige Übung\nzweite Zeile'
    latexbanner --comment '' 'Ohne Kommentarzeichen'
    latexbanner --demo 'Größenübersicht'    # alle Ebenen ansehen
    echo 'Text' | latexbanner -l subsection

Optionen:

* `-l, --level` – Ebene als Name (`section`, `\section`), `toplevel` oder Zahl 0–7 (Standard: `section`)
* `-c, --comment STR` – setzt `STR` vor jede Zeile (Standard: `% `; `--comment ''` gibt ohne Kommentarzeichen aus)
* `-w, --rule-width N` – feste Linienlänge statt Breite des Schriftzugs (nur für durchgehende Linien)
* `--demo` – zeigt alle Ebenen

Zeichen, die die Fonts nicht enthalten (z. B. `€`), werden ausgelassen; darauf weist eine Warnung auf stderr hin.
