# latexbanner

Matching ASCII banners for visually structuring LaTeX source files.

Levels 2–7 use Glenn Chappell's FIGlet fonts (Big, Standard, Small): the same
stroke style, only the size changes. The family has nothing larger for levels
0–1, so those use Colossal. All of these fonts include Ä Ö Ü ä ö ü ß. Each pair
of levels shares one size and is told apart by its rules:

| No | Level           | Font     | above      | below      |
|----|-----------------|----------|------------|------------|
| 0  | top             | Colossal | `===`      | `===`      |
| 1  | `\part`         | Colossal | –          | `---`      |
| 2  | `\chapter`      | Big      | `===`      | `===`      |
| 3  | `\section`      | Big      | `===`      | `---`      |
| 4  | `\subsection`   | Standard | `---`      | `---`      |
| 5  | `\subsubsection`| Standard | –          | `---`      |
| 6  | `\paragraph`    | Small    | `-------`  | `-------`  |
| 7  | `\subparagraph` | Small    | –          | `-------`  |

`===`/`---` span the full width of the lettering; `-------` is a short rule of
fixed length.

Example (`latexbanner -l section 'Foo'`):

    % =================
    %  ______
    % |  ____|
    % | |__ ___   ___
    % |  __/ _ \ / _ \
    % | | | (_) | (_) |
    % |_|  \___/ \___/
    % -----------------

## Installation

### Prebuilt binary from a release

Every [release](https://github.com/martinschweikert17/LaTeXBanner/releases)
comes with a standalone binary for Linux x86-64
(`latexbanner-<version>-linux-x86_64`, built with PyInstaller). It needs
neither Python nor pyfiglet:

    curl -L -o ~/bin/latexbanner \
        https://github.com/martinschweikert17/LaTeXBanner/releases/download/v0.2.1/latexbanner-0.2.1-linux-x86_64
    chmod 755 ~/bin/latexbanner
    latexbanner --version

or with the GitHub CLI (without a version, `gh` fetches the latest release):

    gh release download --repo martinschweikert17/LaTeXBanner \
        --pattern 'latexbanner-*-linux-x86_64' --dir /tmp

The licenses of the bundled third-party components are attached to each
release as `THIRD_PARTY_LICENSES.md`. The Emacs integration `latexbanner.el`
is part of the release's source archive (see below).

### From source

    pipx install .          # or: pip install .

Full installation (in PyCharm: run configuration "latexbanner install"):

    pip install -e '.[build]'
    python tools/install.py

This builds the standalone binary `~/bin/latexbanner` (runs without a venv)
with only the fonts it uses, regenerates `THIRD_PARTY_LICENSES.md`, and copies
`latexbanner.el` to `~/emacs` if it has changed.

## Usage

    latexbanner -l chapter 'Introduction'
    latexbanner -l 3 'Größe und Maße\nsecond line'
    latexbanner --comment '' 'Without comment characters'
    latexbanner --demo 'Overview'    # show all levels
    echo 'Text' | latexbanner -l subsection

Options:

* `-l, --level` – level as a name (`section`, `\section`), `toplevel`, or a number 0–7 (default: `section`)
* `-c, --comment STR` – put `STR` in front of every line (default: `% `; `--comment ''` prints without comment characters)
* `-w, --rule-width N` – fixed rule length instead of the width of the lettering (full-width rules only)
* `--demo` – show all levels

Characters the fonts do not contain (e.g. `€`) are left out; a warning on
stderr points this out.

## Emacs

`latexbanner.el` provides `M-x latex-banner`: it asks for the text and inserts
the banner directly above the current line. If that line holds a sectioning
command (`\section{…}` etc.), its level is used and its title is offered as
the default text; otherwise the level is `top`. With `C-u` in front, the level
is asked for. The command calls `~/bin/latexbanner` (customizable as
`latex-banner-program`).

Load it when the LaTeX mode is turned on, e.g. in `~/.emacs`:

```elisp
(defun my-load-latexbanner ()
  (load (expand-file-name "~/emacs/latexbanner.el") nil t))
(add-hook 'latex-mode-hook #'my-load-latexbanner)   ; built-in latex-mode
(add-hook 'LaTeX-mode-hook #'my-load-latexbanner)   ; AUCTeX
```

The author binds it to `C-l C-i C-b` ("LaTeX insert banner") in a personal
`C-l` prefix map; any key works, e.g.:

```elisp
(autoload 'latex-banner (expand-file-name "~/emacs/latexbanner.el") nil t)
(global-set-key (kbd "C-c b") #'latex-banner)
```

## License

MIT, see [`LICENSE`](LICENSE). The binary contains third-party components
(pyfiglet, FIGlet fonts, Python, zlib, Expat, PyInstaller bootloader); their
licenses are listed in [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md),
which `tools/install.py` regenerates on every build.
