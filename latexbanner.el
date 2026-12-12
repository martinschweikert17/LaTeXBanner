;;; latexbanner.el --- ASCII-Banner zur Gliederung von LaTeX-Quelltexten  -*- lexical-binding: t; -*-

;; Version: 0.2.0
;; Package-Requires: ((emacs "25.1"))
;; Keywords: tex

;;; Commentary:

;; `latex-banner' fragt nach einem Text, ermittelt die Gliederungsebene
;; der aktuellen Zeile, ruft ~/bin/latexbanner auf und fügt das Banner
;; unmittelbar über der aktuellen Zeile ein.
;;
;; Ebene: Steht in der aktuellen Zeile ein Gliederungsbefehl (\part,
;; \chapter, \section, \subsection, ... \subparagraph, auch mit * oder
;; [Kurztitel]), gilt dessen Ebene; sonst "top".
;;
;; Installation: tools/install.py kopiert diese Datei nach ~/emacs;
;; ~/.emacs lädt sie, wenn der LaTeX-Modus eingeschaltet wird:
;;
;;   (add-hook 'latex-mode-hook
;;             (lambda () (load (expand-file-name "~/emacs/latexbanner.el") nil t)))

;;; Code:

(require 'subr-x)

(defgroup latex-banner nil
  "ASCII-Banner zur Gliederung von LaTeX-Quelltexten."
  :group 'tex
  :prefix "latex-banner-")

(defcustom latex-banner-program "~/bin/latexbanner"
  "Pfad des Programms latexbanner (das Binary aus tools/install.py)."
  :type 'string)

(defcustom latex-banner-extra-args nil
  "Zusätzliche Argumente für latexbanner, z. B. (\"--comment\" \"## \")."
  :type '(repeat string))

(defconst latex-banner--levels
  '("part" "chapter" "section" "subsection" "subsubsection"
    "paragraph" "subparagraph")
  "LaTeX-Gliederungsbefehle; die Namen entsprechen den Ebenen von latexbanner.")

(defconst latex-banner--heading-re
  (concat "^[ \t]*\\\\\\(" (regexp-opt latex-banner--levels) "\\)\\*?"
          "[ \t]*\\(?:\\[[^]\n]*\\]\\)?[ \t]*{\\([^}\n]*\\)")
  "Gliederungsbefehl am Zeilenanfang.
Gruppe 1: Befehl, Gruppe 2: Titel (soweit auf derselben Zeile).")

(defvar latex-banner-history nil
  "Verlauf der eingegebenen Bannertexte.")

(defun latex-banner--heading-at-line ()
  "Liefert (EBENE . TITEL), wenn die Zeile am Punkt eine Überschrift ist."
  (save-excursion
    (beginning-of-line)
    (when (looking-at latex-banner--heading-re)
      (cons (match-string-no-properties 1) (match-string-no-properties 2)))))

(defun latex-banner-current-heading ()
  "Liefert (EBENE . TITEL) für die aktuelle Zeile; EBENE \"top\", wenn keine."
  (or (latex-banner--heading-at-line)
      (cons "top" nil)))

(defun latex-banner--run (text level)
  "Ruft latexbanner für TEXT auf Ebene LEVEL auf und liefert die Ausgabe."
  (let ((errfile (make-temp-file "latexbanner-err")))
    (unwind-protect
        (with-temp-buffer
          (let* ((status
                  (apply #'call-process
                         (expand-file-name latex-banner-program) nil
                         (list t errfile) nil
                         (append (list "-l" level) latex-banner-extra-args
                                 (list "--" text))))
                 (err (with-temp-buffer
                        (insert-file-contents errfile)
                        (string-trim (buffer-string)))))
            (unless (eql status 0)
              (error "latexbanner fehlgeschlagen (%s): %s" status err))
            (unless (string-empty-p err)
              (message "%s" err))
            (buffer-string)))
      (delete-file errfile))))

;;;###autoload
(defun latex-banner (text &optional level)
  "Fügt ein Banner mit TEXT unmittelbar über der aktuellen Zeile ein.
Die Ebene ist die des Gliederungsbefehls in der aktuellen Zeile,
sonst \"top\"; mit Präfixargument wird sie abgefragt. \\n in TEXT
erzeugt einen Zeilenumbruch."
  (interactive
   (let* ((heading (latex-banner-current-heading))
          (level (if current-prefix-arg
                     (completing-read
                      "Ebene: " (cons "top" latex-banner--levels) nil t
                      nil nil (car heading))
                   (car heading)))
          (default (cdr heading))
          (text (read-string
                 (if (and default (not (string-empty-p default)))
                     (format "Banner (%s) [%s]: " level default)
                   (format "Banner (%s): " level))
                 nil 'latex-banner-history default)))
     (list text level)))
  (when (string-empty-p text)
    (user-error "Kein Text angegeben"))
  (let* ((level (or level (car (latex-banner-current-heading))))
         (banner (latex-banner--run text level)))
    (beginning-of-line)
    (insert (string-trim-right banner "\n+") "\n")))

(provide 'latexbanner)
;;; latexbanner.el ends here
